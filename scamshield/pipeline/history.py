"""Validate the committed prefix before ingestion and again before export."""

import sqlite3
from hashlib import file_digest
from pathlib import Path

from scamshield.core.masking import MASKING_VERSION

from .classification import NORMALIZATION_VERSION

REBUILD = "Check the approved manifest and files. Rebuild in a fresh database."


def checksum(path: Path) -> bytes:
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").digest()


def validate_history(
    db: sqlite3.Connection, files: dict[str, Path], version: str
) -> dict[str, bytes]:
    digests = {batch: checksum(path) for batch, path in files.items()}
    actual = db.execute("""
        SELECT batch_id, ordinal, version, masking_version, normalization_version, checksum
        FROM batches ORDER BY ordinal
    """).fetchall()
    expected = [
        (batch, ordinal, version, MASKING_VERSION, NORMALIZATION_VERSION, digest)
        for ordinal, (batch, digest) in enumerate(digests.items())
    ]
    if actual != expected[: len(actual)]:
        raise ValueError("Batch history or processing version changed. " + REBUILD)
    return digests
