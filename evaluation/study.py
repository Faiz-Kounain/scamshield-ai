"""Replay the external INT-013 freeze against its locked core. Emit aggregates only."""

import argparse
import json
import subprocess
from hashlib import sha256
from pathlib import Path

from scamshield.core.contracts import AnalysisRequest, AnalysisResult, RiskBand
from scamshield.core.cues import CHECK, RULES_VERSION, TEMPLATES, UNCERTAINTY
from scamshield.core.detection import analyze
from scamshield.core.masking import MASKING_VERSION

from .runner import Bundle, Case, evaluate

CANDIDATE = "96433bbfd074862f3bf03401c33e7f6aac0b745e"
STUDY = "385922137463a004de3126ed4388a64f53bf290d3da436d03b7690648cf47643"
PRIMARY = "d5c723d5a327e65664a8d668259458a2d3bad46ad50b4472c3e19c20204d6041"
ROOT = Path(__file__).resolve().parents[1]


def binary(matrix: dict[str, dict[str, int]]) -> dict[str, int | float | None]:
    """Both non-High bands are negative. Ambiguous cases have no binary target."""

    def ratio(numerator: int, denominator: int) -> float | None:
        return numerator / denominator if denominator else None

    positive = matrix["scam"]
    negative = matrix["legitimate"]
    tp, fp = positive[RiskBand.HIGH], negative[RiskBand.HIGH]
    fn, tn = sum(positive.values()) - tp, sum(negative.values()) - fp
    n = tp + tn + fp + fn
    return {
        "n": n,
        "tp": tp,
        "fp": fp,
        "fn": fn,
        "tn": tn,
        "precision": ratio(tp, tp + fp),
        "recall": ratio(tp, tp + fn),
        "f1": ratio(2 * tp, 2 * tp + fp + fn),
        "accuracy": ratio(tp + tn, n),
    }


def frozen(path: Path, checksum: str) -> bytes:
    if path.resolve().is_relative_to(ROOT):
        raise ValueError("Use an external bundle")
    data = path.read_bytes()
    if sha256(data).hexdigest() != checksum:
        raise ValueError("Unexpected checksum")
    return data


def audit(results: list[AnalysisResult]) -> dict[str, int]:
    # The action vocabulary and uncertainty statement were reviewed at CANDIDATE.
    actions = {CHECK, *(template.action for template in TEMPLATES.values())}
    return {
        "n": len(results),
        "reviewed_action": sum(r.verification_step in actions for r in results),
        "generic_action": sum(r.verification_step == CHECK for r in results),
        "explicit_uncertainty": sum(r.uncertainty == UNCERTAINTY for r in results),
        "high_without_evidence": sum(
            r.band == RiskBand.HIGH and not r.cues for r in results
        ),
    }


def candidate_digest() -> str:
    """Identify an uncommitted comparison candidate, including its scoring code."""
    digest = sha256()
    for package in ("scamshield", "evaluation"):
        for source in sorted((ROOT / package).rglob("*.py")):
            relative = source.relative_to(ROOT).as_posix()
            content = source.read_bytes().replace(b"\r\n", b"\n")
            digest.update(relative.encode() + b"\0" + sha256(content).digest())
    return digest.hexdigest()


def locked_candidate(comparison: str | None) -> str:
    if comparison is not None:
        if candidate_digest() != comparison:
            raise ValueError("Comparison candidate changed")
        return "sha256:" + comparison
    subprocess.run(
        [
            "git",
            "diff",
            "--quiet",
            CANDIDATE,
            "--",
            "scamshield",
            "evaluation/runner.py",
        ],
        cwd=ROOT,
        check=True,
    )
    return CANDIDATE


def score(path: Path, checksum: str, comparison: str | None = None) -> dict:
    if checksum != STUDY:
        raise ValueError("Unknown freeze")
    candidate = locked_candidate(comparison)
    data = json.loads(frozen(path, checksum))
    primary = Bundle.model_validate_json(
        frozen(path.with_name("primary.json"), PRIMARY)
    )
    cases = [Case.model_validate(row) for row in data["cases"]]
    subset = {case.case_id: case.text for case in primary.cases}
    if subset != {c.case_id: c.text for c in cases if c.case_id in data["primary_ids"]}:
        raise ValueError("Primary sample mismatch")

    predictions = {c.case_id: analyze(AnalysisRequest(text=c.text)) for c in cases}
    if any(r.rules_version != RULES_VERSION for r in predictions.values()):
        raise ValueError("Inconsistent rules")
    # Reuse the runner's two-class evaluation on the same predictions.
    by_text = {c.text: predictions[c.case_id] for c in cases}
    matrix = evaluate(primary, by_text.__getitem__)

    def summarize(category: str | None = None) -> dict:
        counts = {
            label: {band.value: 0 for band in RiskBand}
            for label in ("scam", "legitimate", "ambiguous")
        }
        for label in data["labels"]:
            if category is None or label["category"] == category:
                counts[label["truth"]][predictions[label["case_id"]].band] += 1
        totals = {b.value: sum(row[b] for row in counts.values()) for b in RiskBand}
        return {"by_truth": counts, "by_band": totals, "binary": binary(counts)}

    if comparison is not None and candidate_digest() != comparison:
        raise ValueError("Comparison candidate changed during scoring")
    return {
        "candidate": candidate,
        **({"comparison_only": True} if comparison is not None else {}),
        "rules": RULES_VERSION,
        "masking": MASKING_VERSION,
        "version": data["version"],
        "study_sha256": STUDY,
        "primary_sha256": PRIMARY,
        "synthetic_only": True,
        "positive_band": RiskBand.HIGH,
        "excluded_from_binary": ["ambiguous"],
        "families": len({c.family_id for c in cases}),
        "overall": summarize(),
        "guidance": audit(list(predictions.values())),
        "by_category": {
            name: summarize(name)
            for name in sorted({l["category"] for l in data["labels"]})
        },
        "primary": {
            "by_truth": matrix,
            "binary": binary(matrix),
            "guidance": audit([predictions[key] for key in subset]),
            "detection_gate_passed": (
                matrix["scam"][RiskBand.HIGH] >= 18
                and matrix["legitimate"][RiskBand.HIGH] <= 2
            ),
        },
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("study", type=Path)
    parser.add_argument("--sha256", required=True)
    parser.add_argument(
        "--comparison-sha256",
        help="Previously recorded source digest for a diagnostic replay only",
    )
    args = parser.parse_args()
    try:
        result = score(args.study, args.sha256, args.comparison_sha256)
    except (OSError, subprocess.CalledProcessError, ValueError, KeyError):
        parser.error("Check the locked candidate and both original private files")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
