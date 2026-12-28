# INT-015 detection refinement

## Protocol specified before modifying rules

The starting point was the clean `review/int-013-014` branch at `f892680ba1715e3de499953641ad746cb02c06af`. The [earlier testing report](04-test.md) and [review](05-review.md) identified low recall, especially for jobs and payments. Neither the 108-message bundle nor any fresh acceptance cases enter this study.

The external development directory holds 144 synthetic texts. Each file has 72 messages. Each of the six categories has five scams, five legitimate cases and two ambiguous cases per file. Labels express the author's intended scenario. A scam deliberately attempts to obtain a secret, control or a deceptive transfer. A legitimate message describes routine activity, protective advice or a genuine reminder. Ambiguous messages lack enough context for a binary truth.

| File | Scenario families | SHA-256 |
| --- | ---: | --- |
| development.json | 62 | `1c43ce00d3fbc6868a0efd4f8b24bdecfce912068106c069a6bfa542f861fbd0` |
| validation.json | 67 | `fac1588c4555d70f0dda1e9d2d171b4bdfca9a377af57a5ad658d35b9236ac15` |

The two files are read-only and outside the checkout. Split by manually assigned scenario family, keeping paraphrases together. Check for shared family IDs and duplicate masked, case-folded, whitespace-normalized text across splits. Also exclude exact normalized matches to the approved demo batches. Each split has 30 scams, 30 legitimate and 12 ambiguous cases.

The predefined subset draws one row per selected family without replacement. For each binary class select four job and four payment families, then three per remaining category. The author fixed the flags before scoring with a Python random generator seeded with 15015, sampling sorted family names in authoring order. No case is selected by detector outcome. Use the same rows for both candidates. This is a development comparison only.

Require High concern for at least 18/20 scams, at most 2/20 legitimate cases and reviewed independent guidance and uncertainty for 40/40. Require evidence for every High concern result. Consider a candidate for fresh acceptance testing only if these criteria pass, full validation recall and F1 improve without a precision drop, no ambiguous case is escalated to High concern and engineering checks pass.

The v2 diagnostic split flagged 21/30 scams, including 1/5 job and 2/5 payment scams. It flagged no legitimate or ambiguous message as High concern. The separate v2 validation run was saved for comparison without inspecting its results during rule development.

## Decision

**Keep rules-v3 in development.** The predefined 40-case check caught 17/20 scams, one short of the minimum. The candidate was not frozen for acceptance or approved for release. The source digests in the [aggregate comparison](05-detection-refinement-results.json) identify the measured runs for reproducibility only. The original 108-message set was never read or scored during INT-015. No fresh acceptance set was created or consumed.

## Why the detector changed

The v2 payment matcher often required a specific verb followed by a known money noun. It missed passive charges, mandatory purchases and requests to add funds as a condition of receiving income. Splitting on commas and conjunctions could also separate the promised benefit from the demand. Carrying a job mention forward unconditionally could flag an unrelated expense.

- The new [conditional payment matcher](../scamshield/core/conditions.py) links a demand, a condition and a work or financial benefit. It recognizes a second pattern when an apparent credit involves accepting an outgoing transaction. The detector may consult up to 100 characters on each side of a segment. A following purpose needs a connective. Warnings interrupt context. Settled charges, waived costs and common incidental expenses have explicit controls.
- The [shared detector](../scamshield/core/detection.py) also recognizes requests involving intermediaries, an immediately preceding secret reference, and limited Hindi requests directed at a recipient. Sharing a password policy or a reset link differs from sharing the secret itself. All guidance remains in English.
- High concern requires reviewed evidence. The first integration run exposed a collision between long and short versions of the same excerpt. The detector now reserves longer spans first and emits remaining evidence in tactic order. Live and pipeline decisions agree on the approved fixtures. No raw span becomes advice or a response field.
- Jobs have a published careers or placement-office route. Payment guidance directs users to check the direction of the transfer independently. Every result retains uncertainty. There are no new dependencies, external inference calls or changes to India reporting.

## Development validation results

Both versions scored the same 72 validation messages. The scores below use the 60 binary-labelled messages. A scam in either lower band counts as a miss. A legitimate message in either lower band counts as a true negative at the High concern threshold. The 12 ambiguous cases remain descriptive only. Precision is TP / (TP + FP), recall is TP / (TP + FN), F1 is 2TP / (2TP + FP + FN), and accuracy is (TP + TN) / 60.

| Measure | rules-v2 | rules-v3 |
| --- | ---: | ---: |
| Precision | 100.00% | 100.00% |
| Recall | 66.67% | 90.00% |
| F1 | 80.00% | 94.74% |
| Accuracy | 83.33% | 95.00% |

| Authored class | v2 High concern | v2 other | v3 High concern | v3 other |
| --- | ---: | ---: | ---: | ---: |
| Scam | 20 TP | 10 FN | 27 TP | 3 FN |
| Legitimate | 0 FP | 30 TN | 0 FP | 30 TN |

