# ScamShield AI — Stage 2 implementation plan

**Status — proposed for approval.** One developer, seven days. [Stage 1](01-understand.md) governs scope and release criteria. The seven-day commitment covers the deterministic core and a tested Docker release. Prefer a verified public deployment for submission. All implementation paths and commands below are proposed.

## 1. System and trust boundaries

Ship one responsive web app. Run a separate batch job during development and release builds. Both use the same versioned Python masking and detection functions. They share code only.

```mermaid
flowchart TB
  subgraph Live["Live check · transient"]
    A["React message form"] -->|POST /api/analyze| B["FastAPI validation"]
    B --> C["Mask and classify in memory"]
    C --> D["Risk, masked cue and verification step"]
    D --> E["React result and India reporting links"]
  end
  subgraph Offline["Offline · synthetic only"]
    F["Two synthetic batches"] --> G["Bronze · validate and mask"]
    G --> H["Silver · SQLite records and templates"]
    H --> I["Classify, reconcile and aggregate"]
    I --> J["Gold · validated JSON snapshot"]
  end
  J -->|Build artifact| K["Static assets served by FastAPI"]
  K -->|GET /analytics.json| L["React dashboard"]
  M["Shared Python rules"] -.-> C
  M -.-> I
```

Only the compiled UI, reviewed guidance, detector and aggregate snapshot enter the serving image. The batch job has no public endpoint. The runtime has no ingestion credentials, writable history or analytics database. The dashboard never receives message text. Release checks reject a missing or invalid snapshot. A dashboard failure leaves message checks and reporting available.

## 2. Technology decisions

| Area | Selection and rationale | Trade-off and alternative |
| --- | --- | --- |
| UI | React, TypeScript, Vite and plain CSS. Typed API responses and local component state cover two pages and shared filters. Use labelled CSS bars with a table equivalent. | A server-rendered form would be smaller. React adds a Node build but simplifies filter updates and accessible state transitions. Skip a global store and chart library. |
| API | Python, FastAPI, Pydantic and Uvicorn. One typed JSON contract and one language for detection and batch logic. | A browser-only app avoids transmitting text but would require moving or duplicating Python rules. Server processing requires careful log controls. |
| Storage | SQLite transactions and SQL for the offline job. Publish small, immutable JSON summaries. | SQLite suits one writer. PostgreSQL adds hosting, migrations and credentials. Revisit for concurrent writes or shared mutable data. |
| Processing | Python standard library iterators, JSON and SQL grouping for the core. | Two small batches fit one process. A separate post-MVP PySpark/Parquet job can demonstrate partitioned processing and equivalence at larger scale. Keep its JVM and build tooling offline. |
| Detection | Reviewed deterministic rules and guidance templates. No external model, paid API or API key required. | Transparent and reproducible, with limited coverage of paraphrases, obfuscation and unfamiliar contexts. Measure misses explicitly. |

**Dependency boundary.** The diagram covers the essential MVP. The optional hybrid build adds a local signal provider after masking. The optional Spark job reads the same synthetic manifest independently and compares its output against Gold. Neither extension is required for core installation, tests, deployment or dashboard generation.

## 3. Live analysis contract

**Proposed limits.** Accept one English message as `POST /api/analyze` with JSON field `text` only. Trim and enforce 1–2,000 Unicode code points in the UI and API. Cap the request stream at 32 KiB before JSON parsing, including requests without a declared length. Return fixed messages for malformed or blank input (400/422), oversized requests (413), wrong media type (415), throttling (429) and internal failures (500). Strip input values from validation errors.

Return `band`, `cues[]` with reviewed cue IDs, short masked excerpts and reasons, `verificationStep`, `uncertainty` and `rulesVersion`. Supply reporting content independently in the UI so it remains usable during outages. Never echo the full submission. Use the following order.

1. Normalize Unicode and spacing, mask sensitive values, then match bounded phrases within clauses. Preserve typed placeholders and a masked display copy. Distinguish requests to disclose a code from warnings such as “never share your code”. Exclude negated requests locally, then inspect other clauses.
2. Apply the strongest matching rule below. Record every supporting cue and choose one primary tactic by fixed precedence (code or credential disclosure, payment, impersonation, pressure, other). Keep a reason and reviewed action for each rule. Prefer a short masked phrase around the request. With insufficient evidence, omit the excerpt if necessary and name the missing context.
3. Choose an independent action by scenario. For an interview deposit, use the campus placement office. For a manager requesting gift cards, use the company directory. For an account warning, call the number on the bank card. For a parcel fee, open the retailer’s app directly. Otherwise pause and use a previously trusted contact channel. Never copy contact details from the message into advice.

