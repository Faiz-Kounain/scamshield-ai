"""Aggregate INT-015 development checks. No acceptance data is used."""

import argparse
import json
from collections import Counter
from pathlib import Path

from scamshield.core.contracts import AnalysisRequest, RiskBand
from scamshield.core.cues import RULES_VERSION
from scamshield.core.detection import analyze
from scamshield.core.masking import MASKING_VERSION, mask_text

from .study import audit, binary, candidate_digest, frozen

DEVELOPMENT = "1c43ce00d3fbc6868a0efd4f8b24bdecfce912068106c069a6bfa542f861fbd0"
VALIDATION = "fac1588c4555d70f0dda1e9d2d171b4bdfca9a377af57a5ad658d35b9236ac15"
CATEGORIES = ("banking", "credentials", "delivery", "impersonation", "job", "payment")
LABELS = ("scam", "legitimate", "ambiguous")


def check_split(dev: list[dict], validation: list[dict]) -> None:
    if {r["family"] for r in dev} & {r["family"] for r in validation}:
        raise ValueError("Overlapping scenario families")
    messages = {
        " ".join(mask_text(r["text"]).casefold().split()) for r in dev + validation
    }
    if len(messages) != len(dev) + len(validation):
        raise ValueError("Duplicate normalized messages")
    for rows in (dev, validation):
        if len(rows) != 72 or any(
            Counter(r["truth"] for r in rows if r["category"] == category)
            != {"scam": 5, "legitimate": 5, "ambiguous": 2}
            for category in CATEGORIES
        ):
            raise ValueError("Unexpected development balance")
    primary = [r for r in validation if r["primary"]]
    if (
        len({r["family"] for r in primary}) != 40
        or Counter(r["truth"] for r in primary) != {"scam": 20, "legitimate": 20}
        or any(r["primary"] for r in dev)
    ):
        raise ValueError("Invalid primary subset")


def summarize(rows: list[dict]) -> dict:
    results = [analyze(AnalysisRequest(text=r["text"])) for r in rows]

    def metrics(indices: list[int]) -> dict:
        matrix = {label: {b.value: 0 for b in RiskBand} for label in LABELS}
        for i in indices:
            matrix[rows[i]["truth"]][results[i].band] += 1
        return {
            "by_truth": matrix,
            "binary": binary(matrix),
            "guidance": audit([results[i] for i in indices]),
        }

    report = metrics(list(range(len(rows))))
    report["by_category"] = {
        cat: metrics([i for i, r in enumerate(rows) if r["category"] == cat])
        for cat in CATEGORIES
    }
    primary = [i for i, r in enumerate(rows) if r["primary"]]
    if primary:
        sample = metrics(primary)
        counts, guide = sample["binary"], sample["guidance"]
        sample["criteria_met"] = (
            counts["tp"] >= 18
            and counts["fp"] <= 2
            and guide["reviewed_action"] == guide["explicit_uncertainty"] == 40
            and guide["high_without_evidence"] == 0
        )
        report["primary"] = sample
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("split", choices=["development", "validation"])
    args = parser.parse_args()
    digest = candidate_digest()
    try:
        dev = json.loads(frozen(args.directory / "development.json", DEVELOPMENT))
        val = json.loads(frozen(args.directory / "validation.json", VALIDATION))
        check_split(dev, val)
        rows = dev if args.split == "development" else val
        report = summarize(rows)
        if candidate_digest() != digest:
            raise ValueError("Source changed during scoring")
    except (OSError, ValueError, KeyError):
        parser.error(
            "Check the original INT-015 development files and the local candidate"
        )
    print(
        json.dumps(
            {
                "development_only": True,
                "split": args.split,
                "development_sha256": DEVELOPMENT,
                "validation_sha256": VALIDATION,
                "rules": RULES_VERSION,
                "masking": MASKING_VERSION,
                "source_sha256": digest,
                "families": len({r["family"] for r in rows}),
                **report,
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
