import asyncio
from collections.abc import AsyncIterator
from itertools import product

import pytest
from pydantic import ValidationError

from scamshield.api.input import BodyTooLarge, read_analysis
from scamshield.core.contracts import (
    MAX_BODY_BYTES,
    AnalysisRequest,
    AnalysisResult,
    RiskBand,
)
from scamshield.core.cues import CHECK, UNCERTAINTY
from scamshield.pipeline.contracts import GoldSnapshot, Selection, SyntheticRecord

ROW = {
    "source_id": "syn-001",
    "batch_id": "demo-01",
    "event_at": "2026-01-01T00:00:00Z",
    "text": " a ",
}
CONTEXT = {"batch_id": "demo-01"}


@pytest.mark.parametrize("text", ["", "  \n", None, 4, [], "🙂" * 2001])
def test_invalid_message(text):
    with pytest.raises(ValidationError):
        AnalysisRequest(text=text)


@pytest.mark.parametrize("text", ["x", "🙂" * 2000])
def test_private_input(text):
    request = AnalysisRequest(text=" " + text + " ")
    assert request.text == text
    assert request.model_dump() == {}
    assert text not in repr(request)


async def stream(*chunks: bytes) -> AsyncIterator[bytes]:
    for chunk in chunks:
        yield chunk


def test_stream_limit():
    body = b'{"text":"ok"}'.ljust(MAX_BODY_BYTES)
    assert asyncio.run(read_analysis(stream(body))).text == "ok"
    with pytest.raises(BodyTooLarge):
        asyncio.run(read_analysis(stream(body, b" ")))


@pytest.mark.parametrize(
    "body",
    [b'{"text":"private-seed",', b'{"text":"ok","private-seed":true}', b"{}", b"\xff"],
)
def test_fixed_errors(body):
    with pytest.raises(ValueError, match="^Invalid message$") as error:
        asyncio.run(read_analysis(stream(body)))
    assert error.value.__context__ is None


@pytest.mark.parametrize(
    "change",
    [
        {"source_id": "../123"},
        {"source_id": 1},
        {"batch_id": "demo-02"},
        {"batch_id": "bad"},
        {"event_at": 123},
        {"event_at": "2026-02-30T01:00:00Z"},
        {"event_at": "2026-01-01T01:00:00"},
        {"event_at": "2026-01-01T01:00:00+05:30"},
        {"label": True},
        {"text": " "},
        {"text": "x" * 2001},
        {"text": "unresolved@local"},
    ],
)
def test_reject_invalid_record(change):
    with pytest.raises(ValidationError):
        SyntheticRecord.model_validate(ROW | change, context=CONTEXT)


def test_high_concern_requires_evidence():
    with pytest.raises(ValidationError, match="requires evidence"):
        AnalysisResult(
            band="High concern",
            cues=[],
            verificationStep=CHECK,
            uncertainty=UNCERTAINTY,
            rulesVersion="contract-v1",
        )


def test_snapshot_coverage():
    rows = [
        {
            "batch": batch,
            "band": band,
            "new": 0,
            "repeats": 0,
            "accepted": 0,
            "distinct": 0,
            "by_tactic": {},
            "by_band": {},
        }
        for batch, band in product(["all", "demo-01"], ["all", *RiskBand])
    ]
    snapshot = {
        "synthetic": True,
        "batches": ["demo-01"],
        "schema_version": "2",
        "classifier_mode": "fixture",
        "production_ready": False,
        "rules_version": "v1",
        "selections": rows,
    }
    GoldSnapshot.model_validate(snapshot)
    for change in (
        {"synthetic": False},
        {"selections": rows[1:]},
        {"selections": rows + [rows[0]]},
        {"text": "secret"},
    ):
        with pytest.raises(ValidationError):
            GoldSnapshot.model_validate(snapshot | change)


def test_selection_totals():
    counts = {"new": 0, "repeats": 1}
    selection = dict(
        batch="demo-02",
        band="all",
        accepted=1,
        distinct=1,
        by_tactic={"payment": counts},
        by_band={"Verify first": counts},
        **counts,
    )
    Selection.model_validate(selection)
    for change in (
        {"distinct": 0},
        {"new": -1},
        {"accepted": True},
        {"by_band": {}},
        {"band": "High concern"},
    ):
        with pytest.raises(ValidationError):
            Selection.model_validate(selection | change)
