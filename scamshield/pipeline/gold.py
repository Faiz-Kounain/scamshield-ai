"""Build aggregate-only selections from one consistent Silver snapshot."""

import sqlite3
from itertools import product
from pathlib import Path
from tempfile import NamedTemporaryFile
from typing import Literal

from scamshield.core.contracts import RiskBand, Tactic
from scamshield.core.cues import RULES_VERSION

from .contracts import GoldSnapshot, Intake, Occurrences, Selection
from .silver import check_state


def summarize(
    db: sqlite3.Connection, batch: str, band: RiskBand | Literal["all"]
) -> Selection:
    filters = " WHERE (:batch='all' OR batch_id=:batch) AND (:band='all' OR band=:band)"
    params = {"batch": batch, "band": band}
    accepted, distinct, new = db.execute(
        "SELECT count(*), count(DISTINCT template_id), coalesce(sum(is_new),0) FROM records"
        + filters,
        params,
    ).fetchone()
    by_band = {key: Occurrences(new=0, repeats=0) for key in RiskBand}
    by_tactic = {key: Occurrences(new=0, repeats=0) for key in Tactic}
    for column, chart in (("band", by_band), ("tactic", by_tactic)):
        rows = db.execute(
            f"SELECT {column}, sum(is_new), sum(1-is_new) FROM records"
            + filters
            + f" GROUP BY {column}",
            params,
        )
        for key, firsts, repeats in rows:
            chart[key] = Occurrences(new=firsts, repeats=repeats)
    return Selection(
        batch=batch,
        band=band,
        accepted=accepted,
        distinct=distinct,
        new=new,
        repeats=accepted - new,
        by_band=by_band,
        by_tactic=by_tactic,
    )


def snapshot(
    db: sqlite3.Connection,
    batches: tuple[str, ...],
    version: str,
    inputs: int,
    rejected: int,
) -> GoldSnapshot:
    check_state(db, batches, version)
    selections = tuple(
        summarize(db, batch, band)
        for batch, band in product(("all", *batches), ("all", *RiskBand))
    )
    total = selections[0]
    if total.distinct != total.new:
        raise ValueError(
            "Global distinct template count differs from first occurrences"
        )
    # Reruns replay previously accepted rows as well as duplicate source IDs.
    # Report the original source inventory so Gold is stable across rebuilds.
    intake = Intake(
        inputs=inputs, rejected=rejected, replayed=inputs - rejected - total.accepted
    )
    return GoldSnapshot(
        synthetic=True,
        schema_version="2",
        classifier_mode="production" if version == RULES_VERSION else "fixture",
        production_ready=version == RULES_VERSION,
        rules_version=version,
        batches=batches,
        selections=selections,
        intake=intake,
    )


def publish(data: GoldSnapshot, output: Path) -> None:
    output.parent.mkdir(parents=True, exist_ok=True)
    payload = data.model_dump_json(indent=2)
    GoldSnapshot.model_validate_json(payload)
    # Close before replacement for Windows. Keep the old snapshot on any failure.
    with NamedTemporaryFile(dir=output.parent, delete_on_close=False) as file:
        temporary = Path(file.name)
        file.write(payload.encode())
        file.close()
        temporary.replace(output)
