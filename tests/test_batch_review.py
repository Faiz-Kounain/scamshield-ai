"""INT-021F. Only public synthetic demo messages are ever passed to the baseline."""

import csv
import io
import json
import sys
import zipfile
from collections import Counter
from pathlib import Path
from types import SimpleNamespace
from xml.sax.saxutils import escape

import pytest

import batch_review as intake
from scamshield.core.contracts import RiskBand

# Engineering-only source check. This does not register a custodian candidate.
DEVELOPMENT_DIGEST = "9214cd528e8443322f65d4184214e419d4250b3d09cc003cdc118dbf9aca4213"
DEMO = Path(__file__).resolve().parents[1] / "data" / "synthetic"


def examples():
    seen = set()
    rows = []
    for fixture in sorted(DEMO.glob("demo-*.jsonl")):
        for line in fixture.read_text("utf8").splitlines():
            t = json.loads(line)["text"]
            key = intake.fingerprint(t)
            if not t.strip() or key in seen:
                continue
            seen.add(key)
            i = len(rows)
            truth = intake.LABELS[i % 4]
            rows.append(
                [
                    f"ID-{i:03}",
                    t,
                    truth,
                    intake.SCAMS[0] if truth == "Scam" else truth,
                    "English" if i % 2 == 0 else "Hinglish",
                    "SMS",
                    f"SF-{i // 2:03}",
                    "PrivateFixtureMarker",
                ]
            )
    return rows


def records():
    return [dict(zip(intake.FIELDS, row, strict=True)) for row in examples()]


def encode(rows):
    buf = io.StringIO(newline="")
    csv.writer(buf).writerows([intake.FIELDS, *rows])
    return buf.getvalue().encode("utf8")


def xml_table(rows, extra=""):
    content = []
    for i, line in enumerate([intake.FIELDS, *rows], 1):
        cells = "".join(
            f'<c r="{c}{i}" t="inlineStr"><is><t>{escape(v)}</t></is></c>'
            for c, v in zip("ABCDEFGH", line, strict=True)
        )
        content.append(f'<row r="{i}">{cells}</row>')
    fp = io.BytesIO()
    with zipfile.ZipFile(fp, "w") as z:
        z.writestr(
            "xl/workbook.xml",
            '<workbook><sheets><sheet name="Approved"/></sheets></workbook>',
        )
        z.writestr(
            "xl/worksheets/sheet1.xml",
            "<worksheet><sheetData>"
            + "".join(content)
            + "</sheetData>"
            + extra
            + "</worksheet>",
        )
    return fp.getvalue()


@pytest.fixture()
def private(tmp_path, monkeypatch):
    # Some Windows profiles have a parent Git repository. Tests use only public data.
    # Exercise the real digest check with a temporary test-only pin.
    # The custodian tool must continue to reject the development build.
    from evaluation.study import candidate_digest

    assert candidate_digest() == DEVELOPMENT_DIGEST
    monkeypatch.setattr(intake, "FROZEN", DEVELOPMENT_DIGEST)
    original = intake.external

    def test_path(path):
        if path.is_absolute() and path.resolve().is_relative_to(tmp_path):
            return path.resolve()
        return original(path)

    monkeypatch.setattr(intake, "external", test_path)
    items = examples()
    file = tmp_path / "approved.csv"
    file.write_bytes(encode(items))
    receipt = tmp_path / "signoff.json"
    receipt.write_text(
        json.dumps(
            {
                "file_sha256": intake.sha(file.read_bytes()),
                "review_sha256": intake.sha(b"engineering fixture"),
                "count": len(items),
                "privacy_checked": True,
                "rights_checked": True,
                "review_locked": True,
                "adjudicated": True,
                "category_gap_acknowledged": True,
                "retention_checked": True,
                "approved": True,
                "historical_clearance": True,
                "families_checked": True,
                "version": "public-demo",
                "reviewer": "reader",
                "adjudicator": "custodian",
            }
        ),
        encoding="utf8",
    )
    return file, receipt, tmp_path / "freeze"


