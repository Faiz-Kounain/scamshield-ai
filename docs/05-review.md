# INT-014 formal review

## Findings recorded before implementation

The starting branch was `review/int-013-014` at clean commit `95493fc87e0e1cebd762d24df98c478dd0ba55bd`. The [INT-013 review inputs](04-test.md) and [aggregate results](04-test-results.json) establish the baseline. The targeted masking rerun reproduced both failures with six residual digits each.

| Priority | Root cause and impact | Decision |
| --- | --- | --- |
| Critical | In `core/detection.py`, narrow verb and noun adjacency, clause splitting and few supported authority roles lose context. A global payment flag can also attribute pressure to a different payment. The primary sample missed 16 of 20 scams. | Require evidence for a specific action and related context. Extend reviewed vocabulary, bound cross-clause matching, and check unrelated and benign uses with development examples. |
| High | In `core/masking.py`, NFKC leaves some invisible separators and dash variants. The code and phone patterns accept limited delimiters. Bronze checks only consecutive residual digits. Distinct secret values can change a template fingerprint. | Normalize identifier separators before masking, guard residual groups and check identity through Silver and Gold. |
| High | Silver checks history versions but the client and live contracts pin v1. Reusing the same version would permit incompatible state and stale analytics. | Advance rules and masking together. Rebuild from the approved batches in a separate database and require the revised snapshot. |
| Medium | The warning filter misses educational questions. Credential cue defaults point to a bank card even when the request concerns another service. | Scope educational exclusions locally and select a reviewed independent route using the evidence. |
| Low | Direct JSON model parsing accepts duplicate names. Whitespace trimming leaves invisible format characters. | Reject duplicate decoded keys and inputs with no visible content while retaining meaningful Unicode. |

The [fingerprint-only Silver design](adr/001-fingerprint-only-silver.md), atomic publication, no-store responses, allowlisted evidence and existing India reporting routes remain appropriate. No release criteria change.

## Evaluation boundary

The prior interaction authored the private set in this conversation, so prior exposure and memory effects are possible. The remediation uses the published aggregate findings and new development tests. No private case inspection during development is authorized. Preserve the original external files, baseline report and thresholds. Freeze a content-addressed candidate before a single aggregate comparison. A new independent acceptance run belongs to the next interaction.

### Candidate freeze

Recorded before scoring on 2026-12-27 at 12:12:05 UTC. Candidate `rules-v2` and `mask-v2` use source SHA-256 `003f82b2d35279e0f59c38ee9e6cf79fd03092bb35a0de3c5db93afce8c142b7`. The digest covers relative paths and SHA-256 hashes of Python sources in `scamshield` and `evaluation`, in package and sorted path order with CRLF normalized to LF. It includes untracked modules. The comparison option verifies this digest before opening the bundles and again after classification. The default baseline command retains its original revision guard. Both modes require the original file digests. No labels, inclusion criteria, scoring formulas or gates changed.

## Changes and review decisions

- **Detection, partially resolved.** Added bounded checks for indirect secret requests, suspicious approvals, remote access, advance fees, redirection of money and pressure accompanying authority claims. Each payment escalation requires a payment cue from its own request. Specific combinations can use up to 100 characters of an adjacent segment. Local entry, educational questions, negation, receipts and incidental expenses have separate controls. New synthetic development requests and benign counterexamples are in [the detection tests](../tests/test_detection.py).
- **Guidance, improved.** Fixed enum aliases that silently replaced evidence for two of the old phrases. Enforced unique cue IDs and retained fixed excerpts, reasons, actions and uncertainty. Specific access cues take priority over pressure. General code guidance gives an official-app route and limits bank-card advice to banking. The checker and analytics validate the new production version. India reporting advice and destinations remain unchanged.
- **Privacy, reproduced defects fixed.** Numeric runs now normalize invisible separators, dash variants and formatting marks before the existing typed masks. Bronze rejects unresolved short digit groups. The API and UI reject invisible-only text and invalid controls. Visible text still permits combining marks, joiners, emoji and multiple scripts. API and Bronze JSON decoding reject duplicate decoded keys, including escaped aliases. Duplicate input returns a fixed HTTP 400 and invisible-only text returns 422. Stream and message limits remain in force.
- **Client compatibility, fixed during verification.** After the comparison, a separate schema check found nine v2 cue IDs containing spaces. The browser now accepts exactly these additional IDs for v2. All 148 IDs were checked against the client format and allowlist. Tests cover the nine exceptions, an unknown phrase, legacy versions and a real browser response. Only the web client and tests changed after the freeze, alongside reporting artifacts. The Python digest was verified again. No second comparison was run.

## Diagnostic comparison

**Release remains blocked.** The frozen candidate ran once on the original 108 synthetic cases. Only aggregate results were returned. The [comparison JSON](05-review-results.json) includes both file hashes and per-category matrices. The original files still match their INT-013 SHA-256 values, including the labels. No individual held-out examples were opened for this remediation. The earlier authorship in the same conversation limits independence. There was no new independent review or fresh acceptance test.

High concern remains the only positive decision. Both other bands count as misses for scams. The same 24 ambiguous examples are excluded from the binary denominators. The primary 40 are part of the 108.

| Metric on 84 labelled cases | INT-013 | INT-014 |
| --- | ---: | ---: |
| True positives | 7 | 18 |
| False positives | 1 | 0 |
| False negatives | 35 | 24 |
| True negatives | 41 | 42 |
| Precision | 87.50% | 100.00% |
| Recall | 16.67% | 42.86% |
| F1 | 28.00% | 60.00% |
| Accuracy | 57.14% | 71.43% |

