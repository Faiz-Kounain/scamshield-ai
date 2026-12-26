"""Run with python -m scamshield.pipeline.build from the repository root."""

import argparse
import json
import sqlite3
from contextlib import closing
from dataclasses import asdict
from pathlib import Path

from .classification import Classifier, FixtureClassifier
from .contracts import GoldSnapshot, SyntheticManifest
from .gold import publish, snapshot
from .silver import BatchCounts, ingest, initialize

DEMO_DIR = Path(__file__).resolve().parents[2] / "data" / "synthetic"


def check_fixture_totals(counts: dict[str, BatchCounts], data: GoldSnapshot) -> None:
    """Verify the hand-counted repository fixtures, including on replay."""
    expected = {
        "demo-01": (8, 0, 8, 8, 0),
        "demo-02": (10, 1, 7, 5, 2),
    }
    for row in data.selections:
        if row.batch == "all" or row.band != "all":
            continue
        report = counts[row.batch]
        actual = (report.inputs, report.rejected, row.accepted, row.new, row.repeats)
        if actual != expected[row.batch]:
            raise ValueError("Synthetic fixture inventory changed")


def build(
    input_dir: Path = Path("data/synthetic"),
    database: Path = Path("build/silver.sqlite3"),
    output: Path = Path("build/analytics.json"),
    *,
    classifier: Classifier | None = None,
    through: str | None = None,
) -> tuple[dict[str, BatchCounts], GoldSnapshot]:
    if classifier is None:
        classifier = FixtureClassifier()
    manifest_path = input_dir / "manifest.json"
    manifest = SyntheticManifest.model_validate_json(manifest_path.read_bytes())
    batches = manifest.batches
    if input_dir.resolve() == DEMO_DIR and batches != ("demo-01", "demo-02"):
        raise ValueError("Unexpected fixture manifest")
    files = {batch: input_dir / f"{batch}.jsonl" for batch in batches}
    inputs = {path.resolve() for path in (manifest_path, *files.values())}
    if database.resolve() == output.resolve() or inputs.intersection(
        (database.resolve(), output.resolve())
    ):
        raise ValueError("Use separate inputs, database and snapshot")
    if through is not None:
        batches = batches[: batches.index(through) + 1]

    database.parent.mkdir(parents=True, exist_ok=True)
    counts = {}
    with closing(sqlite3.connect(database)) as db:
        initialize(db)
        for ordinal, batch in enumerate(batches):
            counts[batch] = ingest(db, files[batch], batch, ordinal, classifier)
        # Serialize validation and export against other writers. A failed export
        # leaves the completed batches available for a replay.
        with db:
            db.execute("BEGIN IMMEDIATE")
            data = snapshot(db, batches, classifier.version)
            if input_dir.resolve() == DEMO_DIR:
                check_fixture_totals(counts, data)
            publish(data, output)
    return counts, data


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Build synthetic analytics with fixture assignments only"
    )
    parser.add_argument("--input-dir", type=Path, default=Path("data/synthetic"))
    parser.add_argument("--database", type=Path, default=Path("build/silver.sqlite3"))
    parser.add_argument("--output", type=Path, default=Path("build/analytics.json"))
    parser.add_argument(
        "--through", help="Process a manifest prefix ending with this batch ID"
    )
    args = parser.parse_args()
    try:
        counts, data = build(**vars(args))
    except (ValueError, OSError, sqlite3.Error) as exc:
        parser.exit(
            1,
            f"Synthetic build failed ({type(exc).__name__}). Check inputs, history and output paths.\n",
        )
    total = data.selections[0]
    print(
        json.dumps(
            {
                "version": data.rules_version,
                "batches": {batch: asdict(report) for batch, report in counts.items()},
                "stored": {
                    "accepted": total.accepted,
                    "distinct": total.distinct,
                    "repeats": total.repeats,
                },
                "selections": len(data.selections),
            }
        )
    )


if __name__ == "__main__":
    main()