def test_existing_digest_and_formats():
    assert intake.RULES_VERSION == "rules-v6"
    assert intake.FROZEN is None
    with pytest.raises(ValueError):
        intake.verify_core()
    assert (
        intake.CANDIDATES["rules-v5"]
        == "82cd2c554d3574d36b81c42fdbedca3859e8ce825a2b0d513ca2804eeeb1d098"
    )
    assert intake.CANDIDATES["rules-v5"] != intake.CANDIDATES["rules-v4"]
    rows = examples()
    assert intake.parse(encode(rows), ".csv") == intake.parse(xml_table(rows), ".xlsx")
    for fragment in [
        "<f/>",
        "<hyperlink/>",
        '<col hidden="1"/>',
        "<externalReference/>",
        "<definedName/>",
    ]:
        with pytest.raises(ValueError):
            intake.parse(xml_table(rows, fragment), ".xlsx")
    with pytest.raises(ValueError):
        intake.parse(b"wrong,columns\n", ".csv")
    with pytest.raises(ValueError):
        intake.parse(encode([rows[0][:-1]]), ".csv")


@pytest.mark.parametrize(
    ("col", "entry"),
    [
        (0, ""),
        (1, " "),
        (2, "unchecked"),
        (3, "Legitimate"),
        (4, "=A1"),
        (5, "unknown"),
        (6, " "),
        (7, " +A1"),
    ],
)
def test_invalid_cells(col, entry):
    rows = examples()
    rows[0][col] = entry
    with pytest.raises(ValueError):
        intake.parse(encode(rows), ".csv")


def test_normalized_duplicates_and_near_variants():
    rows = examples()
    a, b = rows[:2]
    b[0] = a[0].lower()
    with pytest.raises(ValueError):
        intake.parse(encode(rows), ".csv")
    rows = examples()
    a, b = rows[0], rows[-1]
    b[1] = a[1].swapcase()
    with pytest.raises(ValueError):
        intake.parse(encode(rows), ".csv")
    b[1] = a[1] + "!"
    with pytest.raises(ValueError):
        intake.parse(encode(rows), ".csv")
    b[6] = a[6]
    assert len(intake.parse(encode(rows), ".csv")) == len(rows)


def test_family_consistency():
    rows = records()
    before = intake.canonical(rows)
    a = intake.partition(rows)
    b = intake.partition(rows[::-1])
    assert a == b and intake.canonical(rows[::-1]) == before
    intake.assert_disjoint(a)
    assert Counter(v["message_id"] for part in a.values() for v in part) == Counter(
        x["message_id"] for x in rows
    )
    assert len(a["development"]) >= len(a["validation"])
    with pytest.raises(ValueError):
        intake.assert_disjoint({"x": [rows[0]], "y": [rows[1]]})
    with pytest.raises(ValueError):
        intake.partition(rows[:2])


def test_binary_denominators_and_exclusions():
    # Use published unit-test band counts and dummy result objects, no classification.
    def pair(truth, band):
        return ({intake.LABEL: truth}, SimpleNamespace(band=band))

    h, v, u = RiskBand
    rows = [pair("Scam", h)] * 4 + [pair("Scam", v)] + [pair("Scam", u)] * 3
    rows += (
        [pair("Legitimate", h)] * 2
        + [pair("Legitimate", v)] * 4
        + [pair("Legitimate", u)]
    )
    rows += [pair("Promotional spam", h), pair("Ambiguous", h)]
    bands, m = intake.summary(rows)
    assert m["n"] == 15 and (m["tp"], m["fn"], m["fp"], m["tn"]) == (4, 4, 2, 5)
    assert m["precision"] == pytest.approx(4 / 6)
    assert m["recall"] == 0.5 and m["f1"] == pytest.approx(8 / 14)
    assert m["accuracy"] == pytest.approx(9 / 15)
    assert m["recall_low"] < 0.5 < m["recall_high"]
    assert bands["Ambiguous"][h] == bands["Promotional spam"][h] == 1
    assert intake.summary(rows[-2:])[1]["precision"] is None


