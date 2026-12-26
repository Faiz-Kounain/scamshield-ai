import json
import sqlite3
from contextlib import closing
from pathlib import Path

import pytest

from scamshield.core.contracts import RiskBand, Tactic
from scamshield.pipeline.build import build
from scamshield.pipeline.classification import FixtureClassifier
from scamshield.pipeline.contracts import GoldSnapshot
from scamshield.pipeline.silver import BatchCounts

FIXTURES = Path(__file__).resolve().parents[1] / "data" / "synthetic"
FIRST = BatchCounts(inputs=8, accepted=8, new_templates=8)
SECOND = BatchCounts(
    inputs=10, replayed=2, rejected=1, accepted=7, new_templates=5, repeats=2
)


@pytest.fixture
def paths(tmp_path):
    return {
        "input_dir": FIXTURES,
        "database": tmp_path / "silver.sqlite3",
        "output": tmp_path / "analytics.json",
    }


def state(database):
    with closing(sqlite3.connect(database)) as db:
        return list(db.iterdump())


def test_incremental_and_replay(paths):
    counts, first = build(**paths, through="demo-01")
    assert counts == {"demo-01": FIRST}
    assert first.selections[0].distinct == 8
    counts, combined = build(**paths)
    assert counts == {"demo-01": BatchCounts(inputs=8, replayed=8), "demo-02": SECOND}
    before = state(paths["database"])
    payload = paths["output"].read_bytes()
    counts, replay = build(**paths)
    assert counts == {
        "demo-01": BatchCounts(inputs=8, replayed=8),
        "demo-02": BatchCounts(inputs=10, rejected=1, replayed=9),
    }
    assert combined == replay == GoldSnapshot.model_validate_json(payload)
    assert state(paths["database"]) == before
    assert paths["output"].read_bytes() == payload


def test_clean_dashboard(paths):
    counts, data = build(**paths)
    assert counts == {"demo-01": FIRST, "demo-02": SECOND}
    assert data.rules_version == "synthetic-fixtures-v1"
    rows = {(s.batch, s.band): s for s in data.selections}
    assert len(rows) == 12
    for batch, totals in {
        "all": [15, 8, 4, 3],
        "demo-01": [8, 3, 2, 3],
        "demo-02": [7, 5, 2, 0],
    }.items():
        for band, total in zip(("all", *RiskBand), totals, strict=True):
            row = rows[batch, band]
            repeats = 2 if batch != "demo-01" and band in ("all", RiskBand.HIGH) else 0
            assert (row.accepted, row.new, row.repeats) == (
                total,
                total - repeats,
                repeats,
            )
            assert row.distinct == (total - repeats if batch == "all" else total)
            for chart in (row.by_tactic, row.by_band):
                assert sum(x.new + x.repeats for x in chart.values()) == total
    all_rows = rows["all", "all"]
    assert {k: (v.new, v.repeats) for k, v in all_rows.by_tactic.items()} == {
        Tactic.PAYMENT: (5, 1),
        Tactic.DISCLOSURE: (2, 1),
        Tactic.PRESSURE: (2, 0),
        Tactic.IMPERSONATION: (1, 0),
        Tactic.OTHER: (3, 0),
    }
    assert rows["demo-02", RiskBand.HIGH].by_tactic[Tactic.PAYMENT].repeats == 1
    assert all_rows.by_band[RiskBand.HIGH].repeats == 2
    payload = paths["output"].read_text()
    for forbidden in (
        "syn-",
        "source_id",
        "template_id",
        "fingerprint",
        "event_at",
        '"text"',
        "interview",
    ):
        assert forbidden not in payload


def custom_inputs(paths, batches):
    folder = paths["database"].parent / "synthetic"
    folder.mkdir()
    paths["input_dir"] = folder
    (folder / "manifest.json").write_text(
        json.dumps({"synthetic": True, "batches": list(batches)})
    )
    for batch, lines in batches.items():
        with (folder / f"{batch}.jsonl").open("wb") as file:
            for item in lines:
                if isinstance(item, bytes):
                    file.write(item + b"\n")
                else:
                    file.write(json.dumps({"batch_id": batch, **item}).encode() + b"\n")


def record(number, text):
    return {
        "source_id": f"syn-{number:03}",
        "event_at": "2026-02-01T00:00:00Z",
        "text": text,
    }


def test_duplicates_conflicts_and_manifest_order(paths):
    original = record(1, "Code 123456")
    custom_inputs(
        paths,
        {
            "demo-09": [
                original,
                original,
                record(2, " CODE   654321 "),
                record(1, "changed"),
            ],
            "demo-01": [
                record(3, "Code 987654"),
                original | {"event_at": "2026-01-01T00:00:00Z"},
                original,
            ],
        },
    )
    counts, data = build(**paths)
    assert counts["demo-09"] == BatchCounts(
        inputs=4, replayed=1, rejected=1, accepted=2, new_templates=1, repeats=1
    )
    assert counts["demo-01"] == BatchCounts(
        inputs=3, replayed=1, rejected=1, accepted=1, repeats=1
    )
    assert data.selections[0].distinct == 1
    build(**paths)
    with closing(sqlite3.connect(paths["database"])) as db:
        assert db.execute("SELECT first_source FROM templates").fetchall() == [
            ("syn-001",)
        ]
        assert (
            db.execute("SELECT reason FROM rejections").fetchall()
            == [("source_conflict",)] * 2
        )


