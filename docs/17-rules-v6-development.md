# INT-021K.3 · Contextual rules-v6 development review

**Decision — keep the candidate under development review.** In one development run, 41 of 48 scams reached High concern. Seven still missed that band. No legitimate item reached High concern. The messages were available during development. This is a descriptive comparison on 60 synthetic families, with no independent accuracy or release claim.

## Baseline investigation

The clean starting branch was `evaluation/real-world-v1` at `18d3c14edda11073845eadd0cd351b01c906e8ba`. It includes the approved UI commit `e873af08feccf504f7a95db965ad3e040e5d71fb`. Its detector and evaluation packages were identical to the frozen `843b0fcc3f1ac200e4e2dd440bdf60316505738a` tree. Implementation occurred on the new local `development/rules-v6` branch from that HEAD. The public branch and historical reports are unchanged.

- Checked the frozen manifest digest, the listed development file hashes, the original runner hash and the saved predictions hash. Matched 120 unique IDs across input, labels, split and predictions, and checked the labeled evidence offsets against the original messages. The authorized development IDs were the only benchmark inputs. The global freeze manifest was used for checksums only.
- Recounted the saved bands by ID and reconstructed all binary metrics separately. The original runner used the checkout's production `analyze(AnalysisRequest(text=...))`, which calls the masked classifier. No fixture lookup, alternate configuration, evaluation labels or expected signals enter the detector. The runner caught exceptions as failures. There were none. An in-memory v5 reproduction matched the saved JSONL bytes exactly. The new harness deliberately omitted the old runner's attempts to open restricted files as an ACL test.
- The masking implementation changed zero of these synthetic inputs. The offline production adapter agreed on all 120 bands. Silver's casefolded whitespace normalization is for template grouping. Live classification uses its own lowercasing, segmentation and opaque destinations. No evidence pointed to a wrong checkout, runner, threshold, fallback or preprocessing error explaining the low recall.
- The labels cover indirect coercion, rights transfers, identity substitution and manipulation of records beyond many v5 patterns. Four medium-confidence scam labels permit either caution band in the qualitative rubric. All four still count as scams with only High concern positive. All four reached High concern in v6. Seven remaining misses have high-confidence author labels. Expected spans can omit alternate warning signs. The original quality script uses fixed reviewer judgments, separate from the binary counts.
- The AI working context included prior rules, the synthetic authoring process and development labels. There was no independent adjudication or bilingual review. Development phrasing influenced the vocabulary and design. Neither the reserved 80 nor the separate private collections of 93 and 40 were accessed or scored in this milestone. No results are inferred for them.

## Architecture and compatibility

1. `signals.py` works on masked text. It isolates URLs, quoted text, markup and address fragments. Sentence and contrast boundaries, including Hindi punctuation, constrain context. Warnings, hypothetical language, negation and completed actions block propagation. A provider's offer can precede a separate request. A simple actor model separates provider, self-service and presumed addressee. These are wording cues, never authenticated identities.
2. The vocabulary in `cues.py` maps finite literal variants to cue IDs, reasons and fixed verification actions. The extractor retains the first hit per type per frame, its spelling and its position in the processed text. Devanagari combining signs participate in word boundaries. Latin, Hindi, Romanised and mixed forms are enumerated. No translation service or general transliterator is involved.
3. `detection.py` runs the established direct rules on the scoped text. Direct High concern findings take priority. `context.py` checks localized combinations, order, proximity and bounded adjacent context. Examples include a private secret paired with a disclosure action, a debit instruction paired with an incoming benefit, third-party control over a device or record, blank documents with signatures, and a financial request with a changed beneficiary or authority pressure. The engine chooses a primary finding, without numerical risk scores.
4. Recruitment checks connect an engagement action to content and pay. A shift to messaging, compressed compensation or reinforcing recruitment language can escalate that combination. A job mention or rate alone is insufficient. A separate check links a hiring condition to spending or required goods. Compensation cues use wording, time and effort, with no amount threshold. Employer-paid expenses, incidental purchases and ordinary hiring controls have explicit tests.
5. Verify first covers weaker combinations. Insufficient context retains a check and uncertainty. Contextual High concern requires at least two surviving reviewed excerpts. The legacy direct path can retain one. The response validator checks literal membership, source presence, duplicate IDs, reason, route, summary and anti-echo rules. New variants retain masked spelling and case with whitespace folding. Older cues retain canonical lowercase rendering. Excerpts are neither arbitrary source windows nor exact raw offsets.
6. The HTTP body, response field names, three bands, five analytics tactics, reporting and uncertainty statement are unchanged. Version-aware clients must accept `rules-v6`, its required summary and new `ctx_` IDs. Analysis still accepts v4/v5 wire shapes. Dashboard metadata requires the matching v6 snapshot. The internal decision now also carries transient excerpts. Silver explicitly consumes band, tactic and IDs only, using its own v6 database. No live submissions enter analytics.
7. The approved UI geometry, branding and assets remain unchanged. Web adjustments cover version disclosures, validators and tests. No dependencies changed. No ML, external model inference, telemetry or message transmission was added. The custodian tool remains unmodified and refuses the unregistered development candidate. Public fixture tests use a test-scoped digest pin and separately assert rejection outside that fixture.

