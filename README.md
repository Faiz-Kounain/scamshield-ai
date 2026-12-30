# ScamShield AI

**v1.1.0 educational prototype · Source preparation · rules-v6**

Practise deciding whether to pay, reply or share information. ScamShield AI highlights the request in a fictional message, explains the warning signs and suggests an independent way to check it. The analytics dashboard uses two fixed batches of invented messages.

**Use fictional examples only.** The checker can miss a scam or flag a legitimate warning. No band establishes safety or confirms the sender. Production acceptance remains blocked. Owner approval for publication is pending. [Evaluation and scope](docs/release-notes.md) · [Privacy](docs/privacy.md) · [Local setup](#run-locally-on-windows) · [API](docs/api.md)

![ScamShield AI homepage with the message checker, fictional examples and educational disclosure](docs/screenshots/checker.png)

## Try the checker

1. Choose **Bank alert**, **Parcel delivery** or **Job offer**. Use the built-in text without adding personal information.
2. Select **Analyze message**. The result appears inside the checker below the controls. Keyboard focus moves to the risk band.
3. Compare **What stood out** with the request. Read **How to verify independently** and the uncertainty statement. In the bank example, a request to share a private code appears alongside a threat to freeze the account.
4. Select **Analyze another message** to clear the result and return to the editor. Visit **Scam library**, **Safety centre** and **How it works** for more examples and explanations.

| Band | How to read it |
| --- | --- |
| **High concern** | A reviewed rule found a serious warning sign in context. Inspect the evidence and pause the requested action. |
| **Verify first** | A weaker cue needs an independent check. |
| **Insufficient context** | The checker lacks enough evidence. A harmful message can still receive this result. |

| Inline result · fictional bank alert | Mobile checker |
| --- | --- |
| <img src="docs/screenshots/result.png" width="440" alt="Inline High concern result with code request, uncertainty, evidence and independent action"> | <img src="docs/screenshots/mobile.png" width="345" alt="Mobile navigation, educational notice, checker and sample buttons"> |

**India reporting** is available before and after a check. For financial fraud, call **1930** immediately, then use the [National Cyber Crime Reporting Portal](https://www.cybercrime.gov.in/). For suspected fraudulent communications, see [Chakshu on Sanchar Saathi](https://www.sancharsaathi.gov.in/). Reports are user initiated. [Department of Telecommunications guidance](https://www.sancharsaathi.gov.in/SancharSaathiDocuments/ImportantDocuments/DoT%20combats%20Cyber-frauds%3A%20Central%20system%20to%20stop%20spoofed%20calls%20to%20be%20commissioned%20shortly.pdf#page=2)

## Run locally on Windows

Use Windows PowerShell, Python 3.12 with the Windows launcher and Node.js 24 with npm. Use a **fresh extraction of the matching v1.1.0 source** or a checkout of the reviewed candidate. The v1.0.0 archive contains an earlier checker. Open the folder containing this README. Internet access is needed to obtain dependencies. No paid services, API keys, model files or database server are required.

### Install dependencies

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pip check
npm.cmd --prefix web ci --no-audit --no-fund
```

### Build the matching snapshot and UI

Run each command from the repository root and stop on errors. Use the default detector and both synthetic batches.

```powershell
.\.venv\Scripts\python.exe -m scamshield.pipeline.build
npm.cmd --prefix web run build
```

Expect `rules-v6`, 15 accepted messages, 13 distinct templates and 2 repeats. The pipeline creates `build/silver.production.v6.sqlite3` and `build/analytics.json`. The web build type-checks the UI and writes `web/dist`. An old snapshot or a fixture build can leave analytics unavailable. Preserve previous builds separately and follow [recovery instructions](docs/architecture.md#recovery-and-compatibility) if history is incompatible.

### Start the application

```powershell
.\.venv\Scripts\python.exe -m uvicorn scamshield.api.main:app --host 127.0.0.1 --port 8000 --no-access-log
```

Open the [checker](http://127.0.0.1:8000/) and [analytics](http://127.0.0.1:8000/analytics). Keep the terminal open. FastAPI registers the pages at startup, so restart after a missing frontend build. Stop with **Ctrl+C**. A local educational demonstration can run offline after setup. External reporting and project links require a connection.

### Check the installation

Choose **Bank alert** and verify that the inline result includes `rules-v6`, a highlighted cue and an independent action. Open [the aggregate endpoint](http://127.0.0.1:8000/analytics.json) to confirm `rules_version` matches. A missing page usually means the frontend build was unavailable at startup. A 503 on the aggregate endpoint calls for a snapshot check. The checker can still operate if the snapshot is missing.

## Synthetic analytics

**Synthetic data — demo only.** The dashboard describes the supplied batches. The numbers measure sample composition. Live checks never enter the charts.

![Dashboard with batch and band selectors, sortable breakdowns, interactive risk chart and batch comparison](docs/screenshots/analytics.png)

Select a risk segment or batch bar, inspect the counts and export the selection with **Export filtered CSV**. Try `demo-02` with **Insufficient context** for the empty state. **Reset filters** restores all 15 messages. The pipeline totals always cover both batches.

![Expanded Bronze, Silver and Gold details with record and template reconciliation](docs/screenshots/pipeline.png)

Of 18 input rows, one is invalid and two IDs replay earlier records. The 15 accepted records contain 13 first occurrences and two repeated templates with new IDs. Rebuilding against the same database adds zero records and templates. [Batch inventory](data/synthetic/README.md)

## System architecture

React and TypeScript render both pages. Vite builds the assets. FastAPI and Pydantic validate the request. Python applies shared masking and deterministic contextual rules. The offline job uses Python, SQL and SQLite. Only aggregate JSON reaches the dashboard.

![In-app architecture showing the transient React and FastAPI check above the independent offline analytics pipeline](docs/screenshots/architecture.png)

[Architecture and diagrams](docs/architecture.md) · [HTTP contracts](docs/api.md) · [Privacy boundaries](docs/privacy.md)

## Run the tests

After setup and both builds, install headless Chromium once. Keep ports 8134 and 8135 free for the desktop and mobile servers. Run from the root.

```powershell
npm.cmd --prefix web run e2e:install
.\.venv\Scripts\python.exe -m ruff check scamshield tests evaluation
.\.venv\Scripts\python.exe -m ruff format --check scamshield tests evaluation
.\.venv\Scripts\python.exe -m pytest tests -q --tb=no
npm.cmd --prefix web run test -- --reporter=dot
npm.cmd --prefix web run typecheck
npm.cmd --prefix web run build
npm.cmd --prefix web run e2e
```

The [engineering workflow](.github/workflows/ci.yml) runs full checks on main pushes, pull requests to main and manual dispatch. The Monday schedule at 04:17 UTC runs the Python and pipeline stages. Engineering checks and detection acceptance have separate criteria. [Lifecycle and review status](docs/release-notes.md#eight-stage-lifecycle)

## Limitations and evidence

Rules-v6 uses a fixed vocabulary, sentence boundaries, actor cues and nearby actions. It can misread negation, uncommon phrasing, indirect requests and mixed-language text. Start with short English examples. Coverage of Hindi and Romanised Hindi is limited. The checker cannot establish identity, inspect an account or assign a probability of fraud.

On the reserved synthetic comparison, rules-v6 marked **9 of 32** scam examples High concern. It missed 23 at that threshold. The set was AI-authored and independent blinding was unverified. The historical rules-v4 test missed its required minimum. See the [comparison, research boundaries and release gates](docs/release-notes.md). No semantic model, LLM or remote inference participates in this build.

## Project documentation

[Eight-stage challenge record](docs/release-notes.md#eight-stage-lifecycle) · [Capture provenance](docs/screenshots/README.md) · [Publication checklist](docs/release-notes.md#publication-review)

## License

[MIT License](LICENSE) © 2026 Faiz Kounain. Retain the copyright and permission notice. Third-party components retain their own terms. The educational scope describes this project's distribution and readiness decision.
