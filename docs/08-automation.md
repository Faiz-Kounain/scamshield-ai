# INT-020 | Automation and continuous integration

**Lifecycle stage · Automate.** The engineering workflow passed local configuration checks and all 402 application tests passed in an isolated Windows checkout. **GitHub-hosted execution is pending.** INT-019 was committed at `e557bdbd37613146038e32ac0f9d029a56945d30` on `review/int-013-014`. The working tree was clean before implementation.

## When verification runs

| Trigger | Checks | Purpose |
| --- | --- | --- |
| Push to main or pull request targeting main | Full | Check the integrated branch or proposed merge. Newer pushes cancel obsolete runs for the same event and ref. |
| Manual dispatch | Full | Run on demand once the workflow is present on the default branch and Actions is enabled. |
| Monday at 04:17 UTC | Python environment, Ruff, Python tests and synthetic pipeline | Exercise installation and data integrity on the default branch during quiet weeks. Frontend and browser steps show as skipped. |

One Windows 2025 runner uses a single checkout, virtual environment, frontend build and snapshot. A 20-minute timeout bounds each job. The weekly run avoids installing Node dependencies and Chromium. Windows runner time and artifact storage can consume the repository’s Actions allowance. Check account limits before enabling. Scheduled runs depend on GitHub scheduling and can be delayed. No hosted cost or runtime was measured.

The workflow grants read-only repository contents access and disables persisted checkout credentials. Official actions are pinned by full commit. Setup actions cache downloaded packages using the Python manifests and npm lockfile. Each run installs into a new environment. Use approved synthetic inputs only. Private evaluations stay outside CI. The only uploaded file contains six stage outcomes, retained for three days. Screenshots, traces, videos, databases, logs and test directories are excluded from uploads. The workflow has no deployment job.

## Run and interpret the checks

Follow the [Windows installation instructions](../README.md#run-locally-on-windows) in a fresh checkout. The [local test commands](../README.md#run-the-tests) cover backend, privacy, frontend, build and browser checks. For the same incremental sequence as CI, start with unused default build paths and run these commands before the browser suite.

```powershell
.\.venv\Scripts\python.exe -m scamshield.pipeline.build --through demo-01
.\.venv\Scripts\python.exe -m scamshield.pipeline.build
$digest = (Get-FileHash build/analytics.json).Hash
.\.venv\Scripts\python.exe -m scamshield.pipeline.build
if ((Get-FileHash build/analytics.json).Hash -ne $digest) { throw 'Gold changed on replay' }
```

The frontend build includes TypeScript checking. Playwright starts its own FastAPI process on loopback port 8134 with access logging disabled and checks the checker and dashboard at desktop and mobile-emulation sizes. The Python suite covers masked output, invalid inputs, incremental counts, deduplication, rollback and recovery. Browser coverage includes all Gold cells, empty selections, reset, network isolation and snapshot equality across live analysis.

Open the first failed step for its exit status and test output. The summary records completed and skipped stages. An install failure can leave all downstream tests skipped. Cancellation interrupts a run and can prevent report upload. A full green run establishes engineering behavior on that runner. Detection acceptance requires separate evidence.

## Local execution record

Commands ran on Windows in a temporary clean clone of the committed application. The proposed YAML was validated in the working checkout. Package and browser caches were available. Durations below are measured command wall times.

| Command or stage | Seconds | Outcome |
| --- | ---: | --- |
| `py -3.12 -m venv .venv` | 7.864 | Created |
| Virtual environment Python, `-m pip install --disable-pip-version-check -q -r requirements-dev.txt` and `-m pip check` | 12.539 + 1.925 | Installed, dependencies consistent |
| `-m ruff check scamshield tests evaluation` and `-m ruff format --check scamshield tests evaluation` | 1.515 + 1.315 | Passed, 36 formatted files |
| `-m pytest tests -q --tb=no` | 7.671 | 299 passed including privacy and masking |
| Pipeline commands above | 1.724 + 1.592 + 0.620 | First batch, incremental build and full replay passed |
| `npm.cmd --prefix web ci --no-audit --no-fund` | 6.832 | 100 packages installed |
| `npm.cmd --prefix web run test -- --reporter=dot` | 4.088 | 71 passed |
| `npm.cmd --prefix web run build` | 6.763 | TypeScript and production build passed |
| `npm.cmd --prefix web run e2e:install` | 1.596 | Chromium headless shell available |
| `npm.cmd --prefix web run e2e` | 25.833 | 16 desktop and 16 mobile-emulation tests passed |

**Reconciliation.** The first eight rows added eight records and eight templates. The ten-row second batch had one rejection and two replayed IDs. It added seven records and five templates. Gold reconciled 15 accepted records, 13 unique templates and two repeats across 12 selections. Full replay counted 17 replayed rows and one rejection, adding zero records and templates. Snapshot SHA-256 was `c731a594bee6c115490362eb48f0cd18a45eafeea32f42660dc668aeee86feca` before and after replay.

**Workflow verification.** Actionlint 1.7.7 accepted `.github/workflows/ci.yml` with exit code zero. The initial inline release checksum comparison failed. Reading the official checksum file from disk verified the downloaded archive before execution. Read-only HTTP requests confirmed the four pinned action manifests. A local YAML parser and PowerShell parser accepted the workflow and its shell blocks. Running the summary step with success, failure and skipped outcomes produced exactly six result rows each. Hosted cache behavior, dispatch, scheduling, cancellation, artifact transfer and runner availability await a GitHub run.

**Release decision.** The candidate digest matched `f820c6e72c0fdfeb2642147e7208f47e458bc0d8705f2914f0c74dbb1e5c7099`. Versions remain rules-v4, mask-v2 and normalize-v1. The frozen fresh evaluation found 12/20 scams High against the minimum of 18, with 60% recall and 92.31% precision. Production release remains **BLOCKED**. [Historical evaluation](05-independent-acceptance.md)

## Codex evidence and handoff

- INT-020 used the session-provided model `gpt-6.2-astra` for repository inspection, workflow authoring and local verification. There was no separate model-selection decision. Reasoning effort and token usage were unavailable.
- Elapsed time from the initial clock check at 10:52:46 UTC to the reporting checkpoint at 10:56:47 UTC on 28 December 2026 was 4 min 1 s.
- Additional commands included `git status --short --branch --untracked-files=all`, `git rev-parse HEAD`, `git log --oneline --all`, `git show -1 --stat`, `git clone --no-local --single-branch`, `rg`, `Get-Content`, `Get-FileHash`, the Python candidate digest, `Invoke-WebRequest`, `actionlint.exe .github/workflows/ci.yml`, Node YAML parsing, PowerShell syntax and summary checks, and Git whitespace checks.
- Final working tree on `review/int-013-014` has two modified files, `README.md` and `docs/06-documentation-release-readiness.md`, and two new files, `.github/workflows/ci.yml` and `docs/08-automation.md`. All four are unstaged. HEAD remains the INT-019 commit.
- When publication is authorized, review the workflow in a pull request targeting main. Record the first hosted run URL, head SHA, test outcomes, duration and artifact contents. After the workflow reaches the default branch, verify manual dispatch and the first scheduled run. Keep the Ship decision tied to the existing release gates.