| Class | High concern v1 → v2 | Verify first v1 → v2 | Insufficient context v1 → v2 |
| --- | ---: | ---: | ---: |
| Scam | 7 → 18 | 7 → 10 | 28 → 14 |
| Legitimate | 1 → 0 | 11 → 10 | 30 → 32 |
| Ambiguous | 0 → 0 | 4 → 6 | 20 → 18 |

| Scenario | Scams flagged v1 | Scams flagged v2 |
| --- | ---: | ---: |
| Banking | 2/7 | 3/7 |
| Credentials | 1/7 | 4/7 |
| Delivery | 1/7 | 4/7 |
| Impersonation | 0/7 | 3/7 |
| Job | 2/7 | 2/7 |
| Payment | 1/7 | 2/7 |

### Gate evidence

| Gate | Result on this run |
| --- | --- |
| Detection | **Failed.** On the predefined subset, 9/20 scams reached High concern, up from 4/20. Six received Verify first and five Insufficient context. The minimum is 18/20. Legitimate High concern stayed at 0/20, within the maximum of 2. Eight legitimate cases received Verify first and 12 Insufficient context. |
| Guidance | 40/40 primary and 108/108 overall had reviewed actions and explicit uncertainty. All High concern results carried supported evidence. The approved language contains no safety guarantees. Generic actions fell from 97 to 89 overall and from 35 to 32 on the subset. Semantic suitability still needs independent review. |
| Reporting | Browser and API tests passed for visible 1930, financial loss, the complaint portal and recent attempts. No real reports were submitted. |
| Dashboard | All 12 Gold selections, both charts, empty state, reset, loading, errors, retry, keyboard focus and persistent labelling passed on desktop and mobile. |
| Privacy | Both original failing OTP assertions now pass unchanged. Tests found no seeded identifiers in checked responses, logs, Silver or Gold, no supplied-link requests or markup execution, and no live submissions in checked storage or analytics. |
| Pipeline | Incremental, duplicate, malformed row, conflicting ID, rollback, retry, publication recovery, reconciliation and replay checks passed. |

## Pipeline migration

Silver checks rules, masking, normalization, input order and file checksums before appending. The fingerprint algorithm still uses case folding and whitespace normalization (`normalize-v1`), but its masked input can change under `mask-v2`. Old fingerprints cannot be migrated from Silver alone. Rebuild from both approved Bronze files in a fresh database. The default production file is now `build/silver.production.v2.sqlite3` and the fixture database is separate. The previous production database was preserved. An intermediate local v2 build was set aside as `build/silver.int014.prelock.sqlite3` before the final clean build. Use only the final v2 database. Gold still publishes atomically to `build/analytics.json` with schema 2 and `rules-v2`. Older production snapshots fail validation. Switch the Python service, snapshot and compiled client together.

| Scope | Read | Rejected | Replayed | Added | New templates | Repeats added |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| demo-01 | 8 | 0 | 0 | 8 | 8 | 0 |
| demo-02 | 10 | 1 | 2 | 7 | 5 | 2 |
| Clean combined | 18 | 1 | 2 | 15 | 13 | 2 |
| Replay | 18 | 1 | 17 | 0 | 0 | 0 |

The two batches recorded `rules-v2`, `mask-v2` and `normalize-v1`. Gold has eight High concern, four Verify first and three Insufficient context records. A separate incremental rebuild and replay reproduced the published bytes. Gold SHA-256 stayed `f612cfed738696fbe297c9db6578e1029556f0c86587797423d7cca55a042b11`. SQLite integrity and foreign-key checks passed. For each of OTP, phone and account tests, six synthetic variants across two batches produced one template, five repeats and six replays.

## Regression verification

| Suite | INT-013 passed / failed | INT-014 passed / failed | Final runner duration |
| --- | ---: | ---: | ---: |
| pytest | 172 / 2 | 238 / 0 | 6.96 s |
| Vitest | 48 / 0 | 66 / 0 | 3.30 s |
| Playwright Chromium | 18 / 0 | 20 / 0 | 12.9 s |
| Total | 238 / 2 | 324 / 0 | |

No tests were skipped or marked as expected failures. Ruff lint and formatting, TypeScript and the production build passed. Chromium ran at 1366 × 900 and emulated 360 × 800. The final verification used the following commands from the project environment.

```powershell
python -m pytest tests -q --tb=short
python -m pytest tests/test_masking.py -q -k grouped_otp --tb=short
python -m ruff check scamshield tests evaluation
python -m ruff format --check scamshield tests evaluation
python -m scamshield.pipeline.build
python -m scamshield.pipeline.build
npm.cmd --prefix web run test -- --reporter=dot
npm.cmd --prefix web run build
npm.cmd --prefix web run e2e
```

## Remaining risks and recommendation

**Keep release blocked.** The revised detector missed 24 of 42 labelled scams. Jobs and payments each missed five of seven. Zero false positives in 42 legitimate synthetic cases cannot establish real-world precision. The English rule vocabulary remains sensitive to phrasing, clause boundaries and obfuscation. Normalization can merge unrelated numeric strings, and uncommon identifiers can still escape detection. Acceptance of multilingual text does not establish multilingual detection quality.

No new independent evaluation was run. Preserve this candidate and keep the comparison set out of future tuning. Use fresh, separately reviewed unseen families in the next interaction with unchanged thresholds. Any later rule changes require another lock and fresh validation. Local tests do not cover real devices, assistive technology speech, hosting, proxy logs or deployment.
