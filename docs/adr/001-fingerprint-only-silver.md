# ADR 001 - Fingerprint-only Silver

Accepted for INT-009, Stage 03. This amends the Silver storage design in the
[implementation plan](../02-plan.md) while preserving the
[Stage 1 acceptance gates](../01-understand.md).

## Decision

Mask the complete synthetic message in memory. Case-fold the masked text,
collapse whitespace and hash the UTF-8 result with SHA-256. Store the binary
fingerprint once per template with its first source ID. Silver records retain
synthetic source ID, batch, line, UTC event time, template reference, first
occurrence flag, risk band, primary tactic, reviewed cue IDs and classifier
version. Rejections retain batch, line and a fixed reason code. SQLite stores
neither raw nor masked message text.

For the same source ID and UTC event time, identical normalized masked content
counts as a replay, even if the original sensitive values differ. A changed
time or fingerprint conflicts. A different source ID with the same fingerprint
is an accepted repeat. Preserve the first occurrence across batches and filters.
Do not retain raw values or per-message hashes of the original text to resolve
masking collisions.

## Integrity and operation

Each completed batch commits its manifest position, batch ID, whole-file SHA-256
checksum and masking, normalization and classification versions with its records
in one transaction. The checksum covers every byte including rejected rows and
line endings. It verifies batch identity independently of row replay semantics.
Only append to committed history. Keep the approved source files stable while
the single writer runs. Checksums cannot authenticate an untrusted first import
or protect against simultaneous replacement of the files and database.

For incompatible history, missing metadata or changed processing versions,
review the approved inputs and rebuild in manifest order into a fresh database.
Keep the previous database and snapshot until the replacement passes checks.
For example, use an unused path with the test-only classifier.

    python -m scamshield.pipeline.build --fixture --database build/rebuilt.sqlite3 --output build/rebuilt.fixture.json

The default production path fails closed pending detector integration.
Fixture schema 2 declares fixture mode and production_ready false. Its default
output is build/analytics.fixture.json. Release consumers must reject fixture
snapshots. Gold exposes aggregate selections and public version metadata only.
Fingerprints, checksums, cue lists and individual records remain internal.

## Consequences

Removing text reduces disclosure from copied databases and prevents accidental
display of residual identifiers. Fingerprints do not guarantee anonymization.
They reveal equality and can be checked against guessed messages. Restrict
access to Silver. Masking can merge distinct requests, so review collisions
against the approved synthetic sources. Reclassification requires rebuilding
from those files because Silver cannot reconstruct message text.

## Tracked follow-ups

- LOW-01. Bound JSONL line and batch sizes before parsing. Test oversized and
  unterminated lines, safe rejection accounting and retry behavior.
- LOW-02. Before a future authorized evaluation, document independent review
  of family separation, masked collisions and expected cues and actions.
  Record reviewer decisions, solo-review limitations and case retirement.
  Keep private cases outside development, builds and routine CI.