| Band, in decision order | Evidence | Example explanation |
| --- | --- | --- |
| High concern | Explicit request to disclose credentials or a one-time code, payment required to unlock a job or prize, or a payment request coupled with secrecy or a threat | “The sender requires a deposit before an interview.” |
| Verify first | A weaker cue such as an unconfirmed payment request, urgent account issue or sign-in link without a high-concern combination | “The deadline creates pressure. The sender’s identity is unclear.” |
| Insufficient context | No actionable cue, ambiguous fragment or unsupported language | “This excerpt gives too little information to confirm who sent it.” |

A band describes evidence in the text. Sender identity remains unverified. Avoid probabilities and safety assurances. Test legitimate reminders alongside scams to control false alarms. The frozen evaluation determines whether this approach meets the targets.

## 4. Offline data engineering

**Input contract.** Generate synthetic JSON Lines in a fixed batch order. Each row carries `source_id` (stable across batches), `batch_id` (matches the manifest), `event_at` (UTC timestamp) and `text` (same limits as live input). Use allowlisted synthetic IDs and reject unknown fields, including labels. Use synthetic placeholders in committed fixtures. Generate realistic fake identifiers for masking tests in memory only.

| Layer | Grain, transformation and persistence |
| --- | --- |
| Bronze | Stream each row in memory. Validate types, required fields, timestamp and limits. Mask URL parameters, emails, account numbers, phones and codes using typed tokens before persistence. Preserve verbs such as “send the code”. Reject ambiguous residual identifiers for review. Store only a safe ID or batch/line reference and reason code for rejects. |
| Silver | SQLite `records` has one row per accepted source ID, with first batch, event time, masked text, template ID, new/repeat flag, primary tactic, band and rules version. `templates` has a unique normalized masked string and first source ID. Keep cue IDs for audit. Review cases where masking collapses different requests. |
| Gold | SQL computes a summary for each batch and band selection, including “all” values. Export schema version, rules version, synthetic flag, batch list, totals and new/repeat counts by tactic and by band. Exclude source IDs, template keys, text and timestamps. |

**Incremental processing and retries**

1. Process batches in manifest order and rows in stable line order. Normalize masked text with case folding and collapsed whitespace. A new ID matching an existing template is an accepted repeat. An identical source ID with matching normalized content and event time is a replay even in a later batch. Reject conflicting reuse of an ID and flag it for review.
2. Use one writer and one transaction per batch. Insert templates and completed classifications together. The committed record is the completion marker. Upsert rejection reasons by batch and line. Roll back on unexpected failure, then retry the batch. Enforce uniqueness in SQLite. Rebuild from both batches in a fresh database when rules, masking or batch order change.
3. Validate before publishing. Write a temporary snapshot and replace the prior file atomically after checks. If export fails after commit, regenerate from committed rows. A clean build replays both inputs in sequence. Exercise incremental retries against the same database in tests.

**Counting rules.** New means first occurrence across the ordered dataset. Filters preserve this flag. A template first seen in batch one and repeated in batch two counts as one distinct template and one repeat when viewing only its batch-two occurrence. Compute distinct templates directly per selection. Never sum distinct counts across batches.

**Quality gates.** For each run, input = rejected + replayed + newly accepted. For each selection, records = new occurrences + repeats = total in each chart. Check valid bands, one primary tactic per row, unique IDs, template references, one first occurrence per template, consistent versions and zero seeded identifiers. Compare Gold with independently hand-counted fixture totals. Include a batch/band combination with zero rows. Block publication on mismatches.

## 5. Interface and user journey

Use two navigation links, **Check a message** (`/`) and **Analytics** (`/analytics`). Serve both URLs on refresh. Keep a visible **India reporting** link to an accessible guidance section. Use high-contrast type, visible focus, labelled controls, keyboard navigation and text alongside color. Test at 360 px and desktop widths.

