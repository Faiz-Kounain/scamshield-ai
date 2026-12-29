# INT-021F | Blind review and offline batch study

**Awaiting human review.** The owner accepted the investment shortfall. Intake closes at 93 records with three investment slots filled and seven unfilled. This supersedes the quota completion and replenishment instructions in the [original collection protocol](09-real-world-evaluation.md). The intake size is a ceiling for this version. After documented exclusions use the actual approved count and record all differences from plan. Every row is still provisional. The real-world data has zero predictions, zero assignments and no frozen acceptance role.

## Review and adjudication

The owner can use the offline instructions supplied beside the review workbook. Open only the seven-column review copy first. Keep original reports, the full master, study metrics, source labels, evidence and campaigns away from the first reviewer. If the owner has seen the labels, use another unexposed independent reviewer. Competence in both Hindi and English matters for mixed scripts. Work offline, suppress link previews and use only sanitized text. Never open supplied links, query external services or paste private records into the application. Record an opaque decision, category, confidence and a short plain-text justification for every row. Use Ambiguous when intent depends on missing context.

After receiving the completed, hashed first pass, the custodian matches by ID and verifies every text and language. Record raw agreement, the four-way confusion table between reviewers, disagreement reasons, individual categories, confidence and final decisions privately. A third person resolves disputed cases from context and source evidence before looking at detector results. Preserve disagreements. Defer claims of independence if the same person conducted both passes.

Recheck incomplete investment pitches, speculative returns, marketing versus deception, ambiguous cases, mixed-language readings and related campaigns. Establish source provenance, reuse terms, notice obligations and residual privacy risk. A corpus campaign tag is insufficient proof of intent. Exclude unverified, exposed or badly redacted material. Review historical overlaps with a custodian who has permission to compare earlier private datasets offline. Do not reveal the final subset to developers. Record the union of linked campaign variants as one opaque family across channels, translations and labels.

## Private approval boundary

The [utility](../batch_review.py) runs offline from the evaluation checkout with the project’s existing Python 3.12 environment. All file arguments must be absolute local paths outside Git. Use a fresh, encrypted, access-restricted directory owned by an independent custodian on a device or account inaccessible to developers. Restrict temporary files, output and backups under the same policy. The intake workbook and its provenance, the signed judgments and the adjudication log stay private. Avoid using publicly hosted runners, shares, synchronized folders, terminals with transcription, or publication trees.

**Do not run prepare now.** It creates the split. It requires both an approved export and a separate custodian sign-off. The code does not inspect the review sheet for decisions. Human witnesses and an offline approval log establish authority. A digest protects integrity only if obtained separately from a trusted custodian. A locally editable attestation cannot certify independent judgment.

Use one values-only Excel sheet beginning at A1 in a new XLSX or a strict UTF-8 CSV with optional BOM. Keep the exact eight headers below in order. Use the adjudicated data, excluding ineligible records. A one-sheet workbook with no hyperlinks, macros, external data, formulas, comments or hidden data is required. Excel input supports literal shared or inline string cells in sheet1.xml with contiguous row indices. Prefer a fresh export if the original workbook has additional metadata.

~~~text
message_id,message_text,expected_label,scam_category,language,source_type,scenario_family,labeling_notes
~~~

- Match the approved four labels and six scam categories in the intake guide. Each non-scam category must equal its label. Use English, Hindi, Hinglish, Hindi / English or Other as language buckets. Document more granular differences in the private log. For this study the source is SMS.
- Use two ASCII letters, a hyphen and three to six digits for case and family codes. Family letters must be uppercase. Never encode a label or source in the code. Use sanitized text without outer spaces, within the application limits. Keep notes within 600 characters. Use only a neutral reason code for approval, leaving personal explanations and identities in the master. The CLI rejects leading spreadsheet operators, contact-like patterns, common destinations, long digit runs, hidden controls, invalid pairings and repeated normalized records. A manual privacy check is still necessary.
- Review short texts, redirects described in prose and multilingual matches privately. Keep all families connected transitively. Cross-family pairs at trigram Jaccard 0.80 or above block preparation. Exact normalized duplicates always fail. Source labels, review notes and campaign codes never go to the detector.
- Keep a separate private receipt in UTF-8 JSON. The following reference deliberately fails until the custodian records each decision. Compute lowercase SHA-256 with Get-FileHash on the exact approved export and on the independently completed and closed review workbook. Set count to the number of eligible rows. Use distinct opaque reviewer and adjudicator codes. Keep a separate signed copy and log the codes, exceptions, source revision, exclusions and dates.

