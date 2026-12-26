"""Reviewer-only validation and aggregate scoring for a locked candidate."""

import argparse
from collections import Counter
from collections.abc import Callable
from hashlib import sha256
from pathlib import Path
from typing import Literal, Self

from pydantic import Field, ValidationError, model_validator

from scamshield.core.contracts import (
    AnalysisRequest,
    AnalysisResult,
    Contract,
    RiskBand,
    ShortText,
    Version,
)


class Case(AnalysisRequest):
    case_id: Version
    family_id: Version


class Label(Contract):
    case_id: Version
    truth: Literal["scam", "legitimate"]
    expected_cues: tuple[ShortText, ...] = Field(repr=False)
    expected_action: ShortText = Field(repr=False)


class Bundle(Contract):
    version: Version
    cases: tuple[Case, ...] = Field(repr=False)
    labels: tuple[Label, ...] = Field(repr=False)

    @model_validator(mode="after")
    def check_balance(self) -> Self:
        ids = {case.case_id for case in self.cases}
        if (
            len(self.cases) != 40
            or len(ids) != 40
            or ids != {label.case_id for label in self.labels}
        ):
            raise ValueError("Require 40 unique paired cases")
        if Counter(label.truth for label in self.labels) != {
            "scam": 20,
            "legitimate": 20,
        }:
            raise ValueError("Require balanced labels")
        return self


def evaluate(
    bundle: Bundle, analyze: Callable[[str], AnalysisResult]
) -> dict[str, dict[str, int]]:
    predictions = {case.case_id: analyze(case.text).band for case in bundle.cases}
    counts = {
        truth: {band.value: 0 for band in RiskBand} for truth in ("scam", "legitimate")
    }
    for label in bundle.labels:
        counts[label.truth][predictions[label.case_id].value] += 1
    return counts


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Validate an external freeze without running a detector"
    )
    parser.add_argument("bundle", type=Path)
    path = parser.parse_args().bundle.resolve()
    if path.is_relative_to(Path(__file__).resolve().parents[1]):
        parser.error("Use an external private bundle")
    try:
        data = path.read_bytes()
        Bundle.model_validate_json(data)
    except (OSError, ValidationError):
        parser.error("Unreadable or invalid private bundle")
    print("Validated 40 paired cases. SHA-256", sha256(data).hexdigest())


if __name__ == "__main__":
    main()
