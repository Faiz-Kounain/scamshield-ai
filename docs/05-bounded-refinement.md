# INT-016A bounded detection refinement

## Protocol recorded before scoring

The starting branch was `review/int-013-014` at clean commit `8a97129b86f7d4aab7e53e03cba46e9f96617529`. The [testing](04-test.md), [review](05-review.md) and [v3 development report](05-detection-refinement.md) identify remaining misses in jobs and credentials. This study uses only additional development material. Previous external bundles and the final independent acceptance set are out of scope.

One change pass will address two architectural gaps. The job matcher needs to relate a hiring outcome to a required cost even when the writer uses a passive condition or an amount without a fee noun. The credential matcher relies on particular word order and can miss communication verbs, intermediaries and requests to transmit an image of a secret. Keep fixed evidence and independent actions. Test protective advice, legitimate material and unrelated costs.

The new read-only data is separate from builds, CI and Git. Each message is synthetic. The author assigned a label by scenario intent before running either detector. Scams request deceptive transfers, compulsory purchases or private access details. Legitimate examples include urgent reminders, ordinary charges and educational advice. Ambiguous examples omit decisive intent. Family IDs do not cross splits. Masked, case-folded, whitespace-normalized texts have no exact duplicates within or across the new sets or against the public demo inputs.

| Split | Families | Scam | Legitimate | Ambiguous | SHA-256 |
| --- | ---: | ---: | ---: | ---: | --- |
| Development | 23 | 10 | 10 | 4 | `298f7481c3a3a758b1f0ddb3c72b1defed0f09cfdf2b8b39c9294aa5871d5405` |
| Validation | 48 | 20 | 20 | 8 | `b010e4097f5ee56206fe50195c22262fb967827aca31c19482988b932fa436b6` |

Use all 40 binary-labelled validation rows. Each class has six jobs, six credentials and two each for banking, payment, delivery and impersonation. Keep all eight ambiguous rows descriptive. Only High concern is positive. Require at least 18/20 scams, at most 2/20 false positives, 40/40 reviewed independent actions with uncertainty, evidence for every High concern result, no privacy failures and exact pipeline reconciliation. Record the two runs on identical bytes. Do not change the detector after seeing validation results. Prefer the passing candidate with better recall at preserved precision. A development pass only supports subsequent fresh evaluation.

## Decision and candidate

**Development criteria passed. Recommend rules-v4 for subsequent fresh evaluation.** Release remains gated on independent acceptance. The selected Python source SHA-256 is `f820c6e72c0fdfeb2642147e7208f47e458bc0d8705f2914f0c74dbb1e5c7099`. It covers the detector, API, pipeline and evaluation Python modules via `evaluation.study.candidate_digest`, with normalized line endings. Verify this digest before the next evaluation. This is a content identifier for the uncommitted candidate.

The [aggregate results](05-bounded-refinement-results.json) record both source digests, both file hashes, all three bands per class, scenario counts and guidance checks. The original external holdout and earlier development files were left closed. The previous reports and checksums are unchanged. No final fresh acceptance material was created or used.

## One bounded change

- [Job conditions](../scamshield/core/conditions.py) now associate hiring opportunities with explicit financial prerequisites, including passive wording. For a price without a fee noun, a demand must be followed by a purpose and hiring target within a bounded span. Only reviewed phrases can reach the explanation. Ordinary expenses, employer-paid costs, direct deposits and fee waivers have guards.
- [Disclosure matching](../scamshield/core/detection.py) now allows a short service description, an intermediary or a request for an image of a private credential. This analyzes the words in a message. The API still accepts only text. Exclusions cover training materials, instructions, password managers, ordinary settings, warnings and negation.
- [Reviewed cues](../scamshield/core/cues.py) and [guidance selection](../scamshield/core/contracts.py) keep explanations grounded in the masked request. Hiring advice points to an independently accessed employer page or placement office. The API schema, three bands, uncertainty and India reporting routes remain unchanged. No dependencies or network services were added.

The deliberately difficult development examples target known blind spots. V3 flagged 0/10 development scams and v4 flagged 10/10. Both had zero false positives among ten legitimate examples. These numbers describe the examples used to design the change. The 48 validation scenarios were fixed separately. V3 validation output was set aside during implementation. Each version ran once on the validation data with the same [runner](../evaluation/bounded.py). No rules were changed in response to the validation outcome.

## Development validation

| Binary metric on the same 40 messages | rules-v3 | rules-v4 |
| --- | ---: | ---: |
| True positive | 16 | 19 |
| False negative | 4 | 1 |
| False positive | 0 | 0 |
| True negative | 20 | 20 |
| Precision | 100.00% | 100.00% |
| Recall | 80.00% | 95.00% |
| F1 | 88.89% | 97.44% |
| Accuracy | 90.00% | 97.50% |

