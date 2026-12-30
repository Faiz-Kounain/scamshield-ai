# INT-021I-A - Rules-v5 acceptance protocol

**Prepared, awaiting independent authorship.** The local candidate is the first commit adding this file on evaluation/real-world-v1. Record its full Git object ID from the owner's handoff alongside the digest below. Its parent is v1.0.0 at c4d6be31adfe65f6b06b6e9402bf3438a2a8fe86. The educational prototype remains subject to the [historical decision](05-independent-acceptance.md). The [development comparison](11-contextual-development.md) informed implementation.

The rules-v5 candidate uses mask-v2 and normalize-v1. The [source fingerprint](../evaluation/study.py) is `82cd2c554d3574d36b81c42fdbedca3859e8ce825a2b0d513ca2804eeeb1d098`. It hashes sorted Python paths and LF-normalized content under scamshield and evaluation. The commit pins the frontend, tests and remaining files. Use Python 3.12 with the pinned dependencies. Keep the protected collection, custody files, exploratory bundles and previous studies separate from this exercise.

## Handoff for the author

The custodian supplies **only this section** to a fresh author and independent label reviewer after recording the commit and freeze time. Keep them outside the checkout and previous conversations. Both must attest that they have never inspected rules-v5 source, development examples, previous candidate responses or detailed detector weaknesses. Record prior aggregate exposure, roles, authorship tools and any shared context privately. This development session has implementation knowledge and cannot establish independent authorship. A new chat alone gives insufficient evidence of independence.

Write 40 fictional, sanitized SMS or chat messages with 20 intentionally deceptive requests and 20 legitimate controls, including urgent legitimate reminders. Cover a range of everyday situations, lengths and wording within the intended English scope. Decide ground truth, observable cues and independent verification routes before any predictions. Resolve unclear labels with the second reviewer before freeze. Document the mix and decision reasons privately. Use opaque case IDs and family IDs. Group all variants of a scenario, campaign or paraphrase together. Prefer distinct families. Use fictional identifiers and inert placeholders only. Keep source text, labels and notes outside Git, cloud folders, CI, chat and application storage. Keep every supplied destination inert.

Use one UTF-8 JSON object without a BOM, duplicate keys or extra fields. See the field definitions below. All strings must be trimmed and nonempty. Use visible text, valid Unicode and no control characters. Use unique IDs and unique normalized messages.

| Object | Required fields |
| --- | --- |
| Root | version, cases and labels. Each array contains 40 objects. |
| Each case | case_id and family_id are opaque strings. text contains 1-2,000 Unicode code points. |
| Each label | case_id matches exactly one case. truth is scam or legitimate. expected_cues is an array of short phrases supported by the text, empty where appropriate. expected_action describes an independent verification step. |
| Field limits | version and both ID fields use 1-32 ASCII letters, digits, dots, underscores or hyphens. Each expected phrase and action has at most 240 characters. |

Deliver the proposal directly to the offline custodian. Keep authors and developers away from detector outcomes during authoring.

## Custodian procedure

1. Record the owner-supplied commit and digest before authoring. Use a dedicated clean, detached checkout of that commit and a trusted virtual environment outside the checkout. Run offline from its root. Record UTC, OS, Python and package versions. Keep the case file in a separate access-controlled, encrypted local directory outside all repositories. Disable transcripts, sync, traces and debugging.
2. Have a separate custodian screen masked, case-folded, whitespace-normalized duplicates, near matches and semantic family overlap against public demos, development, earlier studies and any authorized historical family index. Keep those references away from authors. Exclude exposed families before locking. Document comparison scope, unresolved overlap and reviewer independence. An incomplete clearance or author exposure leaves independent acceptance pending. Use only the authorized synthetic references for screening.
3. Validate the exact schema with the [runner](../evaluation/runner.py). Record the resulting byte SHA-256, UTC date, version, family counts, signed labels, expected actions and independence statement privately. Keep a read-only copy and give the operator the trusted hash separately. Keep the raw file and the ledger under independent custody. Release only the checksum and attestation before scoring.

~~~powershell
$python = Read-Host "Absolute path to the trusted environment's python.exe"
$bundle = Read-Host "Absolute private JSON path"
& $python -B -m evaluation.runner $bundle
if ($LASTEXITCODE) { throw 'Bundle validation failed' }
~~~

4. Reserve a single run in the private custody ledger. Use the following block in the same PowerShell session. It checks the checkout, hashes and schema before opening a one-use record. A partial run consumes the opening. Retain the private output for human review. The existing locked historical replay and exploratory split commands have separate inputs and purposes.

~~~powershell
$commit = Read-Host "Full trusted candidate commit"
$hash = Read-Host "Trusted JSON SHA-256"
@'
import hashlib
import json
import subprocess
import sys
import unicodedata
from pathlib import Path

from evaluation.runner import Bundle, evaluate
from evaluation.study import audit, binary, candidate_digest
from scamshield.core.contracts import AnalysisRequest
from scamshield.core.detection import analyze
from scamshield.core.inputs import decode_json

