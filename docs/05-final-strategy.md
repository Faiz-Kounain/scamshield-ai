# INT-017 | Final detection strategy and release decision

**Keep rules-v4 unchanged. Finish ScamShield AI as a clearly labelled educational prototype for a presenter-led, synthetic-only demonstration. Release remains BLOCKED.** The software can support a walkthrough now. Before presenting it, make the limits visible and rehearse the local demonstration. Neither a public service nor a distributed local Docker release passes the [core gates](01-understand.md#proposed-acceptance-targets).

The deciding result is **12/20 scams flagged High concern against a minimum of 18/20**. Seven misses received Insufficient context. Treating that band as reassurance is the main risk to communicate. A working dashboard and 393 previously passing engineering tests cannot compensate for missed scams.

## What the evidence establishes

Branch `review/int-013-014` was clean at `f40f471fa9f084b33cff8cbb13e09d923d24a548`. That commit adds only the INT-016B report and results. The tested application remains at `aeec907` with `rules-v4`, `mask-v2` and `normalize-v1`. The candidate Python digest and existing Gold snapshot match [the acceptance record](05-independent-acceptance-results.json).

The five report and JSON pairs from INT-013 through INT-016B match their respective commits. The eight read-only external JSON files match the recorded SHA-256 values. The synthetic fixtures remain unchanged. This review used private files only for byte hashing. It did not rescore cases or use individual messages to design changes.

[INT-013](04-test.md) and [INT-014](05-review.md) recorded a move from 4/20 to 9/20 on the same primary sample and resolution of the grouped-code masking regressions. [INT-015](05-detection-refinement.md) recorded 17/20 on a separate development subset. These samples cannot be pooled into a single trend.

| Same rules-v4 candidate | [INT-016A development](05-bounded-refinement.md) | [INT-016B fresh acceptance](05-independent-acceptance.md) |
| --- | ---: | ---: |
| Scams flagged High concern | 19/20 | 12/20 |
| Employment and credentials combined | 11/12 | 2/6 |
| Other four categories combined | 8/8 | 10/14 |
| Misses in Verify first / Insufficient context | 1 / 0 | 1 / 7 |
| Legitimate messages flagged High concern | 0/20 | 1/20 |
| Precision / recall | 100% / 95% | 92.31% / 60% |

Only High concern counts as positive. Ambiguous messages are excluded. All 20 fresh ambiguous messages received Insufficient context. Fresh F1 was 72.73% and accuracy was 77.50%.

### Why the development result did not transfer

The **35 percentage point recall gap** compares different messages with identical code. Development emphasized the hiring and disclosure patterns being refined. The category mix changed, but performance also fell within both groups above. The Verify first miss count stayed at one. The Insufficient context miss count rose from zero to seven. Even moving the single fresh Verify first miss to High would leave only 13/20. The primary problem is coverage of actionable evidence.

- **Predefined patterns.** The [classifier](../scamshield/core/detection.py) requires a recognized disclosure or a qualifying payment with reviewed evidence for High concern. Authority, urgency and secrecy alone can leave a message at Verify first. Recognizing a suspicious situation and satisfying the escalation rule are different tasks.
- **Indirect requests.** The [financial matcher](../scamshield/core/conditions.py) links a cost to a purpose using explicit conditions, word order and limited context. The classifier carries at most 100 characters from each adjacent segment. A benefit mentioned earlier, an implied recipient or a pronoun with a distant referent can break that link. Nearby unrelated costs can also be linked incorrectly.
- **Language and paraphrases.** Unicode input support preserves mixed scripts. Most request patterns are English, with narrow Hindi constructions for some secrets. Reordered requests, transliteration and unfamiliar phrasing can escape the available patterns. The published aggregates do not establish a language-specific miss rate.
- **False alarms and safeguards.** Warnings, educational passages, negation, settled charges and incidental expenses receive special handling. Relaxing them broadly risks flagging legitimate reminders. The one fresh false positive was in employment. All 13 High results had grounded cues, so evidence presence alone did not establish intent.

These are plausible mechanisms from source review. The data cannot assign a cause to each miss. Each scam changes recall by five points. The fresh sample has three or four scams per category. AI authorship in an ongoing conversation, possible semantic overlap and lack of independent human adjudication limit both studies. Neither estimates real-world performance.

## Architecture decision

| Consideration | A · Current rules | B · Local TF-IDF and logistic regression with rules | C · Semantic LLM with deterministic controls |
| --- | --- | --- | --- |
| Generalization | Reliable on covered wording, brittle on implicit intent | Could combine weak word and character patterns across paraphrases. Unseen vocabulary and context remain difficult | Could relate distant clauses and mixed-language intent. Errors, invented rationales and instruction following need evaluation |
| Privacy | Transient local processing, reviewed excerpts | Local inference on masked text. Training data, vocabulary and artifacts need protection | Hosted inference would send potentially sensitive residual text outside the app. Local inference avoids that transfer but needs controlled logs and artifacts |
| Runtime and cost | Existing Python CPU path, no inference fee | CPU inference plus vectorizer, separate packages, training and versioned model files | Hosted latency, availability and usage cost, or local model weights, memory and compute |
| Explanation and safety | Fixed excerpts, reasons and actions are auditable | Feature weights are signals. Require a reviewed cue, retain deterministic actions and fall back exactly to rules | Treat output as untrusted. Validate structured proposals and cited spans locally, forbid tools and generated advice, retain deterministic decisions and fallback |
| Data needs | Reviewed rules, benign counterexamples and unseen evaluation families | Permitted masked labels across campaigns, hard negatives, grouped training and validation, independent tests | Representative multilingual and adversarial evaluation, model and prompt version controls, independent review even without training |
| Solo feasibility | Already implemented and tested | Moderate integration effort plus substantial corpus and evaluation work | Highest operational and verification burden. External inference conflicts with the approved boundary |

**Choose A for the demonstration.** No essential detector change is justified within this scope. The [implementation plan](02-plan.md#10-conditional-enhancements-in-priority-order) defers optional ML until the core passes. Under its policy B can raise Insufficient context only to Verify first with a reviewed cue. High concern remains rules-only, so the set of High decisions cannot change. C would require a new architecture review and fresh safety evidence. Neither alternative has measured performance here.

Do not add keywords from acceptance failures or repurpose private cases for training. If production work resumes, first decide whether to authorize a different method of establishing High concern with verifiable evidence. Require separate development families, legitimate counterexamples, a locked candidate and a fresh independent assessment. Keep every threshold.

## Prototype readiness

The following assessment combines code inspection and recorded INT-016B verification. INT-016B recorded 299 pytest, 70 Vitest and 24 Playwright passes with zero failures. No application tests were rerun in INT-017.

| Area | Evidence and boundary |
| --- | --- |
| Checker and errors | [Checker](../web/src/pages/CheckMessage.tsx) supports examples, editing, cancellation, clearing, limits and error feedback. [Results](../web/src/components/Result.tsx) show uncertainty and an independent action. All 40 labelled cases had guidance, 29 used the generic trusted-number action. No safety guarantees were found. |
| Disclosure | The checker asks users to remove secrets but lacks a prominent educational-use warning. The dashboard discloses synthetic data. Its “Lower concern” caption for Insufficient context can imply reassurance. Use the exact band names in the walkthrough and prioritize that wording in any later UI review. |
| Privacy and security | [FastAPI](../scamshield/api/main.py) limits input, throttles locally, sanitizes failures and sets no-store. Seeded masking, no supplied-link traffic, inert markup, log and storage isolation tests passed. Unusual identifiers and hosting infrastructure remain unverified. Use fictional inputs only. |
| Reporting and access | [Reporting](../web/src/components/Reporting.tsx) shows 1930 before input and separates loss and cybercrime complaints from recent suspicious communications. Recorded tests checked links and reporting during failure. Keyboard, focus, desktop and emulated mobile passed. Screen reader speech and physical devices remain unverified. Official destinations were not contacted in this review. |
| Analytics and reproducibility | Transient Bronze validation, [fingerprint-only Silver](adr/001-fingerprint-only-silver.md) and aggregate Gold isolate live submissions. Of 18 rows, 1 was invalid and 2 replayed, leaving 15 records, 13 distinct templates and 2 repeats. Batch two added 7 records and 5 templates. Replay added zero. Both charts reconciled across 12 selections including empty states. Reset, recovery and persistent labelling passed. |
| Delivery | [README](../README.md) has only a brief description. The planned Dockerfile, GitHub Actions workflows and health endpoint are absent. Hosting controls and costs are unverified. These are release tasks. A presenter can use a local development build without distributing it. |

## Prioritized closeout

1. **Make the demonstration boundary explicit.** Put the following notice before the checker in the presentation and keep it visible during the walkthrough. For any later hands-on version, place equivalent wording in the checker itself. Keep reporting visible.

   > Educational prototype. Use fictional examples only. The checker can miss scams. Insufficient context does not mean a message is safe. Verify requests independently.

2. **Document and rehearse locally.** Add a tested quick start, limitations and a two-path diagram to the README. Show transient React → FastAPI → masked rules separately from synthetic Bronze → SQLite Silver → Gold → dashboard. Rehearse on loopback with access logs disabled, matching v4 assets and Gold. Check a built-in example, an uncertain result, reporting, filters, empty state and reset. Use a recording if a live walkthrough is impractical.
3. **Prepare the video, presentation and evidence pack.** Show the user decision, grounded cue, independent action, analytics isolation and replay. End with 12/20 versus 18/20 and the blocked decision. Index commits, architecture decisions, five historical report pairs, checksums, Codex contributions and measured test counts. Exclude private cases, raw inputs, logs and databases.
4. **Keep release review separate.** Require a fresh locked candidate to reach ≥18/20 scams, ≤2/20 legitimate High, 40/40 independent steps, zero safety guarantees and grounded evidence for every High. Repeat reporting, dashboard, privacy, pipeline and engineering checks. Before distribution verify Docker, CI, health and rollback, and recheck official destinations. Public hosting also requires approval, verified TLS, proxy logging and retention controls, throttling and budget. A failed core gate blocks both release paths.

## INT-017 execution record

Codex (GPT-6 family) used local PowerShell, Git history and diffs, source search, Python standard-library checks of hashes and aggregate JSON, and a Markdown patch. Exact model identifier, reasoning effort and token usage were unavailable. Elapsed time from 05:44:42 to 05:47:06 UTC on 28 December 2026 was 144 seconds through review and drafting, excluding final file verification.

Principal commands included `git status --short --branch --untracked-files=all`, `git log -5 --format='%H %s'`, `git show -1 --stat --oneline`, `git ls-files`, `git diff --check`, `git diff --cached --check`, `Get-Content`, `Get-ChildItem`, `rg` and inline `.\.venv\Scripts\python.exe -B -X utf8 -`. Python compared historical paths using `git diff <revision> -- <paths>`, verified SHA-256 values and checked report links and counts. No external services, installations, predictions, builds or deployment operations were used.

The only new path is `docs/05-final-strategy.md`, untracked. HEAD remains `f40f471` with no staged or tracked changes.