## Comparison

Same 120 inputs, same labels. The binary denominator is 96. Predict positive only for High concern. Both lower bands are negative. The 12 promotional and 12 ambiguous items stay outside binary metrics. No sampling weights or abstention exclusions apply.

| Metric | v5 | v6 |
|---|---:|---:|
| True positives | 4 | 41 |
| False negatives | 44 | 7 |
| False positives | 0 | 0 |
| True negatives | 48 | 48 |
| Precision | 100% (4/4) | 100% (41/41) |
| Recall | 8.33% | 85.42% |
| F1 | 15.38% | 92.13% |
| Accuracy | 54.17% | 92.71% |
| False-positive rate | 0% | 0% |
| False-negative rate | 91.67% | 14.58% |
| Scam caution coverage, High plus Verify | 9/48 (18.75%) | 42/48 (87.50%) |

Confusion matrices use truth rows and prediction columns. Only the first prediction column counts as positive.

| Truth | v5 High | v5 lower | v6 High | v6 lower |
|---|---:|---:|---:|---:|
| Scam | 4 | 44 | 41 | 7 |
| Legitimate | 0 | 48 | 0 | 48 |

| Label | v5 High | v5 Verify | v5 Insufficient | v6 High | v6 Verify | v6 Insufficient |
|---|---:|---:|---:|---:|---:|---:|
| Scam | 4 | 5 | 39 | 41 | 1 | 6 |
| Legitimate | 0 | 5 | 43 | 0 | 5 | 43 |
| Promotional | 0 | 2 | 10 | 0 | 5 | 7 |
| Ambiguous | 0 | 0 | 12 | 0 | 0 | 12 |
| All | 4 | 12 | 104 | 41 | 11 | 68 |

In the tables below each cell reads **High / Verify / Insufficient**, v5 → v6. Zero triples indicate an absent class in that slice. The group is the author's area or language, independent of the detector's tactic. Groups are too small to establish language proficiency or population accuracy.

| Group | Scam | Legitimate | Promotional | Ambiguous |
|---|---|---|---|---|
| Banking and KYC | 0/2/3 → 3/1/1 | 0/2/3 → 0/2/3 | 0/0/1 → 0/1/0 | 0/0/1 → 0/0/1 |
| Credentials and account access | 2/0/2 → 4/0/0 | 0/0/4 → 0/0/4 | 0/0/2 → 0/1/1 | 0/0/2 → 0/0/2 |
| Delivery and commerce | 0/0/5 → 4/0/1 | 0/0/5 → 0/0/5 | 0/0/1 → 0/0/1 | 0/0/1 → 0/0/1 |
| Impersonation and authority | 0/1/5 → 5/0/1 | 0/2/3 → 0/1/4 | 0/0/0 → 0/0/0 | 0/0/1 → 0/0/1 |
| Investing and earnings | 0/0/4 → 4/0/0 | 0/0/6 → 0/0/6 | 0/0/1 → 0/0/1 | 0/0/1 → 0/0/1 |
| Prizes and rewards | 1/1/2 → 3/0/1 | 0/0/6 → 0/0/6 | 0/0/1 → 0/0/1 | 0/0/1 → 0/0/1 |
| Promotions and subscriptions | 0/0/4 → 4/0/0 | 0/1/3 → 0/1/3 | 0/0/2 → 0/1/1 | 0/0/2 → 0/0/2 |
| Recruitment and paid tasks | 0/0/6 → 5/0/1 | 0/0/5 → 0/1/4 | 0/0/0 → 0/0/0 | 0/0/1 → 0/0/1 |
| Social engineering and identity | 0/1/4 → 5/0/0 | 0/0/4 → 0/0/4 | 0/1/1 → 0/1/1 | 0/0/1 → 0/0/1 |
| UPI and financial transfers | 1/0/4 → 4/0/1 | 0/0/4 → 0/0/4 | 0/1/1 → 0/1/1 | 0/0/1 → 0/0/1 |

