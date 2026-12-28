# INT-019 | Documentation and release readiness

**Decision on 28 December 2026** · Ready for a local educational walkthrough with fictional examples. **Public repository clearance is pending. Production release remains BLOCKED.** The clean install reproduced the application and all 402 engineering tests passed. The detector still falls six scams short of its acceptance threshold.

[README and setup](../README.md) · [Architecture](architecture.md) · [Frozen results](05-independent-acceptance-results.json) · [Release decision](05-final-strategy.md)

## Scope and baseline

The objective was to make the prototype reproducible, document the data boundaries and check what would become public. The initial working tree was clean on `review/int-013-014`. HEAD `bf163454a2c39aa859045eed5b0a9a93f2c48388` contains [INT-018B](05-ml-feasibility.md). The verified code was that commit in an isolated clone. Documentation and screenshots were prepared in the original checkout.

The candidate remains `rules-v4`, `mask-v2`, `normalize-v1`. The source digest from `evaluation.study.candidate_digest()` matched the [frozen record](05-independent-acceptance.md) in the working repository and clean install. The detector, evaluation tooling, Python tests and input data also had no Git diff from `aeec907`. No private cases were needed or rescored.

| SHA-256 scope | Verified value |
| --- | --- |
| Frozen Python candidate | `f820c6e72c0fdfeb2642147e7208f47e458bc0d8705f2914f0c74dbb1e5c7099` |
| Full Gold snapshot | `c731a594bee6c115490362eb48f0cd18a45eafeea32f42660dc668aeee86feca` |

## Challenge lifecycle evidence

The commits identify historical work. The last two stages remain open. Running tests locally does not establish automated delivery.

| Stage | Status | Evidence and remaining work |
| --- | --- | --- |
| 1. Understand | Documented | `5180648` defines the [user problem, scope and six gates](01-understand.md). |
| 2. Plan | Documented | `399c36f` records the [architecture and verification plan](02-plan.md) and [repository instructions](../AGENTS.md). [ADR 001](adr/001-fingerprint-only-silver.md) revises Silver storage. |
| 3. Build | Core prototype implemented | `42c9bd1` contracts and masking, `3d4b14f` and `7d77036` [pipeline](../scamshield/pipeline), `3813b9e` [API](../scamshield/api), `110ec28` checker and `96433bb` [dashboard](../web/src/pages/Analytics.tsx). |
| 4. Test | Engineering passed, detection failed | `95493fc` [initial study](04-test.md) and [results](04-test-results.json), `f40f471` [fresh acceptance](05-independent-acceptance.md). INT-019 repeated engineering verification only. |
| 5. Review | Completed with release blocker | `f892680` [remediation](05-review.md), `8a97129` [refinement](05-detection-refinement.md), `aeec907` [bounded candidate](05-bounded-refinement.md), `d78d010` [strategy](05-final-strategy.md), `bf16345` [hybrid no-go](05-ml-feasibility.md). |
| 6. Document | Prepared locally | `f7a539b` [prototype review](06-prototype-finalization.md), `2f1d7e9` [interface review](06-ui-refinement.md). INT-019 adds the public-facing guide, actual screenshots, architecture and this record. Changes remain uncommitted. |
| 7. Ship | **Pending and blocked** | No tested Docker release, deployment or rollback evidence. Resolve the failed gate and publication review first. Packaging, host privacy, TLS and operational checks remain pending. A loopback demonstration is the only verified delivery mode here. |
| 8. Automate | **Configured and verified locally in INT-020. Hosted execution pending.** | INT-019 verified the local suites. INT-020 added the [workflow](../.github/workflows/ci.yml) and recorded [local automation evidence](08-automation.md). A GitHub run URL and conclusion remain pending. |

## Clean installation

