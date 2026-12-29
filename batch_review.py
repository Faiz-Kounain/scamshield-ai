"""Custodian-only preparation and scoring. No message analysis during preparation."""

import argparse
import csv
import hashlib
import io
import json
import math
import os
import re
import sys
import unicodedata
import zipfile
from collections import Counter, defaultdict
from datetime import UTC, datetime
from itertools import combinations
from pathlib import Path
from xml.etree import ElementTree as ET

from scamshield.core.cues import RULES_VERSION

ROOT = Path(__file__).resolve().parent
FIELDS = (
    "message_id",
    "message_text",
    "expected_label",
    "scam_category",
    "language",
    "source_type",
    "scenario_family",
    "labeling_notes",
)
LABELS = ("Scam", "Legitimate", "Promotional spam", "Ambiguous")
SCAMS = (
    "Banking and KYC",
    "Employment",
    "Investment",
    "OTP and credentials",
    "Payment and UPI",
    "Delivery and impersonation",
)
CHANNELS = ("SMS", "Messaging app", "Email", "Social media", "Other")
STAGES = ("development", "validation", "exploratory")
WEIGHTS = (3, 1, 1)
SEED = "INT-021E-v1"
# Keep historical locks tied to their exact source tree. Rebuilding the
# application with a different rules version cannot reopen a prior bundle.
CANDIDATES = {
    "rules-v4": "f820c6e72c0fdfeb2642147e7208f47e458bc0d8705f2914f0c74dbb1e5c7099",
    "rules-v5": "82cd2c554d3574d36b81c42fdbedca3859e8ce825a2b0d513ca2804eeeb1d098",
}
FROZEN = CANDIDATES.get(RULES_VERSION)
LIMIT = 400
LABEL, CATEGORY, FAMILY = FIELDS[2], FIELDS[3], FIELDS[6]


def check(condition):
    if not condition:
        raise ValueError("Private intake check failed")


def sha(data):
    return hashlib.sha256(data).hexdigest()


def external(path):
    # Reject repository and worktree locations, including sibling worktrees.
    check(path.is_absolute() and not path.is_symlink() and ".." not in path.parts)
    if os.name == "nt":
        check(not str(path).startswith("\\\\\\\\") and ":" not in str(path)[2:])
    check(not any(x.is_symlink() or x.is_junction() for x in (path, *path.parents)))
    dest = path.resolve()
    check(not dest.is_relative_to(ROOT))
    check(not any((p / ".git").exists() for p in (dest, *dest.parents)))
    return dest


def read_file(path):
    check(
        not path.is_symlink()
        and path.is_file()
        and 0 < path.stat().st_size <= 4_000_000
    )
    return path.read_bytes()


def excel(data):
    """Values-only single-sheet Office Open XML. Reject active or ambiguous inputs."""
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        contents = z.infolist()
        check(
            len(contents) <= 80 and len({i.filename for i in contents}) == len(contents)
        )
        check(sum(i.file_size for i in contents) < 12_000_000)
        for entry in contents:
            name = entry.filename.lower()
            check(
                not re.search(
                    "external|connections|vba|embeddings|activex|calcchain|scripts|macros|customxml|comments|querytables",
                    name,
                )
            )
            check(name.endswith((".xml", ".rels")))
            doc = z.read(entry)
            check(b"\0" not in doc and b"<!" not in doc)
            doc.decode("utf-8-sig")
            for el in ET.fromstring(doc).iter():
                check(
                    el.tag.split("}")[-1]
                    not in {
                        "f",
                        "hyperlink",
                        "oleObject",
                        "definedName",
                        "externalReference",
                        "drawing",
                        "tableParts",
                    }
                )
                check(el.get("TargetMode", "Internal") == "Internal")
        sheets = ET.fromstring(z.read("xl/workbook.xml")).findall(".//{*}sheet")
        check(len(sheets) == 1 and sheets[0].get("state", "visible") == "visible")
        check(
            [
                name
                for name in z.namelist()
                if name.startswith("xl/worksheets/") and name.endswith(".xml")
            ]
            == ["xl/worksheets/sheet1.xml"]
        )
        strings = []
        if "xl/sharedStrings.xml" in z.namelist():
            strings = [
                "".join(t.text or "" for t in cell.findall(".//{*}t"))
                for cell in ET.fromstring(z.read("xl/sharedStrings.xml")).findall(
                    "{*}si"
                )
            ]
        sheet = ET.fromstring(z.read("xl/worksheets/sheet1.xml"))
        check(
            not sheet.findall('.//*[@hidden="1"]')
            and not sheet.findall('.//*[@hidden="true"]')
        )
        seen = set()
        for nr, line in enumerate(sheet.findall("{*}sheetData/{*}row"), 1):
            check(line.get("r") == str(nr) and nr <= LIMIT + 1)
            values = [""] * len(FIELDS)
            for cell in line.findall("{*}c"):
                ref = cell.get("r", "")
                check(re.fullmatch("[A-H]" + str(nr), ref) and ref not in seen)
                seen.add(ref)
                kind = cell.get("t")
                v = cell.findtext("{*}v", "")
                if kind == "s":
                    check(v.isdecimal() and int(v) < len(strings))
                    v = strings[int(v)]
                elif kind == "inlineStr":
                    v = "".join(t.text or "" for t in cell.findall(".//{*}t"))
                else:
                    check(not v)
                values[ord(ref[0]) - 65] = v
            yield values