def test_safe_rejections_and_private_storage(paths, caplog, capsys):
    secrets = [
        "seed@example.invalid",
        "+91 98765 43210",
        "AB-109988",
        "451239",
        "private_token",
    ]
    text = f"Email {secrets[0]} phone {secrets[1]} Account: {secrets[2]} OTP {secrets[3]} https://example.invalid/?key={secrets[4]}"
    row = record(1, text)
    custom_inputs(
        paths,
        {
            "demo-01": [
                row,
                b"{private_token",
                b"\xff",
                {},
                row | {"batch_id": "demo-03"},
                row | {"source_id": secrets[0]},
                row | {"event_at": 123},
                row | {"text": "a" * 2001},
                row | {secrets[4]: True},
                row | {"text": None},
                row | {"text": "seed@local"},
            ]
        },
    )

    class Inspect(FixtureClassifier):
        def classify(self, masked_text):
            assert all(
                token in masked_text
                for token in (
                    "[EMAIL]",
                    "[PHONE]",
                    "[ACCOUNT]",
                    "[CODE]",
                    "[URL_PARAMS]",
                )
            )
            return super().classify(masked_text)

    counts, _ = build(**paths, classifier=Inspect())
    assert counts["demo-01"] == BatchCounts(
        inputs=11, rejected=10, accepted=1, new_templates=1
    )
    with closing(sqlite3.connect(paths["database"])) as db:
        assert dict(
            db.execute("SELECT reason,count(*) FROM rejections GROUP BY reason")
        ) == {
            "malformed_json": 2,
            "missing_field": 1,
            "invalid_batch_id": 1,
            "invalid_source_id": 1,
            "invalid_event_at": 1,
            "invalid_text": 3,
            "unexpected_field": 1,
        }
    output = capsys.readouterr()
    evidence = (
        paths["database"].read_bytes()
        + paths["output"].read_bytes()
        + (caplog.text + output.out + output.err).encode()
    )
    for value in [*secrets, "98765", "109988", "Email", "example.invalid"]:
        assert value.encode() not in evidence


def assert_matches_clean(paths):
    root = paths["database"].parent / "reference"
    build(FIXTURES, root / "db", root / "snapshot")
    assert state(paths["database"]) == state(root / "db")
    assert paths["output"].read_bytes() == (root / "snapshot").read_bytes()


def test_batch_rollback_and_retry(paths):
    class Interrupted(FixtureClassifier):
        calls = 0

        def classify(self, masked_text):
            self.calls += 1
            if self.calls == 12:
                raise RuntimeError("injected")
            return super().classify(masked_text)

    with pytest.raises(RuntimeError, match="injected"):
        build(**paths, classifier=Interrupted())
    assert not paths["output"].exists()
    with closing(sqlite3.connect(paths["database"])) as db:
        for table, expected in (
            ("batches", 1),
            ("templates", 8),
            ("records", 8),
            ("rejections", 0),
        ):
            assert db.execute(f"SELECT count(*) FROM {table}").fetchone() == (expected,)
    counts, _ = build(**paths)
    assert counts["demo-01"].replayed == 8
    assert counts["demo-02"] == SECOND
    assert_matches_clean(paths)


def test_publication_failure_and_recovery(paths, monkeypatch):
    build(**paths, through="demo-01")
    previous = paths["output"].read_bytes()

    def fail_replace(self, target):
        raise OSError("injected")

    with monkeypatch.context() as patch:
        patch.setattr(Path, "replace", fail_replace)
        with pytest.raises(OSError, match="injected"):
            build(**paths)
    assert paths["output"].read_bytes() == previous
    assert set(paths["output"].parent.iterdir()) == {paths["database"], paths["output"]}
    counts, _ = build(**paths)
    assert counts["demo-02"].replayed == 9
    assert_matches_clean(paths)


@pytest.mark.parametrize(
    "damage",
    [
        "UPDATE records SET version='stale'",
        "UPDATE records SET band='invalid'",
        "UPDATE records SET tactic='invalid'",
        "UPDATE records SET is_new=0 WHERE source_id='syn-001'",
        "UPDATE templates SET first_source='syn-010' WHERE first_source='syn-001'",
        "UPDATE records SET template_id=999 WHERE source_id='syn-010'",
    ],
)
def test_block_bad_state(paths, damage):
    build(**paths)
    paths["output"].write_bytes(b"previous")
    with closing(sqlite3.connect(paths["database"])) as db:
        db.execute(damage)
        db.commit()
    with pytest.raises((ValueError, sqlite3.IntegrityError)):
        build(**paths)
    assert paths["output"].read_bytes() == b"previous"


def test_reject_version_change(paths):
    class Replacement(FixtureClassifier):
        version = "different"

    build(**paths)
    previous = paths["output"].read_bytes()
    with pytest.raises(ValueError, match="version changed"):
        build(**paths, classifier=Replacement())
    assert paths["output"].read_bytes() == previous


def test_reject_manifest_reordering(paths):
    custom_inputs(paths, {"demo-01": [record(1, "A")], "demo-02": [record(2, "B")]})
    build(**paths)
    before = state(paths["database"])
    (paths["input_dir"] / "manifest.json").write_text(
        json.dumps({"synthetic": True, "batches": ["demo-02", "demo-01"]})
    )
    with pytest.raises((ValueError, sqlite3.IntegrityError)):
        build(**paths)
    assert state(paths["database"]) == before


def test_cli_with_custom_paths(paths, monkeypatch, capsys):
    from scamshield.pipeline.build import main

    custom_inputs(paths, {"demo-01": [record(1, "OTP 987654"), b"private_data"]})
    monkeypatch.setattr(
        "sys.argv",
        [
            "build",
            "--input-dir",
            str(paths["input_dir"]),
            "--database",
            str(paths["database"]),
            "--output",
            str(paths["output"]),
        ],
    )
    main()
    log = capsys.readouterr()
    assert json.loads(log.out)["stored"]["accepted"] == 1
    assert "987654" not in log.out + log.err
    assert "private_data" not in log.out + log.err
    assert paths["database"].exists() and paths["output"].exists()
