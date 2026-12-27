"""Transactional synthetic ingestion with durable source and template identity."""

import json
import sqlite3
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path

from scamshield.core.contracts import RiskBand, Tactic
from scamshield.core.cues import CueId
from scamshield.core.masking import MASKING_VERSION

from .bronze import Rejection, read_batch
from .classification import NORMALIZATION_VERSION, Classifier, normalize
from .contracts import SyntheticRecord
from .history import REBUILD


@dataclass
class BatchCounts:
    inputs: int = 0
    rejected: int = 0
    replayed: int = 0
    accepted: int = 0
    new_templates: int = 0
    repeats: int = 0

    def reconcile(self) -> None:
        if self.inputs != self.rejected + self.replayed + self.accepted:
            raise ValueError("Input counts do not reconcile")
        if self.accepted != self.new_templates + self.repeats:
            raise ValueError("Occurrence counts do not reconcile")


def initialize(db: sqlite3.Connection) -> None:
    columns = {row[1] for row in db.execute("PRAGMA table_info(batches)")}
    existing = db.execute("SELECT 1 FROM sqlite_master WHERE type='table'").fetchone()
    if (
        existing
        and not {"checksum", "masking_version", "normalization_version"} <= columns
    ):
        raise ValueError("Missing batch metadata. " + REBUILD)
    db.executescript("""
        PRAGMA foreign_keys = ON;
        CREATE TABLE IF NOT EXISTS batches (
            batch_id TEXT PRIMARY KEY NOT NULL,
            ordinal INTEGER NOT NULL UNIQUE,
            checksum BLOB NOT NULL CHECK(length(checksum)=32),
            masking_version TEXT NOT NULL,
            normalization_version TEXT NOT NULL,
            version TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS templates (
            template_id INTEGER PRIMARY KEY,
            fingerprint BLOB NOT NULL UNIQUE CHECK(length(fingerprint) = 32),
            first_source TEXT UNIQUE NOT NULL REFERENCES records(source_id)
                DEFERRABLE INITIALLY DEFERRED
        );
        CREATE TABLE IF NOT EXISTS records (
            source_id TEXT PRIMARY KEY NOT NULL,
            batch_id TEXT NOT NULL REFERENCES batches,
            line INTEGER NOT NULL CHECK(line > 0),
            event_at TEXT NOT NULL,
            template_id INTEGER NOT NULL REFERENCES templates,
            is_new INTEGER NOT NULL CHECK(is_new IN (0,1)),
            band TEXT NOT NULL,
            tactic TEXT NOT NULL,
            cue_ids TEXT NOT NULL,
            version TEXT NOT NULL,
            UNIQUE(batch_id, line)
        );
        CREATE UNIQUE INDEX IF NOT EXISTS first_per_template
            ON records(template_id) WHERE is_new = 1;
        CREATE INDEX IF NOT EXISTS records_template ON records(template_id);
        CREATE INDEX IF NOT EXISTS records_band_batch ON records(band, batch_id);
        CREATE TABLE IF NOT EXISTS rejections (
            batch_id TEXT NOT NULL REFERENCES batches,
            line INTEGER NOT NULL,
            reason TEXT NOT NULL,
            PRIMARY KEY(batch_id, line)
        );
    """)


def reviewed_ids(band: RiskBand, values: object) -> tuple[CueId, ...]:
    if not isinstance(values, (list, tuple)):
        raise TypeError("Invalid cue list")
    ids = tuple(CueId(value) for value in values)
    if len(set(ids)) != len(ids) or (band == RiskBand.HIGH and not ids):
        raise ValueError("Invalid classification evidence")
    return ids


def accept(
    db: sqlite3.Connection,
    row: SyntheticRecord,
    line: int,
    classifier: Classifier,
    counts: BatchCounts,
) -> Rejection | None:
    # No text column, even for masked fixtures. Only compare normalized fingerprints.
    key = sha256(normalize(row.text).encode()).digest()
    timestamp = row.event_at.isoformat()
    prior = db.execute(
        """
        SELECT event_at, fingerprint FROM records JOIN templates USING(template_id)
        WHERE source_id = ?
    """,
        (row.source_id,),
    ).fetchone()
    if prior:
        if prior != (timestamp, key):
            return Rejection.CONFLICT
        counts.replayed += 1
        return None

    result = classifier.classify(row.text)
    band = RiskBand(result.band)
    cues = reviewed_ids(band, result.cue_ids)
    template = db.execute(
        "SELECT template_id FROM templates WHERE fingerprint=?", (key,)
    ).fetchone()
    if template:
        template_id = template[0]
        counts.repeats += 1
    else:
        template_id = db.execute(
            "INSERT INTO templates(fingerprint, first_source) VALUES (?,?)",
            (key, row.source_id),
        ).lastrowid
        counts.new_templates += 1

    db.execute(
        """
        INSERT INTO records(source_id,batch_id,line,event_at,template_id,is_new,band,tactic,cue_ids,version)
        VALUES (?,?,?,?,?,?,?,?,?,?)
    """,
        (
            row.source_id,
            row.batch_id,
            line,
            timestamp,
            template_id,
            template is None,
            band,
            Tactic(result.tactic),
            json.dumps(cues),
            classifier.version,
        ),
    )
    counts.accepted += 1
    return None