def fingerprint(text):
    value = unicodedata.normalize("NFKC", text).casefold()
    return " ".join(re.sub(r"\[[a-z_]+\]|<[^>]+>|\d+", "~", value).split())


def parse(data, suffix):
    from scamshield.core.contracts import MAX_BODY_BYTES, AnalysisRequest

    check(suffix in (".xlsx", ".csv"))
    lines = (
        excel(data)
        if suffix == ".xlsx"
        else csv.reader(io.StringIO(data.decode("utf-8-sig"), newline=""), strict=True)
    )
    check(tuple(next(lines)) == FIELDS)
    records = []
    ids = set()
    seen = set()
    grams = []
    for index, line in enumerate(lines, 2):
        if not any(value.strip() for value in line):
            continue
        check(index <= LIMIT + 1 and len(line) == len(FIELDS))
        values = [
            unicodedata.normalize("NFC", x.replace("\r\n", "\n").replace("\r", "\n"))
            for x in line
        ]
        check(
            all(
                any(not ch.isspace() and unicodedata.category(ch)[0] != "C" for ch in v)
                and not re.search(
                    r"^[\s\u200b\ufeff]*[=+@-]|[\x00-\x08\x0b-\x1f\x7f\u202a-\u202e\ufeff]",
                    v,
                )
                for v in values
            )
        )
        mid, body, label, category, lang, source, family, notes = values
        check(re.fullmatch(r"[A-Za-z]{2}-[0-9]{3,6}", mid) and mid.lower() not in ids)
        check(re.fullmatch(r"[A-Z]{2}-[0-9]{3,6}", family))
        check(body == body.strip() and all(ord(c) >= 32 or c == "\n" for c in body))
        check(
            label in LABELS
            and (category in SCAMS if label == LABELS[0] else category == label)
        )
        check(lang in {"English", "Hindi", "Hinglish", "Hindi / English", "Other"})
        check(source in CHANNELS and len(notes) <= 600)
        check(len(body) <= 2000 and len(body.strip()) > 0)
        check(
            all(
                unicodedata.category(ch) != "Cf" or ch in "\u200c\u200d"
                for ch in body + notes
            )
        )
        check(
            not re.search(
                r"(?i)https?:|www\.|@|\d{4,}|(?:\d[ .-]*){5,}|\b[\w-]+\.(?:com|net|org|in|io|co|app|ly|xyz|ru|me)\b",
                body + " " + notes,
            )
        )
        check(
            len(json.dumps({"text": body}, ensure_ascii=False).encode())
            <= MAX_BODY_BYTES
        )
        AnalysisRequest(text=body)
        norm = fingerprint(body)
        check(norm and norm not in seen)
        tri = {norm[i : i + 3] for i in range(len(norm) - 2)}
        for other, f in grams:
            if tri and 5 * len(tri & other) >= 4 * len(tri | other):
                check(f == family.casefold())
        grams.append((tri, family.casefold()))
        seen.add(norm)
        ids.add(mid.lower())
        records.append(dict(zip(FIELDS, values, strict=True)))
    check(records)
    return sorted(records, key=lambda v: v["message_id"])