~~~json
{
  "file_sha256": "",
  "review_sha256": "",
  "count": 0,
  "version": "",
  "reviewer": "",
  "adjudicator": "",
  "review_locked": false,
  "adjudicated": false,
  "privacy_checked": false,
  "rights_checked": false,
  "families_checked": false,
  "historical_clearance": false,
  "category_gap_acknowledged": false,
  "retention_checked": false,
  "approved": false
}
~~~

Every check must be true. Historical clearance means the authorized private comparison and all necessary exclusions are complete. A reviewer must sign off on the actual count and independent labels. Retain only the licensed and permitted data, follow the original deletion policy and keep the freeze log private.

## Reproducible plan after sign-off

Use the three stages development, validation and exploratory in that order. For 93 entries the nominal counts are 56, 19 and 18 using largest remainder and the earlier stage for equal fractions. No row is allocated yet. Family sizes and adjudication can change the counts.

- Normalize NFC and LF for serialization. Sort by ID and hash compact sorted-key UTF-8 JSON lines ending in LF. The raw file checksum covers transfer. The canonical digest covers content. The master includes the assignment hash, UTC timestamp, Python and utility identifiers, source and review digests, label counts, missing classes, language, category and family sizes. Do not distribute this manifest.
- Use seed INT-021E-v1. Groups are sorted by decreasing size then SHA-256 of the seed, a pipe and sorted comma-separated IDs. Greedily minimize squared distances to the 60/20/20 proportions for total size and all four labels with category errors weighted by one quarter. Break ties in stage order. Then take the best strictly improving whole-group move or swap until convergence. Keep groups intact. Recheck intersections of IDs and families. Review missing classes, concentrations, category and language skew privately before releasing any subset. Never search for a seed with better results.
- Run preparation once with a new directory. Each subfolder includes approved.csv and lock.json. The master custodian.json is written last. Inspect only a completed freeze. Give developers a separately copied development bundle and its corresponding trusted lock digest. Hold validation and exploratory data under a separate offline user account or unmounted encrypted volume. Never give the master, the split root, full reports, assignment list or keys to anyone tuning rules. A local access marker cannot enforce isolation against an owner with full file access.
- After candidate selection and registration, a custodian evaluates validation once and the exploratory portion once. Record use before sharing aggregate outcomes. Do not delete a marker to retry or recreate a freeze for another look. Copying folders can bypass local markers, so enforce a separate custodian access ledger. A failed opening consumes that view. Retire compromised groups. Validation and exploratory reports stay with the custodian. Suppress identifying cells and differencing risks before sharing aggregates.

### Commands for later use

From the branch root, point the private path variable at a secured external directory. Names are placeholders for an independently approved export and signed receipt. Scoring requires a trusted digest from the matching master entry under splits and the indicated stage. Compare the exact lock digest to the copy held by the custodian. The example shows the ordering for a custodian. Each command is a separate decision.

~~~powershell
$privateRoot = Read-Host "Absolute local custodian folder outside source control"
$python = ".\.venv\Scripts\python.exe"
& $python -B -m batch_review prepare "$privateRoot\approved.xlsx" "$privateRoot\signoff.json" "$privateRoot\freeze"
~~~

For the corresponding stage only, read the lock SHA-256 from the protected record via a trusted channel. Use the exact directory name for each bundle. Keep development outputs away from the other bundles. The third command requires a locked candidate and explicit custodian opening.

~~~powershell
$devKey = Read-Host "Trusted development lock SHA-256"
& $python -B -m batch_review score "$privateRoot\freeze\development" development $devKey "$privateRoot\dev-results"
~~~

~~~powershell
$validationKey = Read-Host "Trusted validation lock SHA-256"
& $python -B -m batch_review score "$privateRoot\freeze\validation" validation $validationKey "$privateRoot\validation-results"
~~~

~~~powershell
$finalKey = Read-Host "Trusted exploratory lock SHA-256"
& $python -B -m batch_review score "$privateRoot\freeze\exploratory" exploratory $finalKey "$privateRoot\private-results" --open-once
~~~

## Reading the private report

The original rules-v4 rehearsal is recorded below. INT-021H added a rules-v5 digest alongside the historical digest. Each lock requires the matching candidate source and rules version with mask-v2 and normalize-v1. Every approval check still applies. This offline utility is for exploratory studies. Use the [formal acceptance protocol](12-acceptance-preparation.md) for independent synthetic testing.