def stored_totals(db: sqlite3.Connection, batch: str) -> tuple[int, int]:
    return db.execute(
        "SELECT count(*), coalesce(sum(is_new),0) FROM records WHERE batch_id=?",
        (batch,),
    ).fetchone()


def ingest(
    db: sqlite3.Connection,
    path: Path,
    batch: str,
    ordinal: int,
    classifier: Classifier,
    checksum: bytes,
) -> BatchCounts:
    counts = BatchCounts()
    with db:
        db.execute("BEGIN IMMEDIATE")
        metadata = (
            batch,
            ordinal,
            checksum,
            MASKING_VERSION,
            NORMALIZATION_VERSION,
            classifier.version,
        )
        db.execute(
            """INSERT INTO batches(batch_id, ordinal, checksum, masking_version, normalization_version, version)
               VALUES (?,?,?,?,?,?) ON CONFLICT(batch_id) DO NOTHING""",
            metadata,
        )
        stored = db.execute(
            """SELECT batch_id, ordinal, checksum, masking_version, normalization_version, version
               FROM batches WHERE batch_id=?""",
            (batch,),
        ).fetchone()
        if stored != metadata:
            raise ValueError("Batch history or processing version changed. " + REBUILD)
        previous, previous_new = stored_totals(db, batch)
        for line, item in enumerate(read_batch(path, batch, checksum), start=1):
            counts.inputs += 1
            reason = (
                item
                if isinstance(item, Rejection)
                else accept(db, item, line, classifier, counts)
            )
            if reason is not None:
                db.execute(
                    """
                    INSERT INTO rejections VALUES (?,?,?)
                    ON CONFLICT(batch_id,line) DO UPDATE SET reason=excluded.reason
                    WHERE reason != excluded.reason
                """,
                    (batch, line, reason),
                )
                counts.rejected += 1
            else:
                db.execute(
                    "DELETE FROM rejections WHERE batch_id=? AND line=?", (batch, line)
                )
        counts.reconcile()
        if stored_totals(db, batch) != (
            previous + counts.accepted,
            previous_new + counts.new_templates,
        ):
            raise ValueError("Stored occurrence counts differ from ingestion")
        if (
            counts.accepted
            and db.execute(
                "SELECT 1 FROM batches WHERE ordinal > ?", (ordinal,)
            ).fetchone()
        ):
            raise ValueError("Earlier batch gained records. Rebuild in manifest order.")
    return counts


def check_state(db: sqlite3.Connection, batches: tuple[str, ...], version: str) -> None:
    actual = db.execute(
        "SELECT batch_id, ordinal, version FROM batches ORDER BY ordinal"
    ).fetchall()
    if actual != [(batch, i, version) for i, batch in enumerate(batches)]:
        raise ValueError("Unexpected batch history")
    if db.execute("PRAGMA foreign_key_check").fetchone():
        raise ValueError("Broken reference")
    total, sources, firsts, templates = db.execute("""
        SELECT count(*), count(DISTINCT source_id), coalesce(sum(is_new),0),
               (SELECT count(*) FROM templates) FROM records
    """).fetchone()
    if sources != total or firsts != templates:
        raise ValueError("Invalid source or first occurrence totals")
    if db.execute(
        """
        WITH ranked AS (
            SELECT source_id, first_source, is_new, records.version,
                   row_number() OVER (PARTITION BY template_id ORDER BY ordinal,line) AS position
            FROM records JOIN batches USING(batch_id) JOIN templates USING(template_id)
        )
        SELECT 1 FROM ranked
        WHERE is_new != (position=1) OR is_new != (source_id=first_source) OR version != ?
        LIMIT 1
    """,
        (version,),
    ).fetchone():
        raise ValueError("Invalid first occurrence or classification version")
    for band, tactic, cues in db.execute(
        "SELECT DISTINCT band,tactic,cue_ids FROM records"
    ):
        reviewed_ids(RiskBand(band), json.loads(cues))
        Tactic(tactic)