| Group | Scam | Legitimate | Promotional | Ambiguous |
|---|---|---|---|---|
| English | 3/4/11 → 16/1/1 | 0/4/22 → 0/4/22 | 0/2/8 → 0/4/6 | 0/0/6 → 0/0/6 |
| Hindi | 0/0/13 → 10/0/3 | 0/0/8 → 0/1/7 | 0/0/1 → 0/1/0 | 0/0/2 → 0/0/2 |
| Mixed | 1/0/5 → 5/0/1 | 0/0/5 → 0/0/5 | 0/0/0 → 0/0/0 | 0/0/1 → 0/0/1 |
| Romanised | 0/1/10 → 10/0/1 | 0/1/8 → 0/0/9 | 0/0/1 → 0/0/1 | 0/0/3 → 0/0/3 |

### Errors, calibration and transfer risk

- All four original true positives stayed High. Four Verify and 33 Insufficient scam results moved to High. Of 30 scam/legitimate sibling pairs, 27 now separate at the High threshold, up from three. Three still receive the same band.
- Legitimate cautions stayed at 5/48. Two new cautions replaced two previous ones. The remaining cautions include ordinary deadlines, authority, a commercial reminder and paid research. The engine may mistake ordinary evaluation work for engagement farming. Promotional cautions rose from two to five. All ambiguous items remained Insufficient. Zero observed High false positives on 48 paired controls leaves material real-world uncertainty.
- The seven misses involve incomplete beneficiary resolution, an identity request obscured by unrelated negation, false acknowledgments, indirect invoice redirection across clauses, ownership changes in non-English word order, mixed-language manipulation of records and a self-service cue obscuring a transfer. Requiring a single recognizable verb or defaulting to self-service can hide the operative action. An isolated role or deadline is also too weak to justify escalation.
- Two High results relied in part on a synthetic channel placeholder. The rules can over-associate a generic contact verb with nearby chat wording. Other risks include joining unrelated offers, suppressing entire sentences, first-hit ambiguity, prioritizing a direct finding over another risk, and interpreting a rate as compensation without enough employment context.

## Evidence and verification review

| Check | v5 | v6 |
|---|---:|---:|
| Results with summary, independent next step and uncertainty | 120/120 | 120/120 |
| Results with cues | 16 | 52 |
| Excerpts present in normalized masked text | 19/19 | 165/165 |
| High results with at least one grounded excerpt | 4/4 | 41/41 |
| High results with multiple excerpts | 1/4 | 38/41 |
| High results with an excerpt inside an author-selected span | 4/4 | 40/41 |
| Scam results with any author-span overlap | 4/48 | 41/48 |
| Generic route | 111 | 69 |
| Non-generic route, all qualities | 9 | 51 |
| Relevant specific route, AI review | 6 | 42 |
| Partial route, separately recorded for v6 | Unseparated | 6 |
| Misdirected route | 3 | 3 |
| Unsupported safety guarantees observed | 0 | 0 |

Every new response revalidated against its own request. The author-span check uses case-insensitive excerpt containment in any labeled span. A single word can pass. This is a weak lexical check. It cannot verify who benefits or that a reason follows. The single AI review flagged one v5 semantic issue and six v6 cue reasons for caution, including incomplete possessives and prepositions, an inferred online setting and overly specific readings of general verbs. Three v6 High explanations foreground a secondary signal or omit the central requested action. The previously misleading settled-discount interpretation was absent. No perfect explanation-quality claim follows from literal grounding.

For v6, the 48 scam routes comprised 33 specific, six partially helpful, three misdirected and six generic. A partial route gives a useful protective step but misses the authority, recipient or sensitive action requiring verification. Mismatches routed hiring misconduct to document or retail-order services, and a financial deception to document handling. An independent contact method does not guarantee the right organization. The v5 figures use the prior single-review rubric, which did not separate partial routes. Case-level judgments and data remain outside Git.

## Engineering evidence

| Suite | Passed |
|---|---:|
| Python, including API, masking, privacy, public custody fixtures, pipeline and added contrasts | 434 |
| Frontend | 77 |
| Playwright Chromium desktop | 26 |
| Playwright Chromium mobile | 26 |
| **Total** | **563** |

Ruff lint and format checks, TypeScript and Vite production build passed. Earlier test runs caught masking entry-point, URL marker, warning-scope and route regressions. These were addressed before the single candidate benchmark run. Browser testing initially encountered a Windows command-path issue, then two late mobile failures with a shared server. Each project now starts a separate loopback server with the unchanged 30-request rolling limit. Both passed together with retries disabled. The shared limit is a plausible cause, unconfirmed by a recorded status code. Only browser test configuration, the engineering test pin and documentation changed after scoring.

Privacy regressions cover masked identifiers, no stored live text, inert markup, no supplied-link traffic, sanitized failures, no-store responses, logs and an unchanged analytics snapshot after live use. No tested privacy regression failed in the final run. This is scoped engineering evidence.

