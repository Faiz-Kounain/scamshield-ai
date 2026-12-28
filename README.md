# ScamShield AI

**v1.0.0 Educational Prototype - Source only**

Use the extracted source for a local cybersecurity awareness exercise. Start in the folder containing this README and follow the [Windows setup](#run-locally-on-windows). The owner approved this educational scope. Production acceptance failed.

**An educational cybersecurity prototype for checking suspicious messages and practicing independent verification.** Built as a solo project for the Build with Codex One-Month Challenge.

A message can look like a routine delivery notice, a job offer or a bank alert while asking you to send money or reveal a code. ScamShield AI highlights the words behind a warning, explains why they matter and suggests a way to check the request outside the conversation.

> **Use fictional examples only.** The checker can miss scams and flag legitimate messages. It cannot confirm who sent a message or whether it is safe. **Production release is blocked.** The frozen detector flagged 12 of 20 scams in [synthetic acceptance testing](docs/05-independent-acceptance.md). The minimum is 18.

[Run locally](#run-locally-on-windows) · [Explore the dashboard](#synthetic-analytics) · [Run tests](#run-the-tests) · [Architecture](docs/architecture.md) · [Release review](docs/06-documentation-release-readiness.md)

![ScamShield AI checker with a fictional-message prompt, prototype disclosure, and India reporting options](docs/screenshots/checker.png)

## Try the checker

1. Open **Check a message** and choose **Bank alert**, **Parcel delivery** or **Job offer**.
2. Select **Analyze message**. Read the risk band, highlighted cues and reasons together.
3. Review **How to verify independently**. For example, a student can confirm an interview payment request through a placement office. A customer can check a delivery in the retailer’s app.
4. Select **Clear** to discard the result. India reporting guidance is available before submission and during analysis errors. Reporting links open only when selected.

The built-in **Bank alert** example asks for a one-time code and threatens an account freeze. The result shows which words triggered concern and suggests a separate way to contact the bank.

![Bank alert result showing High concern, the two cited phrases, uncertainty and an independent action](docs/screenshots/result.png)

### How to read a result

| Band | What the checker found |
| --- | --- |
| **High concern** | A recognized sensitive disclosure request or a qualifying payment demand with supporting evidence. A warning does not prove fraud. |
| **Verify first** | A weaker signal, such as time pressure or a request for payment, that needs independent confirmation. |
| **Insufficient context** | Too little usable evidence for a warning. Scams can receive this result. |

The [rules-v4 engine](scamshield/core/detection.py) uses deterministic patterns and nearby context. It checks for warnings, negation and educational text, and returns reviewed excerpts and explanations. There is no trained classifier, external inference service or confidence score.

## Run locally on Windows

Use PowerShell, Git, Python 3.12 with the Windows Python launcher, and Node.js 24 with npm. The [clean installation check](docs/06-documentation-release-readiness.md#clean-installation) used Python 3.12.10, Node 24.19.0 and npm 11.17.0. Package and browser installation may require internet access. No API keys, separate database server or external fonts are required.

### 1. Get the source

If you already have the project, open PowerShell in the repository root and skip this step. Otherwise, use a repository URL or local Git path containing this version.

```powershell
$source = Read-Host "Repository URL or local Git path"
git clone $source scamshield-ai
Set-Location -LiteralPath .\scamshield-ai
```

### 2. Install dependencies once

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pip check
npm.cmd --prefix web ci --no-audit --no-fund
```

### 3. Build the dashboard and start the application

Run the following from the project root. Check each command succeeds before continuing.

```powershell
.\.venv\Scripts\python.exe -m scamshield.pipeline.build
npm.cmd --prefix web run build
.\.venv\Scripts\python.exe -m uvicorn scamshield.api.main:app --host 127.0.0.1 --port 8000 --no-access-log
```

Open the [message checker](http://127.0.0.1:8000/) and [analytics dashboard](http://127.0.0.1:8000/analytics). FastAPI serves both pages and the API. Press **Ctrl+C** to stop the server.

If the pages are missing, build the frontend before starting FastAPI and restart it. If analytics is unavailable, check that the pipeline successfully published `build/analytics.json`. For incompatible SQLite history, follow the [rebuild procedure](docs/architecture.md#recovery-and-compatibility).

## Synthetic analytics

**Synthetic data — demo only.** The dashboard shows the composition of two fictional batches. Live checks never contribute to the counts. The charts report new and repeated templates by risk band and tactic, with exact values in sortable tables.

![Synthetic dashboard with batch and risk filters, 15 accepted messages, two charts and pipeline reconciliation](docs/screenshots/analytics.png)

Try **demo-02** with **Insufficient context** to see an empty selection. Choose **Reset filters** to return to all 15 records. The pipeline summary always covers both batches.

| First ingestion | Rows read | Rejected | Replayed IDs | Accepted | New templates | Repeat occurrences |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| demo-01 | 8 | 0 | 0 | 8 | 8 | 0 |
| demo-02 | 10 | 1 | 2 | 7 | 5 | 2 |
| **Total** | **18** | **1** | **2** | **15** | **13** | **2** |

A new source ID counts as a record even when its masked template already exists. Reprocessing the same completed records adds nothing. Run the pipeline command again to verify **zero additional records and templates**. See the [fixture reconciliation](data/synthetic/README.md).

## System architecture

React and TypeScript render both pages. Vite builds the frontend. Python, FastAPI and Pydantic handle requests. The offline job uses Python, SQL and SQLite. The paths share versioned masking and detection code, with no data flow from the checker into analytics.

```mermaid
flowchart LR
    subgraph Live["Message check · transient"]
        A["React form"] --> B["FastAPI POST /api/analyze"]
        B --> C["Validate, mask and classify in memory"]
        C --> D["Cues, uncertainty and verification step"]
    end
    subgraph Demo["Offline analytics · synthetic only"]
        E["Two JSONL batches"] --> F["Bronze · validate and mask"]
        F --> G["Silver · SQLite records and template fingerprints"]
        G --> H["Gold · reconciled JSON"]
        H --> I["GET /analytics.json"]
        I --> J["React dashboard"]
    end
```

### Privacy boundaries

- The browser sends the text to the local backend. Remove identifiers and secrets before using the form. The application limits a message to 2,000 Unicode code points after trimming and a request body to 32 KiB.
- The checker processes text in memory, disables response caching and uses fixed validation errors. It displays reviewed evidence as plain text and does not fetch submitted links.
- The batch job stores template fingerprints and classification metadata in SQLite. Only aggregate data reaches the dashboard. Masking can miss unusual identifiers, and fingerprints reveal equality. Keep generated databases private.

See [architecture and recovery](docs/architecture.md) for data contracts, failure handling, version compatibility and the deferred ML proposal.

## Run the tests

After installation and both builds, run these commands from the repository root. Install the Playwright Chromium headless shell once. The browser suite starts its own server on loopback port 8134, which must be free.

```powershell
npm.cmd --prefix web run e2e:install
.\.venv\Scripts\python.exe -m pytest tests -q --tb=short
.\.venv\Scripts\python.exe -m ruff check scamshield tests evaluation
.\.venv\Scripts\python.exe -m ruff format --check scamshield tests evaluation
npm.cmd --prefix web run test -- --reporter=dot
npm.cmd --prefix web run typecheck
npm.cmd --prefix web run e2e
git diff --check
git diff --cached --check
```

The [INT-019 verification](docs/06-documentation-release-readiness.md) recorded 299 Python, 71 frontend and 32 Chromium tests passing. Engineering tests check implementation behavior. Detection quality has a separate acceptance gate.

## Continuous integration

Pushes to `main`, pull requests targeting `main` and manual dispatch run one Windows job. It checks Python dependencies, lint, formatting and privacy regressions, processes both synthetic batches and verifies replay, then runs Vitest, TypeScript, the production build and both Chromium viewport suites. Playwright starts FastAPI against the newly built UI and Gold snapshot.

Mondays at 04:17 UTC the same workflow runs the Python and pipeline stages only. A skipped frontend stage is expected on that schedule. For a failed run, open the first failed step and reproduce it using the [local test commands](#run-the-tests). A green full run covers engineering verification. Production detection acceptance remains blocked.

The run summary and three-day diagnostic artifact contain stage outcomes. GitHub-hosted execution is pending. [Workflow](.github/workflows/ci.yml) · [Local results, schedule and replay instructions](docs/08-automation.md)

## Repository guide

| Location | Contents |
| --- | --- |
| [web/src](web/src) · [web/e2e](web/e2e) | React pages, API clients, styles, unit tests and Playwright journeys |
| [scamshield/api](scamshield/api) · [scamshield/core](scamshield/core) | HTTP boundary, masking, contextual rules, evidence and guidance |
| [scamshield/pipeline](scamshield/pipeline) · [data/synthetic](data/synthetic) | Incremental job and approved demo batches |
| [tests](tests) · [evaluation](evaluation) | Python engineering tests and reviewer tooling. Private evaluation cases stay outside Git. |
| [docs](docs) | Requirements, decisions, evaluation reports and lifecycle evidence |

## Limitations and future work

The English-focused rules can miss indirect requests, novel phrasing and mixed-language messages. Seven of the eight missed scams received Insufficient context. On the small synthetic acceptance set, precision was 92.31% and recall was 60%. These results cannot estimate field accuracy. See the [full evaluation](docs/05-independent-acceptance.md) and [release decision](docs/05-final-strategy.md).

Future work would need independent review of new scenario families, broader language and accessibility testing, and verified release packaging and hosting controls. [Hybrid ML is deferred](docs/05-ml-feasibility.md). The current educational build uses rules alone.

## License

Project code is available under the [MIT License](LICENSE). Third-party dependencies retain their own licensing terms.