def test_private_boundary_and_errors(private, monkeypatch, capsys):
    src, receipt, output = private
    with pytest.raises(ValueError):
        intake.external(DEMO)
    with pytest.raises(ValueError):
        intake.external(Path("relative.csv"))
    monkeypatch.setattr(
        sys, "argv", ["utility", "prepare", str(src), str(receipt), str(output)]
    )
    for key in (
        "category_gap_acknowledged",
        "retention_checked",
        "review_locked",
        "adjudicated",
        "privacy_checked",
        "approved",
        "historical_clearance",
        "rights_checked",
        "families_checked",
        "file_sha256",
        "review_sha256",
        "count",
    ):
        data = json.loads(receipt.read_text("utf8"))
        original = receipt.read_bytes()
        data.pop(key)
        receipt.write_text(json.dumps(data), encoding="utf8")
        assert intake.main() == 1 and not output.exists()
        receipt.write_bytes(original)
    src.write_bytes(src.read_bytes() + b" ")
    assert intake.main() == 1 and not output.exists()
    stream = capsys.readouterr()
    assert not stream.out and str(src) not in stream.err
    assert "PrivateFixtureMarker" not in stream.err


def test_frozen_bundle_roundtrip(private, monkeypatch):
    from scamshield.core import detection

    src, receipt, root = private
    real = detection.analyze

    def unexpected(_):
        pytest.fail("Predicted during split or before authorization")

    monkeypatch.setattr(detection, "analyze", unexpected)
    intake.prepare(src, receipt, root)
    info = json.loads((root / "custodian.json").read_text("utf8"))
    assert info["dataset"] == intake.sha(intake.canonical(records()))
    assert info["seed"] == intake.SEED
    for stage in intake.STAGES:
        bundle = root / stage
        stamp = info["splits"][stage]["lock_sha256"]
        assert b"PrivateFixtureMarker" not in (bundle / "approved.csv").read_bytes()
        assert not (bundle / "opened.json").exists()
        dest = root.parent / ("out-" + stage)
        with pytest.raises(ValueError):
            intake.score(bundle, stage, "0" * 64, dest)
        with pytest.raises(ValueError):
            intake.score(bundle, intake.STAGES[2], stamp, dest)
        if stage != intake.STAGES[2]:
            with pytest.raises(ValueError):
                intake.score(bundle, intake.STAGES[2], stamp, dest, True)
        monkeypatch.setattr(detection, "analyze", real)
        intake.score(bundle, stage, stamp, dest, stage == intake.STAGES[2])
        monkeypatch.setattr(detection, "analyze", unexpected)
        cases = list(
            csv.DictReader((dest / "cases.csv").read_text("utf-8-sig").splitlines())
        )
        assert len(cases) == info["splits"][stage]["count"]
        assert all(
            len(row) == 9 and row["verification"] and row["rules_version"] == "rules-v6"
            for row in cases
        )
        assert (
            sum(1 for _ in (dest / "bands.csv").read_text("utf-8-sig").splitlines())
            >= 5
        )
        assert (dest / "complete.json").exists()
        for file in dest.iterdir():
            text = file.read_text("utf-8-sig")
            assert "PrivateFixtureMarker" not in text
            assert all(row[1] not in text for row in examples())
        if stage != intake.STAGES[0]:
            with pytest.raises(FileExistsError):
                intake.score(
                    bundle,
                    stage,
                    stamp,
                    dest.with_name("again"),
                    stage == intake.STAGES[2],
                )
        else:
            with (bundle / "approved.csv").open("ab") as h:
                h.write(b" ")
            with pytest.raises(ValueError):
                intake.score(bundle, stage, stamp, dest.with_name("changed"))


def test_recurring_signal_requires_distinct_families(tmp_path):
    from scamshield.core.contracts import AnalysisRequest
    from scamshield.core.detection import analyze

    rows = records()
    result = analyze(AnalysisRequest(text=rows[0]["message_text"]))
    rows[0][intake.LABEL] = rows[1][intake.LABEL] = rows[2][intake.LABEL] = (
        "Legitimate" if result.band == RiskBand.HIGH else "Scam"
    )
    intake.report(tmp_path, [(r, result) for r in rows[:3]], "development")
    repeated = list(
        csv.DictReader((tmp_path / "recurring.csv").read_text("utf-8-sig").splitlines())
    )
    assert any(
        int(r["distinct_families"]) == 2 and r["dimension"] == "overall"
        for r in repeated
    )