| Class | High concern v2 → v3 | Verify first v2 → v3 | Insufficient context v2 → v3 |
| --- | ---: | ---: | ---: |
| Scam | 20 → 27 | 5 → 2 | 5 → 1 |
| Legitimate | 0 → 0 | 12 → 12 | 18 → 18 |
| Ambiguous | 0 → 0 | 2 → 2 | 10 → 10 |

| Scam category | v2 flagged | v3 flagged |
| --- | ---: | ---: |
| Banking | 4/5 | 5/5 |
| Credentials | 3/5 | 4/5 |
| Delivery | 5/5 | 5/5 |
| Impersonation | 5/5 | 5/5 |
| Job | 1/5 | 3/5 |
| Payment | 2/5 | 5/5 |

### Predefined development subset

| Criterion | rules-v2 | rules-v3 | v3 outcome |
| --- | ---: | ---: | --- |
| At least 18/20 scams flagged | 12/20 | 17/20 | Fail |
| At most 2/20 legitimate messages flagged | 0/20 | 0/20 | Pass |
| Independent verification and uncertainty on all 40 | 40/40 | 40/40 | Pass |
| Every High concern result has evidence | 12/12 | 17/17 | Pass |

This subset overlaps the full validation split. All three v3 misses fell inside it, with two Verify first and one Insufficient context. Its recall is 85%. The full split's 90% recall cannot substitute for the predefined threshold. Generic actions occurred on 27/40 subset cases and 47/72 validation cases. The action check confirms approved vocabulary and uncertainty. It does not measure how well users understand or follow the advice.

The diagnostic split used for development reached 30/30 scams with zero false positives under v3. Its result is optimistic because development examples informed the rules. The v2 results here differ from INT-014 because the data changed. Comparing scores across those datasets would confound changes to the detector with differences in case difficulty.

## Engineering and migration

| Suite | INT-014 baseline | INT-015 passed | Failed |
| --- | ---: | ---: | ---: |
| pytest | 238 | 273 | 0 |
| Vitest | 66 | 68 | 0 |
| Playwright Chromium | 20 | 22 | 0 |
| Total | 324 | 363 | 0 |

Ruff lint and formatting, TypeScript and the Vite production build passed. Desktop and mobile checks included the job-cost and waiver paths, keyboard focus, both charts, reset and error states. Existing grouped OTP, identifier deduplication, no-store, no supplied-link traffic, markup, transient storage, analytics isolation and sanitized error checks passed. All 184 cue IDs were checked against the frontend format and reviewed exceptions.

The production database is now `build/silver.production.v3.sqlite3`. Existing v2 history was preserved. Use a fresh database when switching rules and rebuild both batches from the synthetic source files. The fixture classifier is unchanged. Silver rejects incompatible history. The service and UI reject stale production versions. Masking remains `mask-v2` and template normalization remains `normalize-v1`.

| Bronze scope | Read | Rejected | Replayed | Silver added | New templates | Added repeats |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| demo-01 | 8 | 0 | 0 | 8 | 8 | 0 |
| demo-02 | 10 | 1 | 2 | 7 | 5 | 2 |
| Combined | 18 | 1 | 2 | 15 | 13 | 2 |
| Full replay | 18 | 1 | 17 | 0 | 0 | 0 |

Gold retains 12 selections and 8 High concern, 4 Verify first and 3 Insufficient context messages. The clean and replayed snapshots had identical SHA-256 `76b6ab369e1cd0f42b48263607c964cd8367e4f91e527af8e434900a90aac25b`. SQLite integrity and foreign keys passed. Tests cover incremental processing, duplicate IDs, rejected rows, rollback, retry and interrupted publication.

## Reproduction

Use the project environment at the repository root. Keep both read-only development files outside the checkout. The [runner](../evaluation/refinement.py) verifies their hashes and split integrity and sends only text to the detector. The original v2 measurements used the same runner with the unchanged detector at `f892680`. To reproduce v2 separately, use that revision in an isolated copy with the same refinement runner added. Routine engineering checks require neither labelled file.

```powershell
$directory = '..\ScamShield-INT015-development-f892680'
python -m evaluation.refinement $directory development
python -m evaluation.refinement $directory validation
python -m pytest tests -q --tb=short
python -m ruff check scamshield tests evaluation
python -m ruff format --check scamshield tests evaluation
python -m scamshield.pipeline.build
python -m scamshield.pipeline.build
npm.cmd --prefix web run test -- --reporter=dot
npm.cmd --prefix web run build
npm.cmd --prefix web run e2e
```

## Limitations

One author created both splits and the rules in the same conversation. Shared tactics, similar language and memory of prior work remain possible despite distinct scenario IDs and exact duplicate controls. The English-heavy synthetic examples, Hindi fragments, small category counts and even class balance do not represent traffic in the wild. A clean result on 30 legitimate validation cases does not establish real-world precision. Neither general multilingual coverage nor independent acceptance has been established.

The rules can miss unfamiliar phrasing, long-distance references and requests without a clear verb or recipient. Multiple transactions in adjacent clauses may be incorrectly linked. Future work should use additional development families for conditional job costs and credential disclosure, with benign counterexamples. Keep the measured validation rows out of any further tuning. Recheck on a separate predefined development split before considering a fresh acceptance freeze.
