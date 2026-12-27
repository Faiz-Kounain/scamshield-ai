"""Offline inventory and the read-only dashboard boundary."""

import asyncio
import json
from copy import deepcopy
from pathlib import Path

import pytest
from fastapi import FastAPI

from scamshield.api import main
from scamshield.pipeline.build import DEMO_DIR, build
from scamshield.pipeline.contracts import GoldSnapshot
from tests.test_api import post


async def get_snapshot(app: FastAPI) -> tuple[int, bytes]:
    events = []

    async def receive() -> dict:
        return {"type": "http.request", "body": b""}

    async def send(event: dict) -> None:
        events.append(event)

    await app(
        {
            "type": "http",
            "path": "/analytics.json",
            "method": "GET",
            "headers": [],
            "query_string": b"",
        },
        receive,
        send,
    )
    start, body = events
    assert dict(start["headers"])[b"cache-control"] == b"no-store"
    return start["status"], body["body"]


def test_dashboard_inventory_and_isolation(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    db = tmp_path / "silver"
    output = tmp_path / "analytics.json"
    monkeypatch.setattr(main, "ANALYTICS_FILE", output)
    app = main.create_app()
    assert asyncio.run(get_snapshot(app))[0] == 503
    reports, gold = build(DEMO_DIR, db, output)
    assert gold.intake and (
        gold.intake.inputs,
        gold.intake.rejected,
        gold.intake.replayed,
    ) == (18, 1, 2)
    status, body = asyncio.run(get_snapshot(app))
    assert status == 200 and GoldSnapshot.model_validate_json(body) == gold
    assert all(
        token not in body
        for token in (
            b"source_id",
            b"fingerprint",
            b"template_id",
            b"event_at",
            b"syn-",
            b'"text"',
            b"cue_ids",
        )
    )
    before = db.read_bytes(), output.read_bytes()
    assert post(app, b'{"text":"Please share your OTP now"}')[0] == 200
    assert asyncio.run(get_snapshot(app)) == (status, body)
    assert (db.read_bytes(), output.read_bytes()) == before
    replay, again = build(DEMO_DIR, db, output)
    assert sum(c.replayed for c in replay.values()) == 17
    assert sum(c.accepted for c in reports.values()) == 15
    assert again == gold and output.read_bytes() == before[1]


def test_bad_snapshot_fails_closed(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    output = tmp_path / "snapshot"
    monkeypatch.setattr(main, "ANALYTICS_FILE", output)
    app = main.create_app()
    _, fixture = build(DEMO_DIR, tmp_path / "fixture", output, fixture=True)
    _, data = build(DEMO_DIR, tmp_path / "prod", output)
    valid = data.model_dump(mode="json")
    changes = [
        fixture.model_dump(mode="json"),
        valid | {"synthetic": False},
        valid | {"intake": None},
        valid | {"rules_version": "stale"},
        valid | {"intake": {"inputs": 1, "rejected": 0, "replayed": 0}},
        valid | {"private": "private-seed"},
        valid | {"selections": valid["selections"][1:]},
    ]
    altered = deepcopy(valid)
    chart = altered["selections"][0]["by_tactic"]
    chart["payment"], chart["disclosure"] = chart["disclosure"], chart["payment"]
    missing = deepcopy(valid)
    del missing["selections"][0]["by_tactic"]["impersonation"]
    for payload in [
        b"{",
        *(json.dumps(change).encode() for change in [*changes, altered, missing]),
    ]:
        output.write_bytes(payload)
        status, body = asyncio.run(get_snapshot(app))
        assert status == 503 and b"private-seed" not in body
        assert list(json.loads(body)) == ["detail"]
    assert post(app, b'{"text":"Hello"}')[0] == 200