def test_digest_and_export_guards(monkeypatch, tmp_path):
    import evaluation.study

    monkeypatch.setattr(intake, "FROZEN", DEVELOPMENT_DIGEST)
    monkeypatch.setattr(evaluation.study, "candidate_digest", lambda: "changed")
    with pytest.raises(ValueError):
        intake.verify_core()
    with pytest.raises(ValueError):
        intake.write_csv(tmp_path / "unsafe.csv", [["=1"]])


def test_review_and_adjudication_roles_are_distinct(private):
    for row in examples():
        assert len(row) == len(intake.FIELDS)
    src, receipt, output = private
    data = json.loads(receipt.read_text("utf8"))
    data["adjudicator"] = data["reviewer"]
    receipt.write_text(json.dumps(data), encoding="utf8")
    with pytest.raises(ValueError):
        intake.prepare(src, receipt, output)
    assert not output.exists()


def test_rejects_mixed_truth_before_allocation(private):
    src, receipt, output = private
    rows = examples()
    rows[0][3] = intake.LABELS[2]
    src.write_bytes(encode(rows))
    att = json.loads(receipt.read_text("utf8"))
    att["file_sha256"] = intake.sha(src.read_bytes())
    receipt.write_text(json.dumps(att), encoding="utf8")
    with pytest.raises(ValueError):
        intake.prepare(src, receipt, output)
    assert not output.exists()


def test_rejects_previous_candidate_even_with_matching_lock_digest(private):
    src, receipt, root = private
    intake.prepare(src, receipt, root)
    bundle = root / "development"
    path = bundle / "lock.json"
    lock = json.loads(path.read_text("utf8"))
    lock["candidate"] = intake.CANDIDATES["rules-v4"]
    path.write_text(json.dumps(lock), encoding="utf8")
    output = root.parent / "other-candidate"
    with pytest.raises(ValueError):
        intake.score(bundle, "development", intake.sha(path.read_bytes()), output)
    assert not output.exists()


def test_cross_stage_and_lock_protection(private):
    src, receipt, root = private
    intake.prepare(src, receipt, root)
    path = root / "development"
    token = intake.sha((path / "lock.json").read_bytes())
    with pytest.raises(ValueError):
        intake.score(path, "validation", token, root.parent / "mismatch")
    with pytest.raises(ValueError):
        intake.score(path, "development", token, path / "nested")
    assert not (path / "opened.json").exists()
    with (path / "lock.json").open("ab") as handle:
        handle.write(b" ")
    with pytest.raises(ValueError):
        intake.score(path, "development", token, root.parent / "mismatch")


def test_fixture_split_does_not_depend_on_source_order_or_current_clock(private):
    src, receipt, root = private
    intake.prepare(src, receipt, root)
    alternate = examples()[::-1]
    other = src.with_name("reordered.csv")
    other.write_bytes(encode(alternate))
    att = json.loads(receipt.read_text("utf8"))
    att["file_sha256"] = intake.sha(other.read_bytes())
    receipt.write_text(json.dumps(att), encoding="utf8")
    again = root.with_name("second-run")
    intake.prepare(other, receipt, again)
    for stage in intake.STAGES:
        for f in ("approved.csv", "lock.json"):
            assert (again / stage / f).read_bytes() == (root / stage / f).read_bytes()
    first = json.loads((root / "custodian.json").read_text("utf8"))
    second = json.loads((again / "custodian.json").read_text("utf8"))
    assert first["source_sha256"] != second["source_sha256"]
    assert first["assignment_sha256"] == second["assignment_sha256"]
    assert first["dataset"] == second["dataset"]


def test_family_ratio_when_feasible():
    # Only group metadata, with opaque handles derived from the public rows.
    entries = records()[:5]
    for row in entries:
        row[intake.FAMILY] = row["message_id"]
        row[intake.LABEL] = intake.LABELS[0]
        row[intake.CATEGORY] = intake.SCAMS[0]
    assert [len(items) for items in intake.partition(entries).values()] == [3, 1, 1]


def test_approved_sheet_rejects_active_input():
    rows = examples()
    for bad in ("=1", "@A1", " +A1", "-1", "\u200b"):
        rows[0][1] = bad
        with pytest.raises(ValueError):
            intake.parse(xml_table(rows), ".xlsx")
    with pytest.raises(ValueError):
        intake.parse(encode([[""] * len(intake.FIELDS)]), ".csv")