- cases.csv contains opaque ID, prediction, reviewed cue identifiers, fixed evidence excerpts, reasons, independent verification, uncertainty, review flags and rules version. It omits message bodies and private notes. Treat even excerpts and IDs as sensitive.
- bands.csv contains the four truth rows by risk band for the full partition, category and language. Promotional spam and Ambiguous are descriptive only. Inspect how often each reached High. Neither class contributes to binary denominators.
- metrics.csv contains TP, FP, FN, TN, precision, recall, F1, accuracy and denominators by dimension. High concern is positive. Both other bands are negative. Scam is the positive truth and Legitimate the negative truth. Precision is TP/(TP+FP), recall TP/(TP+FN), F1 twice TP divided by twice TP plus FP and FN. NA indicates an undefined ratio. The 95% Wilson limits for precision, recall and false-positive rate assume independence. Grouped variants and small samples limit interpretation.
- recurring.csv flags repeated misses, legitimate false alarms, spam and ambiguity elevations and possible guidance gaps when two or more distinct families show the same flag. Generic guidance and missing cues need qualitative review. A flag alone cannot establish explanation quality. Use audit.json for the guidance audit and complete.json as the final success marker. Keep aborted outputs quarantined.
- This study cannot qualify v1.0.0 for production. Formal acceptance still requires a fresh, independent 40-case study with 20 scams and 20 legitimate messages. At least 18 scams and at most two legitimate messages may receive High concern. All verification, privacy, evidence and engineering gates still apply. See the [formal plan](01-understand.md#proposed-acceptance-targets).

## Product backlog for later review

| Candidate | What a future independent reviewer should check |
| --- | --- |
| Message-specific summary | Explain the requested action using a short masked cue, without reconstructing the body. |
| Urgency, scarcity and pressure | Separate coercion from legitimate deadlines, limited stock and precautionary warnings. |
| Combined warning signs | Explain how a request and supporting cues interact and recognize counterevidence. |
| Category-specific guidance | Offer an independent, trusted action suited to the channel and scenario. |
| Promotional spam versus fraud | Distinguish unwelcome commercial messages from demonstrable deception. |
| Separate explanations and disclaimers | Keep evidence and case-specific reasoning readable alongside the persistent safety disclosure. |

These six items are design proposals. This interaction covers engineering and review preparation only.

## Local verification and handoff

On 29 December 2026 the owner-only intake was copied into a fresh one-tab blind workbook. Excel structure and privacy checks confirmed all 93 ID, text and language tuples matched, their sequence changed, all 372 reviewer cells were blank and all three selection lists were present. No hidden source strings, additional sheets, external links or input formulas surfaced. Human review, adjudication, historical overlap clearance, owner sign-off, real assignment and real predictions are pending.

Only existing public engineering fixtures entered the synthetic smoke run. The 18 demo inputs yielded 13 usable normalized messages and seven synthetic test groups. The smoke exercise produced 8, 3 and 2 rows. Tests supplied invented engineering metadata and existing synthetic texts. Reversing input order preserved assignment and partition content hashes. Engineering counts cannot establish detection quality.

| Check | Local result |
| --- | --- |
| New batch tests | 22 passed covering approval, privacy, CSV and XLSX parity, malformed rows, formula defense, protected files, duplicate rejection, group disjointness, lock integrity, deterministic allocation, export shape, truth exclusions and case metrics |
| Python tests | 321 passed in 6.18 s including those 22 |
| Dependency check, Ruff and formatting | Passed, 38 Python files formatted |
| Vitest | 71 passed in four files |
| TypeScript and production build | Passed |
| Chromium | 32 passed in 29.7 s on desktop and mobile emulation |
| Core | Historical candidate checksum matched before and after. Study inputs and application paths matched v1.0.0. |
| Git | evaluation/real-world-v1 at c4d6be3. No files staged. Local protocol, ignore patterns, utility, tests and this guide only. |

The first engineering rehearsal caught one intentionally blank rejected row in the existing demo fixture. The success-path test now uses eligible synthetic records and negative tests cover invalid input. An XML verification script needed a missing import and passed after correction. All interim builds stayed local. No changes to shipped detection behavior were needed.

### Execution record

Codex model gpt-6.2-sol used its assigned configuration. Reasoning effort and token usage were unavailable. From 05:25:45 through 05:41:59 UTC on 29 December 2026 the elapsed time at the reporting checkpoint was 974 seconds.

PowerShell, Git, Node with the bundled spreadsheet runtime, Python ZIP and XML inspection and Windows file permission checks prepared the private handoff. Python reused the installed virtual environment with the evaluation worktree as the module root. The installed environment was linked temporarily for the loopback browser launcher. The junction was removed after testing. Executed Git status, branch, rev-parse, ls-files, diff --check, check-ignore, Ruff check and format, pip check, pytest, the candidate digest, batch_review --help, pipeline build, npm ci, Vitest, TypeScript and Vite, Playwright installation and browser tests. Scores and reports from the live collection remain prohibited pending owner sign-off. No hosted job or publication was requested.