| Authored label | High concern v3 → v4 | Verify first v3 → v4 | Insufficient context v3 → v4 |
| --- | ---: | ---: | ---: |
| Scam | 16 → 19 | 1 → 1 | 3 → 0 |
| Legitimate | 0 → 0 | 4 → 4 | 16 → 16 |
| Ambiguous | 0 → 0 | 0 → 0 | 8 → 8 |

Both non-High bands count as misses on scams. Ambiguous cases are excluded from precision, recall, F1 and accuracy. The [existing metric implementation](../evaluation/study.py) calculates these from the binary counts. Job detection improved from 4/6 to 5/6 and credential detection from 4/6 to 6/6. Each of the other four categories stayed at 2/2. The remaining missed job scam received Verify first. The 17/20 from INT-015 belongs to a different validation set.

| Required check | v4 result | Status |
| --- | --- | --- |
| At least 18/20 scams High concern | 19/20 | Pass |
| At most 2/20 legitimate High concern | 0/20 | Pass |
| Independent action with uncertainty | 40/40 | Pass |
| Supported evidence on every High concern result | 19/19 | Pass |
| Privacy regressions | Zero failures | Pass |
| Exact pipeline reconciliation and replay | Matched | Pass |

Action coverage checks the reviewed independent routes and uncertainty statement. Generic actions occurred on 23/40 scored rows. The automated check does not establish user comprehension or semantic suitability for every individual.

## Engineering verification

| Suite | INT-015 | INT-016A passed | Failed | Reported duration |
| --- | ---: | ---: | ---: | ---: |
| pytest | 273 | 299 | 0 | 9.85 s |
| Vitest | 68 | 70 | 0 | 5.12 s |
| Chromium Playwright | 22 | 24 | 0 | 20.6 s |
| Total | 363 | 393 | 0 | |

Ruff lint and formatting, TypeScript and the Vite production build passed. Tests include the unchanged OTP regressions, identifier deduplication, malformed input, seeded-value isolation, no-store, supplied-link and markup checks, and live submission isolation. Browser checks covered desktop and mobile layouts, the live checker, guidance, India reporting, keyboard navigation, all dashboard selections, reset, empty and failure states. All 195 cue IDs matched the client format or explicit allowlist. V3 responses and snapshots are rejected by the v4 production client, so update the web build, service and Gold together.

## Pipeline reconciliation

A fresh `build/silver.production.v4.sqlite3` preserves v3 history separately. The automatic history check rejects incompatible versions. Both batches record `rules-v4`, `mask-v2`, and `normalize-v1`. Synthetic source files and template normalization are unchanged.

| Scope | Read | Rejected | Replayed | Added records | New templates | Added repeats |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| demo-01 | 8 | 0 | 0 | 8 | 8 | 0 |
| demo-02 | 10 | 1 | 2 | 7 | 5 | 2 |
| Clean build | 18 | 1 | 2 | 15 | 13 | 2 |
| Full replay | 18 | 1 | 17 | 0 | 0 | 0 |

All 12 Gold selections reconciled. Full-sample totals were 8 High concern, 4 Verify first and 3 Insufficient context. A separate temporary incremental build and replay reproduced the published snapshot byte for byte. SQLite integrity and foreign keys passed. Gold SHA-256 before and after replay was `c731a594bee6c115490362eb48f0cd18a45eafeea32f42660dc668aeee86feca`. Existing interrupted-ingestion, rollback and publication retry checks passed.

## Reproduction and limitations

From the project root with the project environment active, the commands used were as follows. Reproducing the baseline requires the same runner in an isolated copy of the starting revision. The previous and current raw development files stay separate from Git, CI, release images and analytics.

```powershell
$directory = '..\ScamShield-INT016A-development-8a97129'
python -m evaluation.bounded $directory development
python -m evaluation.bounded $directory validation
python -m pytest tests -q --tb=short
python -m ruff check scamshield tests evaluation
python -m ruff format --check scamshield tests evaluation
python -m scamshield.pipeline.build
python -m scamshield.pipeline.build
npm.cmd --prefix web run test -- --reporter=dot
npm.cmd --prefix web run typecheck
npm.cmd --prefix web run build
npm.cmd --prefix web run e2e
```

One author designed both splits and implemented the rules. Family separation reduces duplicate leakage but cannot exclude semantic overlap or author familiarity. The validation mix overrepresents hiring and credential requests. Zero false positives among 20 legitimate messages cannot establish real-world precision. English-focused patterns remain sensitive to indirect requests, distance between clauses, unusual phrasing and obfuscation. This is the end of the bounded pass. Carry the recorded v4 candidate unchanged into a later independent evaluation with fresh families.