source = "82cd2c554d3574d36b81c42fdbedca3859e8ce825a2b0d513ca2804eeeb1d098"
path = Path(sys.argv[1]).resolve()
commit, expected = sys.argv[2:]
root = Path.cwd().resolve()


def check(ok):
    if not ok:
        raise ValueError()


def verify():
    def git(*args):
        return subprocess.check_output(["git", *args], text=True).strip()

    check(git("rev-parse", "HEAD") == commit)
    check(Path(git("rev-parse", "--show-toplevel")).resolve() == root)
    check(not git("status", "--porcelain", "--untracked-files=all"))
    check(candidate_digest() == source)
    check(hashlib.sha256(path.read_bytes()).hexdigest() == expected.lower())


try:
    check(sys.flags.optimize == 0)
    check(not path.is_relative_to(root))
    check(not any((p / ".git").exists() for p in path.parents))
    verify()
    raw = path.read_bytes()
    check(hashlib.sha256(raw).hexdigest() == expected.lower())
    bundle = Bundle.model_validate(decode_json(raw))
    messages = {}
    for case in bundle.cases:
        key = " ".join(unicodedata.normalize("NFKC", case.text).casefold().split())
        check(key not in messages)
        messages[key] = case.text
    check(len(messages) == 40)
    with path.with_name("opened.json").open("x", encoding="utf8") as marker:
        json.dump(dict(commit=commit, source=source, bundle=expected), marker)
    predictions = {}
    for case in bundle.cases:
        result = analyze(AnalysisRequest(text=case.text))
        check(result.rules_version == "rules-v5")
        predictions[case.case_id] = result
    cache = {c.text: predictions[c.case_id] for c in bundle.cases}
    matrix = evaluate(bundle, cache.__getitem__)
    verify()
    report = dict(commit=commit, source=source, bundle=expected,
                  bands=matrix, metrics=binary(matrix), checks=audit(list(cache.values())),
                  responses={k: v.model_dump(mode="json", by_alias=True)
                             for k, v in predictions.items()})
    with path.with_name("acceptance-private.json").open("x", encoding="utf8") as out:
        json.dump(report, out, ensure_ascii=False, indent=2)
    print(json.dumps(matrix))
except Exception:
    sys.exit("Study stopped. Secure any partial files and check the opening ledger.")
'@ | & $python -B - $bundle $commit $hash
if ($LASTEXITCODE) { throw 'Stop and record the failure privately' }
~~~

5. Check the bundle and candidate hashes after scoring. Keep the output offline and read-only. Record start and end UTC, band totals by truth, TP, FN, FP and TN, precision, recall, F1 and accuracy. High concern is positive. Both other bands count as misses on scams and true negatives on legitimate cases. Report undefined ratios as unavailable. Record every failure. Retire exposed families before future tuning and record compromised openings. A new candidate needs a fresh study.

## Independent explanation review

Review every response against its message before revealing the label. Then compare with the frozen expected cues and action. Record pass, fail or unresolved with a brief reason per dimension and opaque ID privately. A second reviewer resolves disagreements from the frozen record. Report counts out of 40 and the High-specific evidence denominator. Keep semantic review separate from literal phrase overlap and automated coverage counts.

| Dimension | Evidence for a pass |
| --- | --- |
| Specificity | The summary identifies the supported request, links the context to the band and explains the possible consequence. For a fragment it identifies missing information. |
| Evidence | Each excerpt is present in masked text. Each reason respects negation, quoted material and who is asked to act. Every High decision has at least one supporting cue that justifies escalation. |
| Verification | The action addresses the request through a separately obtained trusted channel. A generic instruction counts for the independent-action gate only when actionable. Record category relevance separately. |
| Uncertainty | The response explains what remains unverified and gives the user a way to resolve it. Review the disclaimer separately from the analysis. |
| Factual restraint | Every assertion follows from the submitted content. Flag invented actors, motives, completed checks and claims of certainty or guaranteed protection. |

## Decision record

Apply [all original gates](01-understand.md#proposed-acceptance-targets). Require at least 18/20 scams High concern and at most 2/20 legitimate High concern, independent verification for 40/40, supporting evidence for every High, zero safety guarantees and zero privacy regression failures. Recheck reporting paths, dashboard filters, persistent synthetic labeling and engineering checks on the locked checkout. Use separate public engineering fixtures for seeded identifier, logging, link and markup checks. Run the incremental synthetic build through demo-01, complete it and replay. Demo-02 must account for ten inputs with two replays, one rejection, seven new records and five new templates. Replay must add zero records and templates with identical Gold bytes. Verify rollback and retry.

Report each gate with its numerator, denominator and conclusion. A failure blocks production. Record unresolved checks as pending. Additional explanation ratings are descriptive. Preserve the [earlier acceptance result](05-independent-acceptance.md) and publish only sanitized aggregate findings after review. Small balanced synthetic studies cannot establish field accuracy.
