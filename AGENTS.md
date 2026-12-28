# ScamShield AI repository instructions

## Scope and authority

ScamShield AI helps people assess suspicious messages and choose an independent way to verify them. This is a seven-day solo challenge project. Read [Understand](docs/01-understand.md) in full before changing behavior. It defines the approved requirements and acceptance gates. [Plan](docs/02-plan.md) proposes the implementation. Confirm stage approval before starting implementation. If the plan conflicts with Understand, follow Understand and flag the discrepancy.

Work within the requested stage. Preserve the approved documents unless explicitly asked to revise them. Keep the interactive synthetic dashboard, verification guidance and India reporting in the core MVP. Protect the seven-day release schedule. Start optional work only after all six core gates pass, the release is ready, time remains and the work is authorized.

## Architecture after plan approval

- Keep React/TypeScript pages under `web/src`, FastAPI transport in `scamshield/api`, pure masking and detection in `scamshield/core` and offline processing in `scamshield/pipeline`. Keep scoring logic out of UI components and SQL out of live endpoints.
- Share versioned masking, rules and reviewed guidance across both paths. Accept only message text for classification. Use the exact bands “High concern”, “Verify first” and “Insufficient context”. Ground explanations in masked cues. Give an independent action for every result. Never promise safety or infer sender identity.
- Keep 1930 visible before submission. Follow the approved India reporting routes at every band. Use reviewed official destinations and user-initiated navigation. Recheck government sources before changing advice.
- Ingest only approved synthetic fixtures. Validate and mask before persistence. Use stable source IDs, transactional completion and normalized masked templates. Preserve first occurrence across batches. Reconcile counts before publishing an aggregate-only snapshot atomically. Keep **Synthetic data — demo only** visible in every dashboard state.
- Keep React, TypeScript and Vite for the UI, Python and FastAPI for live checks, Python/SQL and SQLite for the offline Bronze/Silver/Gold pipeline, and aggregated JSON for the dashboard. Use GitHub Actions and Docker. Preserve a deterministic rules-only baseline. Avoid paid APIs and external inference.

## Optional enhancements in strict priority order

Keep the ML and Spark extensions each under its own directory in `extensions/` with separate dependency locks, tests and opt-in CI jobs. Keep core imports, installs, builds and tests independent of these packages. Verify the core image works without ML artifacts, scikit-learn, PySpark, Parquet tooling or Java. Never put Spark or its JVM in any live image.

1. **Lightweight ML.** Train TF-IDF and Logistic Regression offline on permitted, masked, reviewed examples. Exclude live, dashboard and holdout data. Split by family and campaign before fitting. Fit preprocessing on training folds only and tune on validation only. Compare locked rules and hybrid candidates on independent unseen families using the plan’s promotion criteria. Treat scores as signals without probability claims. Require a reviewed cue for any escalation. Reserve High concern for rules and never downgrade their result. Test exact deterministic fallback for disabled, missing, invalid, slow or failing models. Repeat all core gates for a hybrid release.
2. **Offline PySpark and Parquet.** Use the same synthetic inputs, order, masking and rules. Test partitioned incremental processing, deduplication, data quality, retries and replay. Require exact logical equivalence to core Silver records, rejection and replay accounting and every Gold selection. Preserve the reference snapshot.
3. **Screenshot analysis.** Require review and redaction before analysis. Keep images transient.
4. **English/Hindi explanations.** Require bilingual review of guidance and reporting urgency.

## Privacy and security

- Treat pasted text as sensitive and untrusted. Keep it transient. Exclude it from logs, validation errors, telemetry, URLs, browser storage, analytics, fixtures and test artifacts. Clear stale UI state. Disable response caching for analysis.
- Enforce request and text limits server-side. Mask emails, phone numbers, account identifiers, codes and URL parameters. Return only short masked excerpts. Render plain text. Never execute embedded instructions, fetch supplied links or insert raw HTML.
- Use fake identifiers for tests. Keep raw secrets, environment files, evaluation cases and generated databases out of Git and release images. Inspect failure paths for accidental disclosure. Avoid debug logging and recorded browser traces containing input.

## Coding and verification

Use typed Python with snake_case names, PascalCase React components and camelCase TypeScript identifiers. Keep interfaces explicit, functions focused and errors actionable. Reuse existing patterns. Pin dependencies and update lockfiles with intentional dependency changes. Provide keyboard access, visible focus, text labels and accessible loading, empty and failure states.

Run relevant checks from [the plan](docs/02-plan.md#8-local-execution-automation-and-deployment) once implemented. Use Ruff, pytest, TypeScript checks, frontend tests and Playwright. Test changed behavior through its entry point. For documentation changes check links, scope and Git status. Report commands actually run, outcomes and any skipped checks.

Before production release or distribution of a runtime image, verify all six Stage 1 gates.

The owner approved one exception for ScamShield AI v1.0.0 Educational Prototype. A versioned source archive with local setup instructions may be distributed for cybersecurity awareness after hosted checks, review and final owner authorization. Use fictional examples, disclose the failed detection gate and retain every historical result and threshold. Hosted services and commercial deployment remain blocked.

- Freeze 40 held-out cases by template family before tuning. Keep labels, expected cues and actions outside development, CI and dashboard data. Evaluate a locked candidate only. Retire cases exposed during tuning. Record all three bands by true label. Require at least 18/20 scams and at most 2/20 legitimate cases in High concern.
- Check independent actions on all 40, zero safety guarantees and evidence for every High concern result.
- Walk through recent suspicious SMS, financial loss and other cybercrime reporting.
- Compare both charts and totals against fixtures for batch and risk filters, empty results and reset. Verify persistent synthetic labelling.
- Require zero seeded identifiers in stored outputs or logs, zero supplied-link fetches and zero markup execution.
- Verify the ten-row second batch adds seven records and five templates. Replay must add zero of each. Test rollback and retry.

## Git and delivery

Prefer an approved public HTTPS deployment of the tested Docker image. Verify cost limits, proxy and host privacy settings, TLS, throttling, sanitized errors and synthetic smoke tests first. Keep a runnable local Docker release as fallback. A failed core gate blocks either release. A failed optional check excludes that enhancement.

Inspect `git status --short` and relevant diffs before and after edits. Review untracked files too. Preserve user changes and avoid unrelated formatting. Never weaken checks to obtain a pass. Stage only intended paths when authorized. Commit, push, publish, provision infrastructure or deploy only when explicitly requested. Do not rewrite shared history or discard work without permission.
