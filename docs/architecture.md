# ScamShield AI architecture

[Local setup](../README.md#run-locally-on-windows) · [Requirements](01-understand.md) · [Plan](02-plan.md) · [Verification](06-documentation-release-readiness.md)

The prototype answers two separate questions. The checker explains a single message in memory. The dashboard describes a fixed synthetic inventory. They share Python code for masking and risk decisions. The only process that writes analytics is the offline batch job.

## Browser and HTTP boundary

Vite compiles the React and TypeScript application into `web/dist`. [FastAPI](../scamshield/api/main.py) mounts the compiled assets and page routes at startup when the build is present. Use one origin. The page policy restricts connections to that origin and disables framing. Reporting destinations are reviewed links opened by the user.

| Entry point | Consumer and contract | Failure behavior |
| --- | --- | --- |
| `/` and `POST /api/analyze` | [Checker](../web/src/pages/CheckMessage.tsx) sends a JSON object containing only a string called `text`. [Response validation](../web/src/analysis.ts) precedes display. | Fixed errors for malformed JSON (400), oversized body (413), wrong media type (415), invalid input (422), throttling (429) and analysis failure (500). |
| `/analytics` and `GET /analytics.json` | [Dashboard](../web/src/pages/Analytics.tsx) selects among [validated aggregate rows](../web/src/analytics.ts). No submitted text or source ID is a filter. | Missing, invalid, fixture-only or incomplete snapshots return 503. An empty filter selection is a valid result. |

```mermaid
sequenceDiagram
    participant UI as Checker
    participant API as FastAPI
    participant Core as Python core
    UI->>API: Submit fictional text in JSON body
    API->>API: Limit request and validate input
    alt Invalid or throttled
        API-->>UI: Fixed error without message text
    else Valid
        API->>Core: Validated text in memory
        Core->>Core: Mask, classify and check evidence
        Core-->>API: Band, reviewed cues and independent action
        API-->>UI: Result and India reporting guidance
        UI->>UI: Clear stale result when input changes
    end
```

[Input handling](../scamshield/api/input.py) limits the stream to 32 KiB. The request must contain 1–2,000 Unicode code points after trimming. Duplicate keys, invisible-only input and unexpected fields are rejected. The default in-process limiter counts up to 30 attempts per peer in a rolling minute. It keeps peer addresses and timestamps in memory. A restart or another worker has separate state.

The browser and server both see the submitted text. The application keeps it out of URLs, persistent browser storage, analytics and application logs. Responses use `Cache-Control: no-store`. The UI renders plain text and never visits submitted links. Use the documented loopback command with access logging disabled. Browser extensions, system diagnostics and any future proxy require their own review. Use fictional examples even on a local machine.

## How rules-v4 reaches a decision

1. [mask-v2](../scamshield/core/masking.py) applies Unicode NFKC normalization, joins common identifier separator variants and masks recognized URL parameters, email addresses, accounts, codes and phone numbers. Unfamiliar formats can evade these patterns.
2. [Detection](../scamshield/core/detection.py) lowercases and collapses whitespace. It hides markup and destinations from evidence matching and filters recognized warnings, negation and instructional language. Some conditions inspect up to 100 characters on either side from adjacent segments.
3. A sensitive disclosure cue or a qualifying [payment condition](../scamshield/core/conditions.py) with usable evidence can produce **High concern**. Weaker cues produce **Verify first**. Without usable evidence the result is **Insufficient context**. Neither lower band establishes safety.
4. [Reviewed phrases](../scamshield/core/cues.py) connect reasons to matching text. The engine resolves overlapping cues and restricts short excerpts to avoid echoing an entire submission. The [result contract](../scamshield/core/contracts.py) constrains the explanation and independent action. The UI never computes a score.

Indirect requests, distant context and unfamiliar multilingual phrasing can defeat these rules. [Fresh acceptance](05-independent-acceptance.md) found eight missed scams and one false alarm. The engine cannot establish sender identity.

## Offline data flow

| Layer | Operation | Durable output |
| --- | --- | --- |
| [Bronze](../scamshield/pipeline/bronze.py) | Read the [approved synthetic files](../data/synthetic) in manifest order. Validate structure and mask in memory. | Original synthetic inputs stay in the repository. Rejections use batch, line and reason codes. |
| [Silver](../scamshield/pipeline/silver.py) | Classify, reconcile source IDs and register first occurrences transactionally. | `build/silver.production.v4.sqlite3` stores metadata, fingerprints, reviewed cue IDs, tactic, band and batch history. It stores neither raw nor masked message bodies. |
| [Gold](../scamshield/pipeline/gold.py) | Reconcile both chart dimensions and counts, validate history and publish by atomic replacement. | `build/analytics.json` contains aggregates and version information. The web server exposes the validated snapshot only. |

[ADR 001](adr/001-fingerprint-only-silver.md) supersedes the plan’s masked-text storage proposal. Its early fixture-only implementation has since gained the [rules adapter](../scamshield/pipeline/classification.py). The snapshot field `production_ready` distinguishes the real rules adapter from test assignments. **It does not authorize release.**

### Record identity and counting

`normalize-v1` case-folds masked text and collapses whitespace. SHA-256 of its UTF-8 representation identifies a template. This operation is separate from detecting evidence. Matching fingerprints expose equality, allow guesses and can merge different original messages after masking.

- Same source ID, same UTC event time and same fingerprint count as a replay. Changed time or fingerprint for that ID is a conflict.
- A new ID with an existing fingerprint adds one record and one repeat occurrence. A new fingerprint adds one record and one new template.
- First occurrence stays tied to the original record across all filters. A template first seen in an earlier batch may appear only as a repeat in a later view. Distinct templates in a selection and newly introduced templates answer different questions.

Gold covers three batch choices and four risk choices, including the respective all options. For each of the 12 selections, new plus repeat occurrences equals accepted records. The risk and tactic charts each sum to that same total. The intake summary remains global. See [verified counts](../README.md#synthetic-analytics).

## Recovery and compatibility

Run a single writer over stable, approved input files. [History validation](../scamshield/pipeline/history.py) checks committed manifest order, whole-file hashes (including line endings), masking, normalization and classifier versions. A batch commits as a unit. If interrupted, rerun the same command. Completed records replay, an unfinished transaction rolls back and publication can be retried independently.

If history is incompatible, first verify the approved source files. Preserve the old database and snapshot. Rebuild in manifest order in a clean checkout, or inspect a separate rebuild using **unused** paths from the repository root.

```powershell
.\.venv\Scripts\python.exe -m scamshield.pipeline.build --database build/review.sqlite3 --output build/review.json
```

Check the [inventory](../data/synthetic/README.md), versions and zero additions on replay before relying on the rebuilt outputs. The API always reads `build/analytics.json`. The separate review file cannot change the running dashboard. Use the [normal setup](../README.md#run-locally-on-windows) in a fresh checkout for a clean demo. Keep SQLite private. The database cannot reconstruct text for reclassification.

## Deferred hybrid design

[INT-018B](05-ml-feasibility.md) concluded **no-go for this challenge**. A future authorized experiment could train TF-IDF and logistic regression offline in an isolated optional extension. It would require permitted, masked, independently reviewed examples, campaign and family separation before fitting, training-only preprocessing and a sealed comparison. Exclude live submissions, demo batches and existing evaluation families.

Rules would run first. Only a reviewed weak cue plus a positive local signal could move Insufficient context to Verify first. Missing, slow or invalid artifacts must give the exact rules-only result. The model could neither downgrade rules nor produce High concern. Insufficient context currently retains no usable cue, and the approved hybrid cannot close the High concern acceptance gap. There is no trained artifact or inference dependency in this build.