- **Check.** Show “Lost money? Call 1930 immediately” above the form. Provide a remove-secrets prompt, labelled textarea, count, Analyze and Clear. Show inline validation. While checking, announce progress, disable duplicate submission and discard stale responses on edit or clear. On failure, offer retry and keep official guidance visible. Clear sensitive state on navigation.
- **Result.** Focus the risk heading, explain the highlighted masked request in plain English, then show one independent action and reporting options. Render excerpts as inert text. Keep the verification step visible even for weak evidence.
- **India reporting.** For financial loss, prioritize 1930 immediately and the [National Cyber Crime Reporting Portal](https://www.cybercrime.gov.in/). Direct other cybercrime victims to that portal. For a suspected attempt by SMS, call or WhatsApp within 30 days, offer Chakshu on [Sanchar Saathi](https://www.sancharsaathi.gov.in/). Use the [approved government references](01-understand.md#reporting-guidance-for-india), recheck destinations before release and allow only user-initiated reporting. Never transmit the submission to a reporting site.
- **Analytics.** Pin **Synthetic data — demo only** above every state. Use three summary cards for accepted records, distinct templates and repeats. Batch and risk selectors update both labelled grouped bar charts and totals together. Pair new and repeat counts by tactic and by risk band. Show sample composition, direct numeric labels and a short explanation of first occurrence. Fit a desktop screen and stack on mobile. Provide loading feedback, retry on failed or incompatible snapshots, and a zero-count empty view with Reset. Reset restores both batches and all bands.

## 6. Repository layout and conventions

Proposed tree, with the repository root as the Python working directory.

```text
AGENTS.md
docs/                       Stage decisions and acceptance criteria
scamshield/
  api/main.py               HTTP boundary, errors, static assets and health
  core/                     masking.py, detection.py, guidance.py, contracts.py
  pipeline/                 build.py, validation.py, silver.py, gold.py
extensions/                 optional, created only when work begins
  ml/                       training, local signal adapter, evaluation and own lockfile
  spark/                    offline Parquet job, parity tests and own lockfile
data/synthetic/             reviewed batches and ordered manifest
web/
  src/pages/                CheckMessage.tsx, Analytics.tsx
  src/components/           form, risk result, reporting, filters and bars
  src/lib/                  API client and snapshot types
  e2e/                      browser journeys
tests/                      unit, integration, pipeline and privacy fixtures
evaluation/                 isolated runner and label schema only
build/                      ignored SQLite state and generated snapshot
.github/workflows/          verification and gated release
requirements.txt            pinned core runtime only
requirements-dev.txt        includes core requirements and core test tools
Dockerfile                  multi-stage release build
```

Use Python snake_case, typed pure core functions, PascalCase React components and camelCase TypeScript identifiers. Keep SQL in the pipeline and transport logic in the API. Use explicit field mappings at JSON boundaries. Keep UI tests beside components. Add ignore rules for local data, Node dependencies, browser artifacts and private evaluation files before generating them.

## 7. Verification and release gates

**Prevent leakage.** Before tuning, group cases by scenario and paraphrase family, including masked variants. Assign entire families to development or holdout. Check normalized overlap against development and dashboard fixtures. Freeze 20 scam and 20 legitimate cases including urgent reminders, expected cues and independent actions in a private versioned bundle outside the repository. Record its checksum. Prefer independent review if available. A solo author may remember cases, so document this limitation.

Tune only on development examples. Keep holdout inputs out of builds and routine CI. Lock the candidate rules before evaluation. The runner passes only message text to the detector and joins labels afterward by case ID. Report a two-by-three true-label versus predicted-band table and outcome counts. If the candidate fails, record the miss and block release. Once cases inform tuning, retire them and freeze fresh unseen families before a new acceptance run.

| Stage 1 gate | Test and required result |
| --- | --- |
| Misses and false alarms | Unit-test rule precedence, negation, pressure and benign reminders. On holdout, at least 18/20 scams and at most 2/20 legitimate cases receive High concern. Both lower bands count as misses for scams. |
| Guidance | Review all 40 outputs against expected actions. Require 40 independent steps, zero safety guarantees and a present, correctly cited cue for every High concern result. |
| Reporting | Browser tests cover a recent suspicious SMS, financial loss and another cybercrime. Verify 1930 before submission, correct destinations at every band and availability during API failure. |
| Dashboard | Compare cards and both charts with independent counts for both batches together, each separately, a single band and an empty intersection. Test Reset and persistent synthetic labelling through loading and error states. |
| Privacy and security | Seed fake identifiers in success, validation and failure paths. Scan responses, logs, databases, rejects and exports for zero raw seeds. Submit markup, deceptive links and embedded instructions. Monitor browser and server for zero supplied-link requests or markup execution. Confirm a live check leaves analytics unchanged. |
| Pipeline | Batch two has 10 rows, 2 replays, 1 invalid and 7 new IDs including 2 repeats of prior templates. Require +7 records and +5 templates. Replay adds zero of each. Inject rollback, conflicting IDs and export failure, then compare retry output with a clean build. |

Integrate API tests for blank, exact-limit, over-limit and malformed requests. Test the built app with Playwright for keyboard operation, mobile layout, stale responses and direct navigation. These gates measure the synthetic demo only. Field performance and user comprehension remain open questions.

**Isolation tests.** Build and run the core in a clean environment without scikit-learn, PySpark, Parquet libraries or Java. Check the final Docker image for accidental optional packages and model artifacts. Run extension suites in separate opt-in GitHub Actions jobs with isolated environments. Require the relevant suite before presenting an enhancement. Retain a passing core release if an extension fails.

## 8. Local execution, automation and deployment

**Planned Windows quick start after implementation.** Assume Python 3.12, a compatible Node LTS and npm. Pin the tested toolchain in CI and commit dependency locks. Run from the repository root. The batch command defaults to the ordered synthetic manifest and writes `build/analytics.json`. FastAPI serves that file and `web/dist` separately.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
npm --prefix web ci
.\.venv\Scripts\python.exe -m scamshield.pipeline.build
npm --prefix web run build
.\.venv\Scripts\python.exe -m pytest
npm --prefix web run test
.\.venv\Scripts\python.exe -m uvicorn scamshield.api.main:app --host 127.0.0.1 --port 8000 --no-access-log
```

Open `http://127.0.0.1:8000`. In another terminal run `npm --prefix web run e2e:install` for Chromium once and `npm --prefix web run e2e` against that server. Plan `APP_ENV=local`, `PORT=8000` and `LOG_LEVEL=WARNING` defaults. The hosted launcher reads the assigned port and binds to all interfaces. Use a private file path only in the isolated evaluation runner. No production secrets are required by the app.

**CI/CD.** On pull requests and main, use GitHub Actions for locked installs, Ruff, TypeScript checks, unit and integration tests, two-batch build and replay, frontend build and Chromium smoke tests. Fail on any mismatch. Build the candidate image from the same revision. Keep only aggregate test results. Require a passing private evaluation for the candidate and human approval before a manual release workflow deploys the tagged image. Keep deployment credentials in a protected environment. Smoke-test `/healthz`, both pages, one synthetic check and the snapshot. Roll back to the previous passing image on failure.

**Hosting.** Prefer a public HTTPS URL for the final submission. After approval, deploy the tested Docker image to one small HTTPS container service such as Render, subject to available quota and pricing. Use same-origin requests, restrictive content security policy, no third-party scripts or telemetry, no browser persistence, `Cache-Control: no-store` for analysis and sanitized errors. Disable body capture, debug traces and request logging at app and proxy boundaries. Use bounded requests, concurrency and host rate limits. Verify host logging controls before accepting live text. [OWASP logging guidance](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html) · [OWASP REST guidance](https://cheatsheetseries.owasp.org/cheatsheets/REST_Security_Cheat_Sheet.html)

**Public release gate.** Check the provider's current quota, spend cap and billing terms against the approved budget. Verify TLS, logging and retention settings, throttling and cold-start behavior using synthetic probes. Check that seeded text is absent from accessible logs and error reports. If controls cannot be verified or cost is unacceptable, use the tested Docker fallback. Under deadline pressure, drop optional work first.

**Docker fallback.** Ship the tagged, self-contained core image with the frontend and checked Gold snapshot. Rehearse `docker build -t scamshield:core .` and `docker run --rm -p 127.0.0.1:8000:8000 scamshield:core` from the repository root. Repeat the release smoke tests locally without external APIs, mounted data or optional tooling. Keep the image available offline.

## 9. Seven-day delivery sequence

| Day | Depends on | Essential deliverable and exit check |
| --- | --- | --- |
| 1 | Scope approval | Screen hosting costs and privacy controls. Define contracts and scaffold checks. Freeze evaluation families before tuning. Prepare two synthetic batches and expected totals. Validate masking with seeded identifiers. |
| 2 | Contracts and fixtures | Build Bronze, Silver and Gold with fixture classifications. Prove +7/+5, replay, conflict handling and rollback. |
| 3 | Masking and development cases | Implement shared rules, guidance and API. Pass boundary and cue tests. Replace fixture classifications and rebuild both batches. |
| 4 | Live API | Complete responsive form, masked result and reporting journey. Exercise three reporting paths, failures and keyboard use. |
| 5 | Reconciled Gold snapshot | Complete dashboard and filters. Match all manual totals, empty state and reset. Run integrated CI. |
| 6 | Both pages working | Build the Docker candidate. Run privacy, security, mobile and retry tests. Fix development failures. Lock rules and evaluate the candidate against all 40 cases. |
| 7 | Recorded gate results | Resolve failures under the holdout policy. Verify all six gates, rehearse Docker and rollback, then publish the approved candidate if hosting checks pass. Otherwise present the passing Docker build. Document any unmet core gates and block release on failure. |

## 10. Conditional enhancements in priority order

Start only after all six core gates pass and the release is ready. Use remaining time in the order below. Carry unfinished work beyond day seven without delaying submission. Keep the original core image and synthetic baseline reproducible.

### 1. Lightweight hybrid detection

**Contract.** The core runs deterministic rules alone. In a separate opt-in build, inject a local scikit-learn TF-IDF and Logistic Regression adapter that receives only masked text. Return a versioned signal or “unavailable”. The combiner preserves the rule band, cues and action by default. As a conservative first policy, a positive signal may raise Insufficient context to Verify first only when a reviewed, otherwise weak cue is present, such as an unexplained callback request. Cite that phrase and its uncertainty. Only rules can assign High concern. Never lower a band, invent evidence or present a raw margin as a scam probability.

**Training.** Use a separately curated, permitted English corpus with independently reviewed scam and legitimate labels, family IDs, provenance and dataset version. Include urgent legitimate messages, varied channels and hard negatives. Exclude live submissions, dashboard examples and evaluation families. Mask before persistence. Deduplicate and group paraphrases and source campaigns before splitting into training, validation and independent test sets. Reject cross-split overlap. Defer training if either class lacks representative families for independent testing.

**Evaluation.** Fit the vocabulary, IDF and classifier only on training folds. Choose regularization and the decision threshold on grouped validation data. Freeze preprocessing, model, threshold and combiner together. Compare rules alone, model signals and hybrid outcomes on the same untouched test families. Report sample sizes, signal precision and recall, band counts by true label and changed decisions. Because High concern stays rule-driven, judge added value by extra scams moved to Verify first versus additional legitimate warnings. Require at least one such scam improvement with no additional legitimate warnings on that test before enabling the adapter. Keep the core if evidence is inconclusive. Run all Stage 1 gates on any hybrid release using an independent frozen 20/20 acceptance set under the same leakage policy.

**Failure tests.** Verify identical rules-only output when disabled, absent, incompatible, corrupt, timed out or failing. Validate trusted artifact checksums and preprocessing versions before loading. Test empty vocabulary matches, evidence requirements, bounded latency and zero raw text in model diagnostics. No training or model downloads in request handling.

### 2. Offline PySpark and Parquet

Use a separate Python environment and JVM. Read partitioned synthetic inputs with explicit schemas and stable manifest batch and row ordinals. Keep raw Bronze transient, apply the same validation and masking before writing partitioned masked Parquet. Disable raw row logging. Use the same deterministic rules version as the reference job.

For Silver, compare each incoming batch to committed source IDs using joins. Reject conflicts, count exact replays and anti-join completed IDs. Resolve within-batch duplicates and template first occurrences with ordered windows over stable ordinals. Join prior template history to preserve first-seen status. Persist new Silver partitions and rejection counts to staging. Publish a versioned manifest only after validation, with one writer and an atomic local manifest replacement. On retry, read only committed partitions and skip completed work. Rebuild affected history on manifest reordering or rule changes.

Compute Gold with distributed grouping and exact distinct counts for every filter combination. Collect only bounded aggregates for JSON. Compare both engines on the same manifest, including invalid rows, repeated IDs, masked collisions, shuffled partitions, interrupted retries and full replay. Require identical accepted IDs, rejection reasons, replay counts, normalized template membership, first occurrences, bands, tactics and canonical Gold values including empty selections. Check all Stage 1 reconciliation and privacy gates. Repeat with larger generated batches and multiple partitions. Record measured runtime and row counts without assuming a speedup. Keep the core snapshot authoritative.

### 3. Screenshot analysis

Allow users to review, correct and redact extracted text before running the existing check. Test extraction errors, cancellation and transient handling of images.

### 4. English/Hindi explanations

Offer a language switch for explanations, verification and reporting. Require bilingual review of both versions for equivalent meaning and urgency.

## 11. Decisions for final review

The core stack, deterministic baseline, optional extension order and public deployment preference follow the requirements review. Proposed details for approval include the 2,000-character limit, global first-occurrence counting, conservative hybrid promotion policy and its evaluation threshold. Choose a host and spending limit before deployment. Default to Docker if public release conditions are unmet.
