import asyncio
import json
import socket

import pytest

from scamshield.api import main
from scamshield.core.contracts import MAX_BODY_BYTES


def post(app, *chunks, media="application/json", length=None):
    """Exercise the ASGI boundary including requests without Content-Length."""
    events = []
    headers = [(b"content-type", media.encode())]
    if length is not None:
        headers.append((b"content-length", str(length).encode()))
    scope = {
        "type": "http",
        "method": "POST",
        "path": "/api/analyze",
        "query_string": b"",
        "headers": headers,
        "client": ("127.0.0.1", 8000),
        "http_version": "1.1",
        "scheme": "http",
    }
    stream = iter(chunks)

    async def receive():
        chunk = next(stream, None)
        return {
            "type": "http.request",
            "body": chunk or b"",
            "more_body": chunk is not None,
        }

    async def send(event):
        events.append(event)

    asyncio.run(app(scope, receive, send))
    start, body = events
    headers = dict(start["headers"])
    assert headers[b"cache-control"] == b"no-store"
    return start["status"], json.loads(body["body"]), headers


def payload(text):
    return json.dumps({"text": text}, ensure_ascii=False).encode()


@pytest.mark.parametrize(
    ("body", "expected"),
    [
        (b"", 400),
        (b"{", 400),
        (b"{}", 422),
        (b'{"text":true}', 422),
        (b'{"text":"ok","extra":"private-seed"}', 422),
        (payload("  "), 422),
        (payload("x"), 200),
        (payload("🙂" * 2000), 200),
        (payload("x" * 2001), 422),
        (payload("ok").ljust(MAX_BODY_BYTES), 200),
        (b"x" * (MAX_BODY_BYTES + 1), 413),
    ],
)
def test_boundary(body, expected):
    status, result, _ = post(main.create_app(), body[:16], body[16:])
    assert status == expected
    assert "private-seed" not in str(result)


def test_headers():
    app = main.create_app()
    assert post(app, b"{}", length=MAX_BODY_BYTES + 1)[0] == 413
    assert post(app, b"{}", length="wrong")[0] == 400
    assert post(app, b"{}", media="text/plain")[0] == 415
    assert post(app, payload("Hi"), media="application/json; charset=UTF-8")[0] == 200


def test_limit():
    now = [0.0]
    app = main.create_app(limit=2, clock=lambda: now[0])
    for _ in range(2):
        assert post(app, payload("hello"))[0] == 200
    status, _, headers = post(app, payload("hello"))
    assert status == 429 and headers[b"retry-after"] == b"60"
    now[0] = 60
    assert post(app, payload("hello"))[0] == 200


def test_failure(monkeypatch, caplog):
    def fail(request):
        raise RuntimeError(request.text)

    monkeypatch.setattr(main, "analyze", fail)
    status, response, _ = post(main.create_app(), payload("private-seed"))
    assert status == 500 and response == {"detail": "Analysis unavailable."}
    assert "private-seed" not in caplog.text


@pytest.mark.parametrize("text", ["Share your OTP with us", "Click this link", "Hello"])
def test_reporting_and_privacy(text, monkeypatch, caplog):
    def blocked(*args, **kwargs):
        pytest.fail("Outbound request")

    monkeypatch.setattr(socket, "getaddrinfo", blocked)
    seeds = [
        "seed@demo.invalid",
        "9876543210",
        "AB-958726",
        "432109",
        "private_seed",
        "<script>",
    ]
    message = f"{text}. Email {seeds[0]} call {seeds[1]} account {seeds[2]} OTP {seeds[3]} https://demo.invalid/?key={seeds[4]} {seeds[5]}"
    status, result, _ = post(main.create_app(), payload(message))
    assert status == 200
    assert result["verificationStep"] and result["uncertainty"]
    assert "1930" in result["reporting"]["financialLoss"]
    assert "30 days" in result["reporting"]["attempt"]
    assert all(seed not in json.dumps(result) + caplog.text for seed in seeds)


def test_live_request_isolated_from_analytics(tmp_path, monkeypatch):
    from scamshield.pipeline.build import DEMO_DIR, build

    monkeypatch.chdir(tmp_path)
    build(input_dir=DEMO_DIR)

    def inventory():
        return {p: p.read_bytes() for p in tmp_path.rglob("*") if p.is_file()}

    before = inventory()
    status, result, _ = post(main.create_app(), payload("Please share your OTP now"))
    assert status == 200 and result["band"] == "High concern"
    assert inventory() == before