def canonical(rows):
    return b"".join(
        (
            json.dumps(v, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
            + "\n"
        ).encode()
        for v in sorted(rows, key=lambda x: x["message_id"])
    )


def partition(rows):
    """Greedy whole-family allocation, then best improving moves and swaps."""
    families = defaultdict(list)
    for r in rows:
        families[r[FAMILY].casefold()].append(r)

    def order(group):
        return (
            -len(group),
            sha(
                (SEED + "|" + ",".join(sorted(r["message_id"] for r in group))).encode()
            ),
        )

    groups = sorted(families.values(), key=order)
    check(len(groups) >= 3 and all(groups))

    def counts(group):
        return Counter(
            (key, r[key]) for r in group for key in (LABEL, CATEGORY)
        ) + Counter({"size": len(group)})

    totals = counts(rows)
    stats = [counts(g) for g in groups]
    bins = [Counter() for _ in STAGES]
    places = []

    # Scale squared loss by 100 so all comparisons and tie breaks are exact.
    def loss(j):
        return sum(
            (1 if k[0] == CATEGORY else 4) * (5 * bins[j][k] - WEIGHTS[j] * v) ** 2
            for k, v in totals.items()
        )

    def delta(j, add, remove=None):
        before = loss(j)
        if remove is not None:
            bins[j].subtract(stats[remove])
        bins[j].update(stats[add])
        change = loss(j) - before
        bins[j].subtract(stats[add])
        if remove is not None:
            bins[j].update(stats[remove])
        return change

    for i, stat in enumerate(stats):
        j = min(range(3), key=lambda s: delta(s, i))
        places.append(j)
        bins[j].update(stat)
    while True:
        best = (0,)
        for i, a in enumerate(places):
            if bins[a]["size"] > stats[i]["size"]:
                for b in range(3):
                    if a != b:
                        bins[a].subtract(stats[i])
                        cost = loss(a)
                        bins[a].update(stats[i])
                        best = min(best, (delta(b, i) + cost - loss(a), i, b, -1))
            for k in range(i + 1, len(groups)):
                b = places[k]
                if a != b:
                    best = min(best, (delta(a, k, i) + delta(b, i, k), i, b, k))
        if best[0] >= 0:
            break
        _, i, b, k = best
        a = places[i]
        bins[a].subtract(stats[i])
        bins[b].update(stats[i])
        places[i] = b
        if k >= 0:
            bins[b].subtract(stats[k])
            bins[a].update(stats[k])
            places[k] = a
    result = {stage: [] for stage in STAGES}
    for g, j in zip(groups, places):
        result[STAGES[j]].extend(g)
    check(all(result.values()))
    return {s: sorted(v, key=lambda row: row["message_id"]) for s, v in result.items()}


def utc():
    return datetime.now(UTC).isoformat(timespec="seconds")


def write_csv(path, rows):
    with path.open("x", encoding="utf-8-sig", newline="") as f:
        # Export only fixed vocabularies, literal text and opaque handles.
        writer = csv.writer(f, quoting=csv.QUOTE_ALL)
        for line in rows:
            check(
                all(
                    not isinstance(x, str)
                    or not x.lstrip(" \t\r\n\ufeff\u200b").startswith(
                        ("=", "+", "-", "@")
                    )
                    for x in line
                )
            )
            writer.writerow(["NA" if x is None else x for x in line])


def save(path, body):
    with path.open("x", encoding="utf8") as f:
        json.dump(
            body, f, ensure_ascii=False, sort_keys=True, indent=2, allow_nan=False
        )


def verify_core():
    from evaluation.study import candidate_digest
    from scamshield.core.masking import MASKING_VERSION
    from scamshield.pipeline.classification import NORMALIZATION_VERSION

    check((MASKING_VERSION, NORMALIZATION_VERSION) == ("mask-v2", "normalize-v1"))
    check(FROZEN is not None and candidate_digest() == FROZEN)


def prepare(source, receipt, output):
    # Only an offline custodian can attest to consent, judgment and prior exposure.
    data = read_file(external(source))
    receipt_bytes = read_file(external(receipt))
    att = json.loads(receipt_bytes)
    check(isinstance(att, dict))
    check(att.get("file_sha256") == sha(data))
    for key in (
        "review_locked",
        "adjudicated",
        "privacy_checked",
        "rights_checked",
        "families_checked",
        "historical_clearance",
        "approved",
    ):
        check(att.get(key) is True)
    for key in ("reviewer", "adjudicator", "version"):
        check(re.fullmatch("[A-Za-z0-9_-]{2,32}", att.get(key, "")))
    check(att["reviewer"].casefold() != att["adjudicator"].casefold())
    check(re.fullmatch("[a-f0-9]{64}", att.get("review_sha256", "")))
    verify_core()
    rows = parse(data, source.suffix.lower())
    check(att.get("count") == len(rows) and 3 <= len(rows) <= LIMIT)
    check(
        att["review_sha256"] != att["file_sha256"]
        and att["review_sha256"] != sha(receipt_bytes)
    )
    check(att.get("category_gap_acknowledged") is True)
    check(att.get("retention_checked") is True)
    bins = partition(rows)
    output = external(output)
    output.mkdir(mode=0o700, exist_ok=False)
    assert_disjoint(bins)
    freeze = sha(canonical(rows))
    manifest = {
        "dataset": freeze,
        "frozen_at": utc(),
        "seed": SEED,
        "version": att["version"],
        "approval_sha256": sha(receipt_bytes),
        "assignments": {},
        "splits": {},
    }
    for stage, part in bins.items():
        # The private master alone retains the review rationale.
        part = [{**r, FIELDS[-1]: "Adjudicated"} for r in part]
        dest = output / stage
        dest.mkdir(mode=0o700)
        file = dest / "approved.csv"
        write_csv(file, [FIELDS, *([r[k] for k in FIELDS] for r in part)])
        lock = {
            "stage": stage,
            "sha256": sha(file.read_bytes()),
            "digest": sha(canonical(part)),
            "candidate": FROZEN,
            "dataset": freeze,
            "count": len(part),
            "families": len({v[FAMILY] for v in part}),
        }
        save(dest / "lock.json", lock)
        manifest["assignments"].update({r["message_id"]: stage for r in part})
        manifest["splits"][stage] = {
            **lock,
            "lock_sha256": sha((dest / "lock.json").read_bytes()),
            "counts": {
                key: dict(Counter(r[key] for r in part))
                for key in (LABEL, CATEGORY, "language", FAMILY)
            },
            "missing_labels": sorted(set(LABELS) - {r[LABEL] for r in part}),
        }
    manifest["assignment_sha256"] = sha(
        json.dumps(
            manifest["assignments"], sort_keys=True, separators=(",", ":")
        ).encode()
    )
    manifest["source_sha256"] = sha(data)
    manifest["review_sha256"] = att["review_sha256"]
    manifest["python"] = sys.version.split()[0]
    manifest["utility_sha256"] = sha(
        Path(__file__).read_bytes().replace(b"\r\n", b"\n")
    )
    save(output / "custodian.json", manifest)


def assert_disjoint(bins):
    for key in ("message_id", FAMILY):
        sets = [{v[key].casefold() for v in rows} for rows in bins.values()]
        check(all(a.isdisjoint(b) for a, b in combinations(sets, 2)))


def intervals(x, n):
    # Approximate Wilson 95% intervals under independent sampling.
    if not n:
        return None, None
    p = x / n
    z = 1.95996398454
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return (p + z * z / (2 * n) - h) / (1 + z * z / n), (p + z * z / (2 * n) + h) / (
        1 + z * z / n
    )


def summary(pairs):
    from evaluation.study import binary
    from scamshield.core.contracts import RiskBand

    counts = {name: {risk.value: 0 for risk in RiskBand} for name in LABELS}
    for row, result in pairs:
        counts[row[LABEL]][result.band.value] += 1
    metrics = binary({"scam": counts["Scam"], "legitimate": counts["Legitimate"]})
    for metric, top, bottom in [
        ("precision", "tp", "fp"),
        ("recall", "tp", "fn"),
        ("false_positive_rate", "fp", "tn"),
    ]:
        success = metrics[top]
        trials = success + metrics[bottom]
        metrics[metric + "_denominator"] = trials
        metrics[metric + "_low"], metrics[metric + "_high"] = intervals(success, trials)
    return counts, metrics


def gaps(result, truth):
    from scamshield.core.contracts import RiskBand
    from scamshield.core.cues import CHECK

    if result.band == RiskBand.HIGH:
        if truth == "Legitimate":
            yield "legitimate_high"
        if truth == "Promotional spam":
            yield "promotion_high_review"
        if truth == "Ambiguous":
            yield "ambiguous_high_review"
        if not result.cues:
            yield "high_missing_evidence"
    elif truth == "Scam":
        yield "miss_" + result.band.name.lower()
        if not result.cues:
            yield "miss_without_cues"
    if result.verification_step == CHECK:
        yield "generic_guidance_review"
    if not result.cues:
        yield "no_cue_review"


def report(folder, pairs, stage):
    from evaluation.study import audit
    from scamshield.core.contracts import RiskBand

    rows = [
        [
            "message_id",
            "band",
            "evidence_ids",
            "reviewed_evidence",
            "reasons",
            "verification",
            "uncertainty",
            "review_flags",
            "rules_version",
        ]
    ]
    tally = defaultdict(set)
    groups = defaultdict(list)
    for row, r in pairs:
        flags = list(gaps(r, row[LABEL]))
        rows.append(
            [
                row["message_id"],
                r.band.value,
                " | ".join(c.id.value for c in r.cues) or "none",
                " | ".join(c.excerpt for c in r.cues) or "none",
                " | ".join(c.reason for c in r.cues) or "none",
                r.verification_step,
                r.uncertainty,
                " | ".join(flags) or "none",
                r.rules_version,
            ]
        )
        for dim, value in [
            ("overall", "all"),
            ("category", row[CATEGORY]),
            ("language", row["language"]),
        ]:
            groups[(dim, value)].append((row, r))
            for flag in flags:
                tally[(dim, value, flag)].add(row[FAMILY].casefold())
    write_csv(folder / "cases.csv", rows)
    table = []
    profiles = [["dimension", "group", "truth", *(b.value for b in RiskBand), "total"]]
    for (dim, value), part in sorted(groups.items()):
        dist, metrics = summary(part)
        if not table:
            table.append(["dimension", "group", *metrics])
        table.append([dim, value, *metrics.values()])
        for name, bands in dist.items():
            profiles.append([dim, value, name, *bands.values(), sum(bands.values())])
    write_csv(folder / "metrics.csv", table)
    write_csv(folder / "bands.csv", profiles)
    write_csv(
        folder / "recurring.csv",
        [
            ["dimension", "group", "review_flag", "distinct_families"],
            *[[*k, len(v)] for k, v in sorted(tally.items()) if len(v) >= 2],
        ],
    )
    save(
        folder / "audit.json",
        {
            "stage": stage,
            "guidance": audit([r for _, r in pairs]),
            "source": FROZEN,
            "rules": RULES_VERSION,
            "time_utc": utc(),
            "python": sys.version.split()[0],
            "scope": "exploratory research only",
        },
    )


def score(bundle, stage, digest, output, unlock=False):
    check(stage in STAGES and (stage == STAGES[2]) == unlock)
    verify_core()
    folder = external(bundle)
    check(folder.name == stage)
    lockfile = external(folder / "lock.json")
    payload = read_file(lockfile)
    check(isinstance(digest, str) and digest == sha(payload))
    lock = json.loads(payload)
    check(lock["stage"] == stage and lock["candidate"] == FROZEN)
    check(
        isinstance(lock.get("dataset"), str)
        and re.fullmatch("[a-f0-9]{64}", lock["dataset"])
    )
    data = read_file(external(folder / "approved.csv"))
    check(sha(data) == lock["sha256"])
    rows = parse(data, ".csv")
    check(len(rows) == lock["count"] and sha(canonical(rows)) == lock["digest"])
    output = external(output)
    check(not output.is_relative_to(folder) and not output.exists())
    # Atomic reservation protects against an accidental second look in this bundle.
    if stage != STAGES[0]:
        save(
            folder / "opened.json", {"utc": utc(), "lock": digest, "candidate": FROZEN}
        )
    output.mkdir(mode=0o700)
    from scamshield.core.contracts import AnalysisRequest
    from scamshield.core.detection import analyze

    predictions = {
        r["message_id"]: analyze(AnalysisRequest(text=r["message_text"])) for r in rows
    }
    check(all(r.rules_version == RULES_VERSION for r in predictions.values()))
    verify_core()
    report(output, [(r, predictions[r["message_id"]]) for r in rows], stage)
    save(
        output / "complete.json",
        {"lock": digest, "records": len(rows), "partition": lock["digest"]},
    )


def main():
    ap = argparse.ArgumentParser(
        description="Offline evaluation for a private custodian"
    )
    sub = ap.add_subparsers(dest="command", required=True)
    prep = sub.add_parser("prepare")
    prep.add_argument("source", type=Path)
    prep.add_argument("receipt", type=Path)
    prep.add_argument("output", type=Path)
    run = sub.add_parser("score")
    run.add_argument("bundle", type=Path)
    run.add_argument("stage", choices=STAGES)
    run.add_argument("digest")
    run.add_argument("output", type=Path)
    run.add_argument("--open-once", action="store_true")
    args = ap.parse_args()
    try:
        if args.command == "prepare":
            prepare(args.source, args.receipt, args.output)
        else:
            score(args.bundle, args.stage, args.digest, args.output, args.open_once)
    except Exception:  # noqa: BLE001 - never expose private exception chains at the CLI.
        print(
            "Stopped. Check the approval, private paths, record schema, family overlap, candidate and receipt. Treat partial output as invalid.",
            file=sys.stderr,
        )
        return 1
    print("Complete. Keep all outputs private.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