The first synthetic batch added eight records and eight templates. The second reconciled 10 inputs as one rejection, two replayed IDs and seven accepted records. The seven comprise five new templates and two repeats. All 12 Gold selections reconcile to 15 accepted records, 13 distinct templates and two repeats overall. Full replay skipped 17 valid IDs and rejected one invalid row, adding zero records and zero templates. The snapshot SHA-256 stayed `a6379c91975acb220c740aeafadfd5cacaccd8b4a87afc533000e485eda6136d`. The tests include rollback, retry, database consistency, live/offline agreement and browser checks of aggregate cells.

## Reproduction and execution

The detector fingerprint follows `evaluation.study.candidate_digest`. Hash normalized Python bytes with CRLF converted to LF, then feed each relative path, NUL and raw file digest into SHA-256, sorting within `scamshield` first and `evaluation` second. Globally sorting both packages together would produce a different value. The fingerprint excludes tests, web, external runners, data and reports.

| Artifact | SHA-256 |
|---|---|
| Frozen v5, before implementation and reconstructed from Git | `82cd2c554d3574d36b81c42fdbedca3859e8ce825a2b0d513ca2804eeeb1d098` |
| Uncommitted v6 before and after scoring | `9214cd528e8443322f65d4184214e419d4250b3d09cc003cdc118dbf9aca4213` |
| Exact saved and reproduced v5 predictions | `a0217da51879dbfa0f376c10457bbaaf9a8973e1ef8dca2f2dfc0f7e7508bee2` |
| v6 predictions | `940d838415a031822735228ea66c75c4f7acc7a9909c973243fb9c411f96897b` |
| v6 run script | `f613753be0d2cdd7a13b36aa71eccb2e44debb7f909b85c4cf8b400ead30a9d4` |
| Aggregate comparison | `a8588ed13adcda67a86109c2ca748db7b3cb7c7527ac0d5988cf45eb3dc370c1` |

Windows 11 build 26300, PowerShell, Git 2.52.0.windows.1, Python 3.12.10, pytest 9.2.0, FastAPI 0.168.5, Pydantic 2.14.4, Ruff 0.17.8, Node 24.19.0, npm 11.17.0, Vitest 4.1.12, Vite 8.4.6 and Playwright 1.60.0. First worktree inspection on 30 December 2026 at 06:29:57 UTC. The single pinned prediction pass ran from 06:43:32.562693 to 06:43:32.922781 UTC with 120 complete outputs. These timestamps describe a local loop, not a throughput benchmark. Saved-output audit completed by 06:45:58 UTC. Codex (GPT-6 family) assisted with architecture, implementation, test creation and subjective audit. Exact serving model build, inference time and metered token usage were unavailable. No agents or ML runtime were used for classification.

The linked checkout used the existing pinned Python environment in the first worktree. Playwright used a temporary copy of its configuration with the Python executable path adjusted. That copy was removed. Principal checks were `python -m pytest -q tests --tb=short`, `python -m ruff check .`, `python -m ruff format --check .`, `python -m scamshield.pipeline.build --through demo-01`, two full builds with the same database, `npm.cmd --prefix web run test -- --reporter=dot`, `npm.cmd --prefix web run typecheck`, `npm.cmd --prefix web run build`, and `npm.cmd --prefix web run e2e -- --config=playwright.k3.local.ts`. The protected one-pass script uses exclusive new output creation. Its original launch supplied script text through an environment variable. The saved audit reads predictions without invoking analysis.

## Change inventory and recommendation

- Core files under `scamshield/core/` are `signals.py`, `context.py`, `detection.py`, `cues.py`, `contracts.py` and `explanation.py`. Pipeline files are `build.py` and `classification.py`.
- Python tests are `test_relationships.py`, `test_batch_review.py`, `test_bounded.py` and `test_contextual.py`.
- Web files under `web/src/` are `App.tsx`, `pages/Guide.tsx`, `analysis.ts`, `analysis.test.ts`, `analytics.ts` and `analytics.test.ts`. Browser files are `web/playwright.config.ts`, `web/e2e/check.spec.ts` and `web/e2e/refinement.spec.ts`. This report is new. No lockfile changed.
- The working tree has 18 tracked changes and four new files, intentionally uncommitted with nothing staged. No push, merge, publication or deployment occurred.

**Next decision.** Review the frozen development candidate and the flagged explanations before considering any new evaluation. The highest-value next design work is explicit event and beneficiary linking across clauses, narrower negation and role scope, and separate routing for the sensitive action and the claimed organization. Require evidence for both sides of the relationship. Use independently authored contrasts with bilingual review, including ordinary paid work and third-party changes authorized by the user. Keep the reserved split closed pending authorization. Historical release gates remain unchanged, including at least 18/20 scams and at most 2/20 legitimate messages in High concern, guidance on 40/40, grounded High findings, no safety guarantees, zero privacy failures and exact pipeline reconciliation. No release gate was adjudicated here.
