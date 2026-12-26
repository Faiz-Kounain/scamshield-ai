from pathlib import Path

import pytest
from pydantic import ValidationError

from scamshield.pipeline.contracts import SyntheticManifest, SyntheticRecord

DATA = Path(__file__).resolve().parents[1] / "data" / "synthetic"


def test_synthetic_inventory():
    manifest = SyntheticManifest.model_validate_json(
        (DATA / "manifest.json").read_bytes()
    )
    assert manifest.batches == ("demo-01", "demo-02")
    first, second = [
        (DATA / f"{batch}.jsonl").read_bytes().splitlines()
        for batch in manifest.batches
    ]
    assert (len(first), len(second)) == (8, 10)
    with pytest.raises(ValidationError) as error:
        SyntheticRecord.model_validate_json(second[2], context={"batch_id": "demo-02"})
    assert error.value.errors(include_input=False)[0]["loc"] == ("text",)
    original = [
        SyntheticRecord.model_validate_json(row, context={"batch_id": "demo-01"})
        for row in first
    ]
    incoming = [
        SyntheticRecord.model_validate_json(row, context={"batch_id": "demo-02"})
        for row in second[:2] + second[3:]
    ]
    for replay, prior in zip(incoming[:2], original[:2], strict=True):
        assert replay.model_dump(exclude={"batch_id"}) == prior.model_dump(
            exclude={"batch_id"}
        )
    accepted = original + incoming[2:]
    assert len({row.source_id for row in accepted}) == 15
    templates = [" ".join(row.text.casefold().split()) for row in accepted]
    assert len(set(templates[:8])) == 8
    assert templates[8:10] == templates[:2]
    assert len(set(templates)) == 13
