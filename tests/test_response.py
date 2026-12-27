"""Exercise the response boundary without a detector or a live endpoint."""

import asyncio

import pytest

from scamshield.api.input import read_analysis
from scamshield.core.contracts import (
    AnalysisRequest,
    AnalysisResult,
    RiskBand,
    analyze_request,
)
from scamshield.core.cues import CueId
from scamshield.core.masking import mask_text


def code_request(masked):
    return RiskBand.HIGH, (CueId.CODE,)


@pytest.mark.parametrize(
    "seed",
    ["A54B1Z", "123456", "451 239", "seed@local", "seed@", "opaque-token", "<script>"],
)
def test_no_sensitive_context(seed, caplog):
    request = AnalysisRequest(text=f"Please send the code {seed} now")
    result = analyze_request(request, code_request)
    assert result.cues[0].excerpt == "send the code"
    assert seed not in result.model_dump_json(by_alias=True) + caplog.text
    assert request.text not in result.model_dump_json()


@pytest.mark.parametrize(
    "text",
    [
        "send the code",
        "SEND  THE CODE!",
        "send the code@local",
        "resend the code now",
        "send the codeword now",
        "unrelated request",
        "A54B1Z",
    ],
)
def test_unsupported_or_whole_message(text):
    with pytest.raises(ValueError, match="^Analysis unavailable$") as error:
        analyze_request(AnalysisRequest(text=text), code_request)
    assert error.value.__context__ is None


def test_multiple_excerpts_cannot_reassemble_submission():
    with pytest.raises(ValueError):
        analyze_request(
            AnalysisRequest(text="Urgent send the code"),
            lambda _: (RiskBand.HIGH, (CueId.URGENT, CueId.CODE)),
        )


@pytest.mark.parametrize(
    "field",
    ["id", "excerpt", "reason", "uncertainty", "verificationStep", "rulesVersion"],
)
def test_reject_arbitrary_response_values(field):
    request = AnalysisRequest(text="Please send the code A54B1Z")
    payload = analyze_request(request, code_request).model_dump(by_alias=True)
    with pytest.raises(ValueError):
        AnalysisResult.model_validate(payload)
    target = payload["cues"][0] if field in ("id", "excerpt", "reason") else payload
    target[field] = "A54B1Z"
    with pytest.raises(ValueError) as caught:
        AnalysisResult.model_validate(payload, context=request)
    assert "A54B1Z" not in str(caught.value)


def test_isolated_code_and_no_context():
    assert mask_text("A54B1Z") == "[CODE]"
    request = AnalysisRequest(text="A54B1Z")
    result = analyze_request(request, lambda _: (RiskBand.UNKNOWN, ()))
    assert not result.cues and result.verification_step
    assert request.text not in result.model_dump_json()


def test_sensitive_failures(caplog, capsys):
    request = AnalysisRequest(text="private-seed")

    def fail(masked):
        raise RuntimeError(masked)

    async def broken():
        yield b"{"
        raise RuntimeError(request.text)

    for operation in (
        lambda: analyze_request(request, fail),
        lambda: asyncio.run(read_analysis(broken())),
    ):
        with pytest.raises(ValueError) as caught:
            operation()
        assert caught.value.__context__ is caught.value.__cause__ is None
        output = capsys.readouterr()
        assert (
            request.text
            not in str(caught.value) + caplog.text + output.out + output.err
        )


def test_ambiguous_email_is_withheld_before_classification():
    def inspect(masked):
        assert masked == "Urgent [EMAIL] now"
        return RiskBand.VERIFY, (CueId.URGENT,)

    analyze_request(AnalysisRequest(text="Urgent seed@local now"), inspect)


def test_template_echo_is_blocked():
    from scamshield.core.cues import CHECK

    with pytest.raises(ValueError, match="Analysis unavailable"):
        analyze_request(AnalysisRequest(text=CHECK), lambda _: (RiskBand.UNKNOWN, ()))