The [PowerShell guide](../README.md#run-locally-on-windows) was verified on Windows using Git 2.52.0.windows.1, Python 3.12.10, Node.js 24.19.0 and npm 11.17.0. A sandbox launcher probe could not see Python 3.12. The host launcher worked. A preliminary local clone took 0.940 s. A second clone in a shorter temporary path was used for the entire installation to avoid long Windows paths.

Both clones used committed files only. The verification clone started without a virtual environment, installed web modules or compiled assets. Its Python prefix pointed to the new virtual environment. Package and browser caches were available. This checks a fresh project installation, without measuring an empty-cache download or a remote clone. The clone remained Git-clean after verification.

### Commands and elapsed times

From the source root, `$target` denoted an unused temporary directory outside the project. After cloning, subsequent commands ran from that clone. Elapsed times include process startup and are rounded to milliseconds. They describe one run on this host.

| PowerShell command | Seconds | Observed outcome |
| --- | ---: | --- |
| `git clone --no-local --single-branch --branch review/int-013-014 . $target` | 0.842 | Correct branch and full HEAD, clean status |
| `py -3.12 -m venv .venv` | 7.141 | Isolated environment created |
| `.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt` | 14.195 | Pinned Python requirements installed |
| `.\.venv\Scripts\python.exe -m pip check` | 2.025 | No broken requirements |
| `npm.cmd --prefix web ci --no-audit --no-fund` | 4.657 | 100 packages installed |
| `.\.venv\Scripts\python.exe -m scamshield.pipeline.build` | 0.773 | Both demo batches built |
| `npm.cmd --prefix web run build` | 4.538 | TypeScript and Vite production build passed |
| `npm.cmd --prefix web run e2e:install` | 1.123 | Headless Chromium available |
| `.\.venv\Scripts\python.exe -m pytest tests -q --tb=short` | 7.104 | 299 passed |
| `.\.venv\Scripts\python.exe -m ruff check scamshield tests evaluation` | 1.804 | Passed |
| `.\.venv\Scripts\python.exe -m ruff format --check scamshield tests evaluation` | 1.453 | 36 files already formatted |
| `npm.cmd --prefix web run test -- --reporter=dot` | 3.839 | 71 passed in four files |
| `npm.cmd --prefix web run typecheck` | 3.176 | Passed |
| `npm.cmd --prefix web run e2e` | 24.442 | 32 passed across two viewports |
| `.\.venv\Scripts\python.exe -m scamshield.pipeline.build` | 1.094 | Full replay added zero records and templates |

**402 passed, 0 failed, 0 skipped.** The browser suite used its own loopback server on port 8134. It ran 16 Chromium tests at 1366 × 900 and 16 at 360 × 800 mobile emulation. This does not establish physical-device, cross-browser or assistive-technology coverage.

### Application smoke check

A separate local Node and Playwright session launched the built application with this command and stopped the server after checking it.

```powershell
.\.venv\Scripts\python.exe -m uvicorn scamshield.api.main:app --host 127.0.0.1 --port 8000 --no-access-log
```

| Measured activity | Seconds | Result |
| --- | ---: | --- |
| Spawn through first successful GET of `/` | 3.346 | HTTP 200 |
| Checker and Bank alert example, including captures | 0.665 | HTTP 200, `no-store`, rules-v4, High concern, two highlighted cues and independent bank contact guidance |
| Dashboard navigation, isolation, capture, empty selection and reset | 0.387 | Counts 15 / 8 / 4 / 3, empty demo-02 with Insufficient context, reset to all records. Zero off-origin browser requests across the walkthrough. |
| Separate incremental build and SQLite checks | 0.631 | All 12 selections balanced, integrity OK, no foreign-key errors, replay byte-identical |

The browser timings include UI work and captures. They are unsuitable for API latency estimates. The [checker](screenshots/checker.png), [result](screenshots/result.png) and [dashboard](screenshots/analytics.png) images came from the local compiled app. The checker was blank, the result used a built-in fictional example and the dashboard used only demo data. Visual inspection found no personal information or desktop chrome. The PNGs contained no text or EXIF metadata chunks.

### Pipeline and privacy checks

A separate temporary database processed demo-01, both batches and then both again. The first batch added eight records and eight templates. The ten-row second batch had one rejection and two replayed IDs, adding seven records and five templates. The two remaining accepted occurrences in that batch repeated existing templates.

- **Bronze and Silver** reconciled 18 inputs to 1 rejection, 2 replayed IDs and 15 accepted records. Those 15 comprise 13 new templates and 2 repeats.
- **Gold** reported 8 High concern, 4 Verify first and 3 Insufficient context. Risk and tactic totals matched each selection. A full replay counted 17 replays and one rejection, adding zero records and zero templates. The independent rebuild in [recovery instructions](architecture.md#recovery-and-compatibility) also produced identical JSON.
- **Privacy regressions passed.** [Masking](../tests/test_masking.py), [API](../tests/test_api.py), [pipeline](../tests/test_pipeline.py) and [browser](../web/e2e/check.spec.ts) checks exercise seeded identifiers, grouped codes, fixed errors, logging, storage, inert markup, network isolation and stale results. The live example left the snapshot byte-identical. Tests cover the exercised formats and paths only. No real user data was submitted.

## Acceptance remains unchanged

[INT-016B](05-independent-acceptance.md) counted only High concern as positive. Its 40 binary cases yielded 12 true positives, 8 misses, 1 false positive and 19 true negatives. The 20 ambiguous cases were excluded. Precision was **92.31%**, recall **60%**, F1 **72.73%** and accuracy **77.50%**. These small AI-generated synthetic samples cannot establish real-world performance or full evaluator independence.

| Existing criterion | Evidence | Decision |
| --- | --- | --- |
| At least 18/20 scams High and at most 2/20 legitimate High | 12/20 and 1/20 | **Failed on scams** |
| Independent action on 40/40, no guarantees and evidence for every High | 40/40, zero guarantees and 13/13 grounded results | Passed in INT-016B |
| India reporting routes | Existing disclosure and reporting journeys passed. External destinations were not opened or revalidated in INT-019. | Passed for local UI |
| Synthetic dashboard | Labels, counts, filtering, empty state and reset | Passed |
| Privacy | Zero regression failures in this run | Passed within test scope |
| Incremental processing | +7 records, +5 templates, zero additions on replay, rollback and retry tests passing | Passed |

The [development result](05-bounded-refinement.md) of 19/20 does not replace fresh acceptance. No thresholds, labels, rules or prior reports changed. The proposed hybrid could raise a weak warning only and cannot repair the High concern shortfall under its approved constraints.

## Public repository readiness audit

**Hold public visibility for owner review.** The local audit covered all 18 commits reachable from local refs, 87 distinct historical paths, 186 unique blobs and 87 tracked files at HEAD. No tags were present. The review included commit messages, author and committer identities, code, documentation, dependencies and new publication assets. It did not inspect unreachable objects, private case folders, remote-only refs, hosting settings or third-party service logs.

| Area | Finding and action |
| --- | --- |
| Personal information | Three Windows profile path references appear in [prototype finalization](06-prototype-finalization.md) (lines 69 and 78) and [UI refinement](06-ui-refinement.md) (line 73). They are present in reachable history. One Git identity uses an address outside a noreply domain. Review exposure of paths, commit attribution and the [license](../LICENSE) identity before publication. Values are intentionally omitted. A new edit alone cannot remove older copies. No history was rewritten. |
| Credentials and confidential material | No confirmed credentials, API keys, private key blocks, authenticated URLs or confidential customer records found. Matches reviewed included cue definitions, synthetic identifiers and paths. No evident employer-specific source or internal service references. Ownership and permission to publish still need author confirmation. |
| Evaluation and Codex evidence | Historical reports mention external folders and artifact names. No raw private evaluation bundle, private chat export, trace or consolidated evidence pack found in tracked history. Retain aggregate reports. Keep private inputs and execution artifacts outside the repository. |
| Local files and builds | No tracked local database, environment file, installed package tree, browser output or compiled application bundle found. The only new binary files are the three reviewed PNGs. |
| Instructions and ignore rules | [AGENTS.md](../AGENTS.md) preserves the six gates and release restrictions. [.gitignore](../.gitignore) covers sampled environment, key, SQLite, private data, evaluation, dependency, build and browser paths. A generic evidence directory is not covered. Check all new files before staging. Ignore rules cannot remove tracked content. |
| Dependency manifests | [Runtime](../requirements.txt) and [development](../requirements-dev.txt) requirements pin 15 and 6 packages respectively, including a Windows-specific requirement. Python dependency checks passed. [Frontend manifest](../web/package.json) and [lockfile](../web/package-lock.json) installed with `npm ci`. All 127 package entries, including optional targets, reference the npm registry and carry SHA-512 integrity fields. |
| Licensing and assets | MIT project license present. The three non-development npm lock entries declare MIT. Development dependencies have varied terms. Python metadata was inspected, including the separate Colorama license file. No vendored image collection or external font dependency was identified. Confirm provenance of inline SVG artwork and applicable notices before distribution. |

The audit combined filename review, credential and identifier patterns, string heuristics, dependency metadata and manual inspection. Gitleaks and TruffleHog were unavailable. No dependency vulnerability audit or formal licensing review was performed. Negative findings cannot certify the absence of secrets or establish ownership.

## INT-019 execution evidence

- **Agent and tools.** Codex. Model identifier available at final reporting was `gpt-6.2-astra`. Reasoning effort and token usage were unavailable. Used local repository search, PowerShell, Git history inspection, Python checks, Node and Playwright automation, screenshot inspection and documentation patches.
- **Elapsed time.** Wall time from 06:49:12 to 10:46:52 UTC on 28 December 2026 was 3 h 57 min 40 s, including the interval before the continuation. The documentation and checksum checks had finished by 06:58:52 UTC, 9 min 40 s after the start. Individual command timings appear above. Active compute time was unavailable.
- **Scope.** Documentation, verification and publication review only. No product changes, release actions, private evaluation runs or consolidated evidence pack.

### Additional command record

The [clean installation](#clean-installation) table lists the installation, build and test commands. The smoke command and [separate rebuild](architecture.md#recovery-and-compatibility) are recorded above. The following summarizes the remaining local checks. Temporary locations and personal values are omitted.

- Git inspection used `git status --short --branch --untracked-files=all`, `git rev-parse HEAD`, `git log --oneline --all`, `git tag --list`, `git ls-files`, `git rev-list --all`, `git ls-tree -r <commit>`, `git cat-file --batch`, `git log --all --format=...` and `git check-ignore --no-index` on sample paths.
- PowerShell used `Get-Content`, `Get-ChildItem`, `Get-Command`, `rg`, version probes, `Set-Location`, `Copy-Item` for the three captures and `Get-FileHash` for the separate rebuild comparison.
- Inline scripts used `node` for browser assertions and captures, and `.\.venv\Scripts\python.exe -B -X utf8 -` or `-B -c` for history inspection, distribution metadata, source digest, temporary incremental builds, SQLite integrity, snapshot equality, PNG metadata and local documentation checks. Command timings used a stopwatch, browser timings used a monotonic Node timer and the incremental check used Python’s performance counter.
- Scope checks used `git diff --exit-code aeec907 -- scamshield evaluation tests data`, `git diff --stat`, `git diff --check`, `git diff --cached --check` and direct checks of untracked documents. Local paths, Markdown anchors, code fences and screenshot references were checked. GitHub rendering of Mermaid diagrams was not tested.

### Working tree at handoff

| Git state | Paths |
| --- | --- |
| Modified, unstaged | `README.md` |
| New, untracked | `docs/architecture.md`, `docs/06-documentation-release-readiness.md` |
| New, untracked | `docs/screenshots/checker.png`, `docs/screenshots/result.png`, `docs/screenshots/analytics.png` |

Branch and HEAD unchanged. Nothing staged, committed, pushed, merged or deployed. Historical results, datasets and acceptance criteria are unchanged.
