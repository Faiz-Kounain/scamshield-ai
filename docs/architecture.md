# ScamShield AI architecture · v1.1.0

[Windows setup](../README.md#run-locally-on-windows) · [API contract](api.md) · [Privacy](privacy.md) · [Release scope](release-notes.md)

The checker answers a single question about a fictional message. The dashboard describes a fixed synthetic inventory. Both paths import the same masking and rules code. Only the offline job writes dashboard data.

![Application diagram with the live request above the separate offline pipeline](screenshots/architecture.png)

## Browser and HTTP boundary

Vite compiles React and TypeScript into `web/dist`. [FastAPI](../scamshield/api/main.py) registers the two pages and static assets at startup when the build exists. Use the same origin for both pages. The page policy restricts connections to that origin and blocks framing. Reporting links require a user action.

```mermaid
sequenceDiagram
    participant UI as React checker
    participant API as FastAPI
    participant Core as Shared Python core
    UI->>API: POST /api/analyze with text only
    API->>API: Apply peer limit, body cap and input validation
    alt Rejected request
        API-->>UI: Fixed error without input
    else Valid message
        API->>Core: Pass text in memory
        Core->>Core: Mask, interpret context and validate cues
        Core-->>API: Band, summary, evidence, uncertainty and action
        API-->>UI: JSON with reviewed reporting options
        UI->>UI: Focus the inline result and clear stale output on edit
    end
```

## How rules-v6 reaches a decision

1. [Masking](../scamshield/core/masking.py) normalises Unicode and replaces recognised identifiers before matching. The [request contract](../scamshield/core/contracts.py) restricts the submission to one text field.
2. [Signals](../scamshield/core/signals.py) separate clauses, quoted text, warnings and completed actions. [Reviewed cues](../scamshield/core/cues.py) cover specific English, Hindi and Romanised variants. Coverage depends on the wording and the distance between related actions.
3. [Detection](../scamshield/core/detection.py) prioritises direct High concern matches. [Context](../scamshield/core/context.py) can connect a request to a recipient, benefit or condition across nearby clauses. A job title alone cannot establish that payment is required for hiring.
4. The contextual High path requires at least two reviewed excerpts. The direct path can use one. [Explanations](../scamshield/core/explanation.py) use reviewed wording. The contract checks source support, guidance and uncertainty before returning the response. The UI renders the selected band and evidence without rescoring.

The sender's identity and intentions remain uncertain. Quoted requests, negation, distant context and mixed-language phrasing can all change the meaning. [Evaluation limits](release-notes.md#evaluation-record)

## Offline data flow

```mermaid
flowchart LR
    A["Synthetic JSONL and manifest"] --> B["Bronze · validate and mask"]
    B --> C["Silver · apply rules-v6"]
    C --> D[("SQLite · IDs, fingerprints and classifications")]
    D --> E["Gold · reconcile all 12 selections"]
    E --> F["Atomically replace analytics.json"]
    F --> G["FastAPI validates snapshot"]
    G --> H["React dashboard"]
    H --> I["Filtered aggregate CSV"]
```

| Stage | Responsibility | What persists |
| --- | --- | --- |
| [Bronze](../scamshield/pipeline/bronze.py) | Process [synthetic fixtures](../data/synthetic/README.md) in manifest order. Check structure and mask valid messages. | Original fictional fixtures stay in source. Rejections use location and reason codes. |
| [Silver](../scamshield/pipeline/silver.py) | Apply the [shared adapter](../scamshield/pipeline/classification.py), resolve source IDs and register first occurrences in a transaction. | `build/silver.production.v6.sqlite3` holds metadata, fingerprints, cue IDs, tactics, bands and history. It excludes message bodies. |
| [Gold](../scamshield/pipeline/gold.py) | Validate history and chart sums. Publish a complete replacement. | `build/analytics.json` contains counts and version metadata. The API serves this file through a validated response. |

[ADR 001](adr/001-fingerprint-only-silver.md) supersedes the early proposal to store masked bodies. A matching rules version and production adapter set `production_ready`. This flag identifies an analytics build. The [release gates](01-understand.md#proposed-acceptance-targets) still apply.

### Record identity and counting

Case folding and whitespace normalization of masked text precede SHA-256 fingerprinting. The binding of a source ID to event time and fingerprint makes a repeat submission a replay. Changing either value for the same ID creates a conflict. A new ID can add another occurrence of a previously seen template. First occurrence follows manifest order across batches.

A template seen only as a repeat in a filtered view still counts as distinct there. Each of three batch choices and four band choices has an aggregate selection. New plus repeat equals accepted in each selection. Both chart totals reconcile independently. Intake totals remain global. [Synthetic analytics](../README.md#synthetic-analytics)

## Recovery and compatibility

Use one writer. [History checks](../scamshield/pipeline/history.py) enforce file hashes, order and versions. Preserve input line endings. A failed batch rolls back. Rerunning the original build skips completed IDs and retries publication. A v4 or v5 analysis contract may still parse in the checker. The current dashboard requires rules-v6 and schema 2.

For conflicting history preserve the previous database and snapshot. From a fresh source directory, run the [normal setup](../README.md#run-locally-on-windows). To inspect a separate rebuild, use **unused** paths in the same checkout.

```powershell
.\.venv\Scripts\python.exe -m scamshield.pipeline.build --database build/review.sqlite3 --output build/review.json
```

Check the totals, then repeat with those paths and confirm zero additions. The API continues to read the default snapshot. SQLite fingerprints cannot reconstruct inputs for a detector upgrade.

## Deferred hybrid design

[Historical ML feasibility](05-ml-feasibility.md) and [subsequent research](release-notes.md#research-boundary) document offline investigations. The educational application requires no model files, inference server or runtime downloads.
