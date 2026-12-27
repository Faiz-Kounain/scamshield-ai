"""Stream synthetic inputs. Only validated, masked records cross this boundary."""

from collections.abc import Iterator
from enum import StrEnum
from hashlib import sha256
from pathlib import Path

from pydantic import ValidationError

from scamshield.core.inputs import decode_json

from .contracts import SyntheticRecord


class Rejection(StrEnum):
    MALFORMED = "malformed_json"
    INVALID = "invalid_record"
    MISSING = "missing_field"
    EXTRA = "unexpected_field"
    SOURCE = "invalid_source_id"
    BATCH = "invalid_batch_id"
    TIME = "invalid_event_at"
    TEXT = "invalid_text"
    CONFLICT = "source_conflict"


def rejection_code(error: ValidationError) -> Rejection:
    # Field names outside the schema can themselves contain private text.
    issue = error.errors(include_input=False, include_context=False)[0]
    match issue["type"]:
        case "json_invalid":
            return Rejection.MALFORMED
        case "missing":
            return Rejection.MISSING
        case "extra_forbidden":
            return Rejection.EXTRA
    return {
        ("source_id",): Rejection.SOURCE,
        ("batch_id",): Rejection.BATCH,
        ("event_at",): Rejection.TIME,
        ("text",): Rejection.TEXT,
    }.get(issue["loc"], Rejection.INVALID)


def read_batch(
    path: Path, batch: str, checksum: bytes
) -> Iterator[SyntheticRecord | Rejection]:
    digest = sha256()
    with path.open("rb") as stream:
        for line in stream:
            digest.update(line)
            try:
                item = SyntheticRecord.model_validate(
                    decode_json(line), context={"batch_id": batch}
                )
            except ValidationError as exc:
                yield rejection_code(exc)
            except (ValueError, RecursionError):
                yield Rejection.MALFORMED
            else:
                yield item
    if digest.digest() != checksum:
        raise ValueError("Batch changed during ingestion. Rebuild in a fresh database.")
