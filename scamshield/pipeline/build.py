"""Run with python -m scamshield.pipeline.build from the repository root."""

import argparse
import json
import sqlite3
from contextlib import closing, suppress
from dataclasses import asdict
from pathlib import Path

from scamshield.core.inputs import decode_json

from .classification import (
    FIXTURE_VERSION,
    Classifier,
    FixtureClassifier,
    ProductionClassifier,
)
from .contracts import GoldSnapshot, SyntheticManifest
from .gold import publish, snapshot
from .history import REBUILD, validate_history
from .silver import BatchCounts, check_state, ingest, initialize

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
    database: Path | None = None,
    output: Path | None = None,
    *,
    fixture: bool = False,
    classifier: Classifier | None = None,
    through: str | None = None,
) -> tuple[dict[str, BatchCounts], GoldSnapshot]:
    if classifier is not None and fixture is not True:
        raise ValueError(
            "A custom classifier requires explicit fixture mode. Use --fixture."
        )
    if type(fixture) is not bool:
        raise ValueError("Invalid classifier mode")
    if fixture:
        database = database or Path("build/silver.fixture.v2.sqlite3")
        output = output or Path("build/analytics.fixture.json")
    else:
        database = database or Path("build/silver.production.v6.sqlite3")
        output = output or Path("build/analytics.json")
    error: Exception = RuntimeError("Classification failed or build interrupted.")
    # Unexpected adapter failures may contain message text. Expose fixed errors only.
    with suppress(Exception):
        try:
            adapter = (
                classifier
                if classifier is not None
                else (FixtureClassifier() if fixture else ProductionClassifier())
            )
            if fixture and adapter.version != FIXTURE_VERSION:
                raise ValueError()
            return _build(input_dir, database, output, adapter, through)
        except (ValueError, sqlite3.Error, FileNotFoundError):
            error = ValueError(
                "Synthetic input, history or processing version changed. " + REBUILD
            )
        except OSError:
            error = OSError("Synthetic file operation failed. " + REBUILD)
    raise error


def _build(
    input_dir: Path,
    database: Path,
    output: Path,
    classifier: Classifier,
    through: str | None,
) -> tuple[dict[str, BatchCounts], GoldSnapshot]:
    manifest_path = input_dir / "manifest.json"
    original_manifest = manifest_path.read_bytes()
    manifest = SyntheticManifest.model_validate(decode_json(original_manifest))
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

    files = {batch: files[batch] for batch in batches}
    database.parent.mkdir(parents=True, exist_ok=True)
    counts = {}
    with closing(sqlite3.connect(database)) as db:
        initialize(db)
        digests = validate_history(db, files, classifier.version)
        committed = db.execute("SELECT count(*) FROM batches").fetchone()[0]
        check_state(db, batches[:committed], classifier.version)
        for ordinal, batch in enumerate(batches):
            counts[batch] = ingest(
                db, files[batch], batch, ordinal, classifier, digests[batch]
            )
        # Serialize validation and export against other writers. A failed export
        # leaves the completed batches available for a replay.
        with db:
            db.execute("BEGIN IMMEDIATE")
            data = snapshot(
                db,
                batches,
                classifier.version,
                sum(report.inputs for report in counts.values()),
                sum(report.rejected for report in counts.values()),
            )
            if input_dir.resolve() == DEMO_DIR:
                check_fixture_totals(counts, data)
            if manifest_path.read_bytes() != original_manifest:
                raise ValueError("Manifest changed during build")
            validate_history(db, files, classifier.version)
            publish(data, output)
    return counts, data


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Build synthetic analytics from approved synthetic batches"
    )
    parser.add_argument(
        "--fixture", action="store_true", help="Use test-only fixture assignments"
    )
    parser.add_argument("--input-dir", type=Path, default=Path("data/synthetic"))
    parser.add_argument("--database", type=Path)
    parser.add_argument("--output", type=Path)
    parser.add_argument(
        "--through", help="Process a manifest prefix ending with this batch ID"
    )
    args = parser.parse_args()
    try:
        counts, data = build(**vars(args))
    except (ValueError, OSError, RuntimeError) as exc:
        parser.exit(
            1,
            f"Synthetic build failed. {exc}\n",
        )
    total = data.selections[0]
    print(
        json.dumps(
            {
                "classifier_mode": data.classifier_mode,
                "production_ready": data.production_ready,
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
