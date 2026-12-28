"""Run only the INT-016A development comparison and print aggregate counts."""

import argparse
import json
from pathlib import Path

from scamshield.core.cues import RULES_VERSION
from scamshield.core.masking import MASKING_VERSION, mask_text

from .refinement import summarize
from .study import candidate_digest, frozen

DEVELOPMENT = "298f7481c3a3a758b1f0ddb3c72b1defed0f09cfdf2b8b39c9294aa5871d5405"
VALIDATION = "b010e4097f5ee56206fe50195c22262fb967827aca31c19482988b932fa436b6"


def measure(directory: Path, split: str) -> dict:
    digest = candidate_digest()
    dev = json.loads(frozen(directory / "development.json", DEVELOPMENT))
    val = json.loads(frozen(directory / "validation.json", VALIDATION))
    if {r["family"] for r in dev} & {r["family"] for r in val}:
        raise ValueError("Family overlap")
    normalized = {" ".join(mask_text(r["text"]).casefold().split()) for r in dev + val}
    if len(normalized) != len(dev) + len(val):
        raise ValueError("Repeated example")
    if split not in {"development", "validation"}:
        raise ValueError("Unknown split")
    results = summarize(dev if split == "development" else val)
    if candidate_digest() != digest:
        raise ValueError("Source changed during scoring")
    return {
        "development_only": True,
        "split": split,
        "rules": RULES_VERSION,
        "masking": MASKING_VERSION,
        "source_sha256": digest,
        "development_sha256": DEVELOPMENT,
        "validation_sha256": VALIDATION,
        **results,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("split", choices=["development", "validation"])
    args = parser.parse_args()
    try:
        results = measure(args.directory, args.split)
    except (OSError, ValueError, KeyError):
        parser.error("Check INT-016A files and the local candidate")
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