def test_no_cache_or_logging_on_detector_exception(monkeypatch, caplog):
    def fail(masked):
        raise RuntimeError(masked)

    monkeypatch.setattr("scamshield.core.detection.classify", fail)
    status, result, _ = post(main.create_app(), payload("private-seed"))
    assert status == 500 and "private-seed" not in caplog.text + str(result)


def test_mixed_language_split_utf8_no_link_or_echo(monkeypatch, caplog):
    attempts = []

    def blocked(*args, **kwargs):
        attempts.append(True)
        raise AssertionError("Unexpected outbound connection")

    app = main.create_app()

    async def guarded(scope, receive, send):
        # Windows asyncio creates a loopback socket pair before dispatch.
        with monkeypatch.context() as guard:
            guard.setattr(socket, "getaddrinfo", blocked)
            guard.setattr(socket.socket, "connect", blocked)
            guard.setattr(socket.socket, "connect_ex", blocked)
            await app(scope, receive, send)

    seed = "mixed-seed"
    message = f"नमस्ते, check करें 🔍 <b>{seed}</b> https://demo.invalid/?ref={seed}"
    body = payload(message)
    split = body.index("🔍".encode()) + 1
    status, result, _ = post(guarded, body[:split], body[split:])
    assert status == 200 and result["verificationStep"] and result["uncertainty"]
    assert not attempts
    assert seed not in str(result) + caplog.text


@pytest.mark.parametrize("invalid", [b"\xff", b"\\ud800"])
def test_invalid_unicode_is_sanitized(invalid, caplog):
    status, result, _ = post(
        main.create_app(), b'{"text":"unicode-seed', invalid, b'"}'
    )
    assert status == 400 and result == {"detail": "Malformed JSON."}
    assert "unicode-seed" not in caplog.text


@pytest.mark.parametrize(
    "body",
    [
        b'{"text":"duplicate-seed","text":"ok"}',
        b'{"text":"ok","te\\u0078t":"duplicate-seed"}',
        b'{"text":"ok","nested":{"x":1,"x":2}}',
        b'{"text":NaN}',
    ],
)
def test_strict_json(body, caplog, monkeypatch):
    def unexpected(_):
        pytest.fail("Invalid JSON reached detection")

    monkeypatch.setattr(main, "analyze", unexpected)
    status, result, _ = post(main.create_app(), body[:9], body[9:])
    assert status == 400 and result == {"detail": "Malformed JSON."}
    assert "duplicate-seed" not in caplog.text


@pytest.mark.parametrize(
    "value", ["\u200b\u200e", "\u00ad\ufeff", "\u0301\ufe0f", "\u3164\u2800", "a\x00"]
)
def test_invisible_and_control_input(value):
    assert post(main.create_app(), payload(value))[0] == 422


@pytest.mark.parametrize("value", ["क्\u200dष", "شُكرًا", "👨‍👩‍👧", "カフェ\nहिंदी"])
def test_preserve_multilingual_input(value, monkeypatch):
    original = main.analyze
    seen = []

    def observe(request):
        seen.append(request.text == value)
        return original(request)

    monkeypatch.setattr(main, "analyze", observe)
    assert post(main.create_app(), payload(value))[0] == 200
    assert seen == [True]


@pytest.mark.parametrize("sep", ["\u200b", "\u2013", "\ufe0f", "\u2066", "\u200d"])
def test_disguised_otp_stays_out_of_live_results(sep, caplog, monkeypatch):
    from scamshield.core import detection

    original = detection.classify
    masked = []

    def observe(text):
        masked.append("[CODE]" in text and not any(c.isdigit() for c in text))
        return original(text)

    monkeypatch.setattr(detection, "classify", observe)
    seed = sep.join(("01", "02", "03"))
    status, result, _ = post(
        main.create_app(), payload("Share your OTP " + seed + " with the help desk")
    )
    assert status == 200 and result["band"] == "High concern"
    assert masked == [True]
    assert seed not in str(result) + caplog.text
