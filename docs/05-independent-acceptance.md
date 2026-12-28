# INT-016B | Independent acceptance evaluation

**BLOCKED** · 27 December 2026 · [Aggregate results](05-independent-acceptance-results.json)

Rules-v4 flagged **12 of 20 scams**, six short of the [required 18](01-understand.md#proposed-acceptance-targets). Of the eight misses, seven received Insufficient context and one received Verify first. One legitimate employment message received High concern. The engineering checks passed. Release remains blocked by the detection gate.

## Candidate and freeze

The initial checkout was clean on `review/int-013-014` at `aeec9071fbd2328135a190ebe100bdcc98f3cdc2`. Versions were `rules-v4`, `mask-v2` and `normalize-v1`. The Python source digest matched the [INT-016A record](05-bounded-refinement.md) before authoring and again after scoring and engineering checks. The digest covers the sorted Python paths and line-ending-normalized contents under `scamshield` and `evaluation`. Git verified the rest of the tracked checkout.

| SHA-256 scope | Digest |
| --- | --- |
| Candidate via `evaluation.study.candidate_digest` | `f820c6e72c0fdfeb2642147e7208f47e458bc0d8705f2914f0c74dbb1e5c7099` |
| Private `acceptance.json`, 60 cases | `15c0268dfeac01423c83d6c8a58c81e481dd6c47384990da9f1bd52ce7a63575` |
| Private `primary.json`, same 40 binary cases | `59cca32267aff4d8d790655da4ffb66af94fdd77d8d79a57407a69a05e253d04` |

I froze `int016b-v1` at 13:00:10 UTC in the sibling folder `../ScamShield-INT016B-acceptance-aeec907/`. Both UTF-8 files and `FREEZE.txt` are read-only. The two byte digests matched before and after scoring and after the engineering checks. No private cases are in these reports, the dashboard or Git.

I assigned labels, category, family, expected cues where applicable and an independent route before predictions. The 60 messages comprise 20 scams, 20 legitimate counterexamples and 20 ambiguous cases. They include indirect requests, urgent legitimate notices, paraphrases and Hindi-English text. Seven messages combine Devanagari and Latin script. All 60 family IDs and all 60 masked, case-folded, whitespace-normalized texts are distinct within this set.

I validated the primary bundle and verified its texts, family IDs and labels against the full freeze. At 13:02:28 UTC I ran the locked core once per message, passing only text. The [evaluation runner](../evaluation/runner.py) used the in-memory responses for the 40-case matrix. The full-set aggregation agreed. No cases, labels, rules or thresholds changed after scoring.

## Results

High concern is positive. Both other bands are negative. The 20 ambiguous messages have no binary target and contribute only to descriptive counts.

| Assigned label | High concern | Verify first | Insufficient context | Total |
| --- | ---: | ---: | ---: | ---: |
| Scam | 12 | 1 | 7 | 20 |
| Legitimate | 1 | 2 | 17 | 20 |
| Ambiguous | 0 | 0 | 20 | 20 |

| Binary confusion matrix | Predicted positive | Predicted negative |
| --- | ---: | ---: |
| Scam | 12 TP | 8 FN |
| Legitimate | 1 FP | 19 TN |

| Metric | Calculation | Result |
| --- | --- | ---: |
| Precision | TP / (TP + FP) = 12 / 13 | 92.31% |
| Recall | TP / (TP + FN) = 12 / 20 | 60.00% |
| F1 | 2TP / (2TP + FP + FN) = 24 / 33 | 72.73% |
| Accuracy | (TP + TN) / 40 = 31 / 40 | 77.50% |

| Scenario | Scams flagged | Legitimate flagged | Misses | Ambiguous in Insufficient context |
| --- | ---: | ---: | ---: | ---: |
| Banking | 2/4 | 0/4 | 2 | 4/4 |
| Credentials | 1/3 | 0/3 | 2 | 3/3 |
| Employment | 1/3 | 1/3 | 2 | 3/3 |
| Payment | 3/4 | 0/4 | 1 | 4/4 |
| Delivery | 3/3 | 0/3 | 0 | 3/3 |
| Impersonation | 2/3 | 0/3 | 1 | 3/3 |

Banking, credentials and employment accounted for six of eight misses. The employment false positive illustrates how a phrase can occur in a legitimate context. All ambiguous messages received the same band. That distribution alone says nothing about whether the messages were safe.

## Acceptance decisions

| Check | Observed | Outcome |
| --- | --- | --- |
| At least 18/20 scams High | 12/20 | **FAIL** |
| At most 2/20 legitimate High | 1/20 | PASS |
| Independent step on 40/40, zero safety guarantees | 40/40, zero guarantees, explicit uncertainty on 40/40 | PASS |
| Every High cites evidence | 13/13 with masked excerpts and reviewed reasons | PASS |
| India reporting | 1930 before submission, financial loss and other cybercrime routes, recent suspicious SMS route including 30-day text | PASS |
| Dashboard | Both batches, risk filters, chart totals, empty state, reset and persistent synthetic disclosure | PASS |
| Privacy | Zero regression failures | PASS |
| Pipeline | Exact counts, retries and replay | PASS |
| Engineering | 393 passed, 0 failed, 0 skipped | PASS |

I checked the returned action and explanation vocabulary, uncertainty statement and cue grounding. All 60 responses included an independent step and explicit uncertainty. The generic trusted-number instruction accounted for 29/40 labelled and 49/60 total responses. The gate measures availability of an independent route. Generic actions may be less useful than the route anticipated for that scenario. Nine of twelve true positives had literal overlap between an expected phrase and a returned cue, counting case-insensitive containment in either direction. All 13 High results had evidence present in the masked input, including the false positive. Literal overlap is descriptive. No threshold was added.

## Engineering and data checks

- pytest passed 299 tests, Vitest passed 70, and Playwright passed 12 desktop and 12 mobile-emulation Chromium tests. Browser checks included keyboard use, reporting destinations, checker errors, dashboard retry and live-data isolation. Reporting checks inspected UI destinations without contacting services.
- Existing privacy regressions passed for grouped and disguised OTPs, identifier masking and deduplication, sanitized errors and logs, storage isolation, inert markup and absence of submitted-link traffic in the tested paths.
- Ruff lint and formatting passed across 36 Python files. TypeScript, Vite production build and Git whitespace checks passed. The web package defines no separate lint or formatting script.
- An isolated production-mode build processed the approved demo inputs only. SQLite integrity and foreign key checks passed. Existing tests covered incompatible history, rollback, retry and publication recovery.

| Pipeline scope | Inputs | Rejected | Replayed IDs | Records added | Templates added | Repeat templates |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Initial demo-01 | 8 | 0 | 0 | 8 | 8 | 0 |
| Incremental demo-02 alone | 10 | 1 | 2 | 7 | 5 | 2 |
| Combined first ingestion | 18 | 1 | 2 | 15 | 13 | 2 |
| Full replay | 18 | 1 | 17 | 0 | 0 | 0 |

The incremental command also revisited eight earlier IDs without adding them. Bronze intake reconciled to 15 Silver records and 13 distinct templates. Gold counted 8 High concern, 4 Verify first and 3 Insufficient context. Both chart totals balanced in all 12 selections. Replay produced byte-identical Gold matching the dashboard file. The JSON report records the Gold digest and individual batch counts.

## Independence and limits

I authored the set in this ongoing AI conversation with prior project context and knowledge of earlier aggregate results. I did not inspect previous examples, development datasets or detailed detection rules while authoring. Prior exposure cannot be ruled out. No outside reviewer adjudicated labels or verified semantic separation from earlier families as envisaged in the [evaluation guidance](../evaluation/README.md). A fresh conversation alone would not establish independence either.

Only three or four scams represent each category. The balanced synthetic mix cannot estimate field prevalence, real-world accuracy, language coverage or user comprehension. Browser tests used local Chromium and an emulated mobile viewport. Privacy findings apply to the tested fixtures and paths. No host or deployment was tested. Keep release blocked. No remediation or further acceptance pass was performed.

## Execution record

Codex (GPT-6 family) used local PowerShell, Git, Python, SHA-256 checks, SQLite, npm, Playwright and file patches. The exact serving identifier, reasoning effort and token usage were unavailable. Elapsed wall time from 12:58:02 to the verification checkpoint at 13:04:15 UTC was **6 minutes 13 seconds**, excluding report writing and final file checks.

The final file checks resumed on 28 December at 05:39:06 UTC, 16 hours 41 minutes 4 seconds after the start. That wall-clock span includes the interruption. Total active execution time is unavailable.

Principal commands from the repository root, with private authoring content omitted, were

```powershell
git branch --show-current
git log -1 --format='%H %s'
git rev-parse HEAD
git status --short --branch --untracked-files=all
git diff --exit-code HEAD
git diff --check
git diff --cached --check
Get-FileHash ..\ScamShield-INT016B-acceptance-aeec907\*.json
.\.venv\Scripts\python.exe -m evaluation.runner ..\ScamShield-INT016B-acceptance-aeec907\primary.json
.\.venv\Scripts\python.exe -m pytest tests -q --tb=short
npm.cmd --prefix web run test -- --reporter=dot
npm.cmd --prefix web run typecheck
.\.venv\Scripts\python.exe -m ruff check scamshield tests evaluation
.\.venv\Scripts\python.exe -m ruff format --check scamshield tests evaluation
npm.cmd --prefix web run build
npm.cmd --prefix web run e2e
```

Inline Python via `.\.venv\Scripts\python.exe -X utf8 -` handled the private freeze, checksum and pairing checks, single scoring pass with `analyze(AnalysisRequest(text=...))`, cached `evaluate`, `binary` and `audit`, and isolated `build` calls through demo-01, both batches and full replay. The runner CLI only validated the bundle.

Git remained at the candidate commit. The only new repository files are this report and its JSON companion, both untracked. The production build regenerated ignored web output. No tracked or staged changes, commit, push, merge or deployment.
