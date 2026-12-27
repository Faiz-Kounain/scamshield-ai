"""Use invented counts only. No private files or cases are needed in CI."""

import pytest

from evaluation.study import binary, frozen
from scamshield.core.contracts import RiskBand


def test_binary_denominators():
    high, verify, unknown = RiskBand.HIGH, RiskBand.VERIFY, RiskBand.UNKNOWN
    result = binary(
        {
            "scam": {high: 4, verify: 1, unknown: 3},
            "legitimate": {high: 2, verify: 4, unknown: 1},
            "ambiguous": {high: 12, verify: 7, unknown: 2},
        }
    )
    assert result == {
        "n": 15,
        "tp": 4,
        "fn": 4,
        "fp": 2,
        "tn": 5,
        "precision": 4 / 6,
        "recall": 4 / 8,
        "f1": 8 / 14,
        "accuracy": 9 / 15,
    }


def test_undefined_precision_when_no_high_predictions():
    row = {RiskBand.HIGH: 0, RiskBand.VERIFY: 1, RiskBand.UNKNOWN: 2}
    result = binary({"scam": row, "legitimate": row})
    assert result["precision"] is None
    assert result["recall"] == result["f1"] == 0


def test_freeze_rejects_changed_bytes(tmp_path, monkeypatch):
    monkeypatch.setattr("evaluation.study.ROOT", tmp_path / "checkout")
    path = tmp_path / "empty"
    path.write_bytes(b"")
    with pytest.raises(ValueError, match="checksum"):
        frozen(path, "0" * 64)
