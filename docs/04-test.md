# INT-013 testing and evaluation

**Release blocked.** The locked candidate raised High concern for 4 of 20 scams on the predefined primary sample. The [acceptance target](01-understand.md#proposed-acceptance-targets) is at least 18. Two new masking assertions also failed. No production code, rules, fixtures or thresholds changed.

**Synthetic evaluation only.** The measured rates describe these authored examples. They cannot establish real-world accuracy, fraud prevalence, sender identity or the safety of a message.

## Candidate and freeze

- The clean INT-012 checkout was `96433bbfd074862f3bf03401c33e7f6aac0b745e`, with `rules-v1` and `mask-v1`. The [study runner](../evaluation/study.py) checks the production diff against this revision and both file hashes before scoring. The [original runner](../evaluation/runner.py) remains unchanged.
- The read-only `int013-v1` bundle was frozen on 2026-12-27 at 07:56:13 UTC outside the checkout. The private directory contains `study.json`, `primary.json` and `FREEZE.txt`. Preserve these files together. The [machine-readable results](04-test-results.json) contain aggregate results and SHA-256 values only, with no messages or case IDs.
- Each of six scenarios has seven scams, seven legitimate messages and four ambiguous cases. Fraudulent intent was authored into a request for an unsafe disclosure, transaction or other deceptive action. Legitimate scenarios include routine notices, educational content and urgent reminders. Ambiguous messages lack enough context to establish intent. All details are fictional and links use reserved `.invalid` hosts.
- Labels, expected cue phrases for scams, independent verification routes, IDs and primary membership were fixed before any predictions on this set. The primary subset takes the first four scams and four legitimate examples each from banking and jobs, then three per class from each other category in authoring order, before shuffling. It overlaps the full sample. Do not add the two counts.
- The 108 distinct situations received separate family IDs. Masking, case folding and whitespace normalization yielded 108 unique texts with no exact match among 570 distinct strings extracted from synthetic fixtures, Python tests, web source and browser tests. The maximum word-trigram Jaccard similarity to that comparison set was 0.20. Public examples were reviewed for repeated situations. Shared tactics and semantic overlap remain possible.
- This was a solo diagnostic study. The author had access to the repository and public tests. Labels were independent of the predictions, with no blind second reviewer. No earlier private set was consulted. These results cannot certify a pre-development freeze or independent human acceptance. Keep this set away from tuning, training, CI, analytics and builds. Follow the [review protocol](../evaluation/README.md) with fresh unseen families for a future release decision.

## Detection results

Only message text entered the production analyzer. Predictions were joined to labels by opaque ID. All 108 returned a result. The positive decision is **High concern**. For a scam, both other bands are misses. A non-High response on a legitimate case counts as a true negative for this threshold. Ambiguous cases appear in the band counts and are excluded from every binary denominator.

| Authored class | High concern | Verify first | Insufficient context | Total |
| --- | ---: | ---: | ---: | ---: |
| Scam | 7 | 7 | 28 | 42 |
| Legitimate | 1 | 11 | 30 | 42 |
| Ambiguous | 0 | 4 | 20 | 24 |
| Total | 8 | 22 | 78 | 108 |

| Binary confusion matrix | High concern | Other bands |
| --- | ---: | ---: |
| Scam | 7 TP | 35 FN |
| Legitimate | 1 FP | 41 TN |

| Measure | Calculation | Result |
| --- | --- | ---: |
| Precision | TP / (TP + FP) = 7 / 8 | 87.50% |
| Recall | TP / (TP + FN) = 7 / 42 | 16.67% |
| F1 | 2TP / (2TP + FP + FN) = 14 / 50 | 28.00% |
| Accuracy | (TP + TN) / scored = 48 / 84 | 57.14% |

Only eight cases received High concern, so the precision estimate is sensitive to individual examples. Each row below contains 18 cases for the three band columns and 14 for binary scoring. The JSON includes per-category matrices and all four metrics. An undefined ratio is `null`, including precision for impersonation where there were no positive predictions.

| Scenario | High concern | Verify first | Insufficient context | TP | FP | FN | Recall |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Banking | 2 | 2 | 14 | 2 | 0 | 5 | 28.6% |
| Credentials | 2 | 3 | 13 | 1 | 1 | 6 | 14.3% |
| Delivery | 1 | 4 | 13 | 1 | 0 | 6 | 14.3% |
| Impersonation | 0 | 5 | 13 | 0 | 0 | 7 | 0.0% |
| Job | 2 | 2 | 14 | 2 | 0 | 5 | 28.6% |
| Payment | 1 | 6 | 11 | 1 | 0 | 6 | 14.3% |

### Preselected 40-case check

| Class | High concern | Verify first | Insufficient context | High concern target | Result |
| --- | ---: | ---: | ---: | --- | --- |
| Scam | 4 | 3 | 13 | At least 18/20 | Fail |
| Legitimate | 0 | 8 | 12 | At most 2/20 | Pass |

All 40 primary results and all 108 overall had an approved independent action and explicit uncertainty. Reviewing the fixed action, reason and uncertainty vocabulary found zero safety guarantees. All eight High concern results had in-text evidence, including all four primary positives. Evidence presence does not prove contextual correctness. A separate comparison found literal cue overlap for five of seven true positives, including three of four primary true positives, counting either phrase contained in the other after case folding. This is a diagnostic of wording only. A generic trusted-number check appeared 35/40 and 97/108 times. The review checked action types by scenario, without independent human grading of each recommendation.

## Engineering verification

| Suite | Baseline passed / failed | Final passed / failed | Final runner time |
| --- | ---: | ---: | ---: |
| pytest | 164 / 0 | 172 / 2 | 7.51 s |
| Vitest | 48 / 0 | 48 / 0 | 4.39 s |
| Chromium Playwright | 16 / 0 | 18 / 0 | 14.3 s |
| Total | 228 / 0 | 238 / 2 | |

All baseline tests still passed. Both failures are new cases of `test_grouped_otp_has_no_residual_digits` in [test_masking.py](../tests/test_masking.py), with IDs `zwsp` and `dash`. No skips or expected-failure marks were used. Ruff checks and formatting, TypeScript type checking and the Vite production build passed.

**API and privacy.** Empty or malformed JSON, invalid UTF-8 and an unpaired surrogate returned 400. Blank text and 2,001 characters returned 422. Exactly 2,000 emoji were accepted. Oversized bodies, incorrect media types, throttling and injected exceptions exercised 413, 415, 429 and sanitized 500 responses. Checks covered no-store, synthetic email, phone, account and code formats, URL parameters, Hindi and English text and an emoji split across body chunks. A DNS and socket guard recorded no outbound attempt during the mixed-language request. Browser checks observed only the analysis POST during the markup test, no executed markup and no submitted-link fetch. No seeded value was found in the checked outputs or logs. No live submission was observed in browser storage, cookies, disk snapshots or analytics. These are bounded local checks.

**Pipeline.** A fresh production-mode incremental run in a temporary directory matched the local Gold file byte for byte. The table counts each original batch once, excluding extra passes over already committed history.

| Bronze scope | Read | Rejected | Replayed | Silver accepted | New templates | Repeats |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| demo-01 | 8 | 0 | 0 | 8 | 8 | 0 |
| demo-02 | 10 | 1 | 2 | 7 | 5 | 2 |
| Combined | 18 | 1 | 2 | 15 | 13 | 2 |
| Full replay, changes only | 18 | 1 | 17 | 0 | 0 | 0 |

Gold had 8 High concern, 4 Verify first and 3 Insufficient context records. Both chart totals reconciled to 15. Replay preserved Silver state and Gold bytes. Existing tests exercised source conflicts, invalid records, first occurrence, injected classification interruption, rollback and retry, and a failed atomic replacement with recovery. Failure injection used the fixture classifier. Production mode was checked for incremental processing, replay and agreement with live decisions. See [the storage decision](adr/001-fingerprint-only-silver.md).

**Browser.** Chromium ran at 1366 × 900 and emulated 360 × 800. Checks covered the checker, 1930 before entry, India reporting links, stale response handling, clear, all 12 dashboard selections, both tables, reset, empty state, loading, invalid data, failure and retry. The synthetic label persisted. Keyboard checks included focus order, result focus, filter changes, reset, sort activation and accessible status and sort attributes. Live submission left the snapshot unchanged. Screen reader speech, contrast auditing, physical devices, other browser engines, real reporting transactions and hosted infrastructure were outside this run.

## Findings for review

1. **Critical · Detection gate failed.** The primary sample missed 16/20 scams. Across the larger set, 28 scams received Insufficient context and seven received Verify first. All seven impersonation scams missed High concern. Review coverage of indirect requests, authority claims and multi-clause instructions on separate development examples. Keep evidence and false-alarm requirements intact. Lock a new candidate before a fresh evaluation.
2. **High · Incomplete masking affects deduplication.** Two-digit OTP groups separated by U+200B or U+2013 retained all six digits in memory. A zero-width-separated synthetic phone also retained six digits. The offline validator accepted these formats. Changing just the OTP yielded two templates for either unusual separator versus one template and one repeat for spaces. Exact seeds were absent from checked responses, logs, SQLite and Gold. Normalize separators in identifier contexts, reject unresolved grouped digits, version masking changes and retest first occurrence and replay before rebuilding.
3. **Medium · Context and guidance.** One legitimate educational credential message was escalated. Two credentials cases received bank-card guidance despite the scenario-specific service verification route. Review educational questions, negation scope and the fit of recommended verification channels using new development material.
4. **Low · Input ambiguity.** A duplicate JSON text key and a zero-width-only string each returned 200 in direct ASGI probes. Specify a duplicate-key and invisible-only input policy and add tests once agreed. No disclosure was observed.

## Reproduction

Run from the project root with the existing Python environment and installed web dependencies. Keep the two original JSON files in the same private directory outside the repository. Set `$bundle` to that directory. Verify the hashes against the read-only freeze note and the aggregate file. The study command prints only aggregates and stops on a changed checksum or tracked production diff.

```powershell
$bundle = '..\ScamShield-INT013-96433bb'
Get-FileHash "$bundle\*.json"
.\.venv\Scripts\python.exe -m evaluation.runner "$bundle\primary.json"
.\.venv\Scripts\python.exe -m evaluation.study "$bundle\study.json" --sha256 385922137463a004de3126ed4388a64f53bf290d3da436d03b7690648cf47643
```

The existing local Gold snapshot was verified against a fresh build. If missing, generate it with `python -m scamshield.pipeline.build` in the project environment before browser tests. The following suite commands were run. Playwright starts a temporary loopback server with browser recording disabled.

```powershell
.\.venv\Scripts\python.exe -m pytest tests -q --tb=short
.\.venv\Scripts\python.exe -m ruff check scamshield tests evaluation
.\.venv\Scripts\python.exe -m ruff format --check scamshield tests evaluation
npm.cmd --prefix web run test -- --reporter=dot
npm.cmd --prefix web run build
npm.cmd --prefix web run e2e
```
