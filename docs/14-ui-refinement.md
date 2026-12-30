# INT-021J.1 · UI refinement and synthetic analytics

Local engineering review · 29 December 2026

This change builds on the [approved design](13-product-redesign.md). It retains the checker, radar artwork, lessons, safety content, methodology, reporting routes and educational limitations. The UI identifies the rules-v5 candidate. Independent acceptance remains unresolved. No private cases were opened or scored.

## Reviewer walkthrough

1. Open the checker. Use the keyboard to reach the skip link, 1930 helpline and example buttons. The compact header stays visible. Section links track scrolling and the mobile menu closes on Escape. The synthetic preview reserves its eventual height so the Safety centre stays in place when counts arrive.
2. Try a fictional example. The form stays the same height. Focus moves to the risk heading and the page scrolls to the start of the full-width result. The API supplies the summary, risk band, masked evidence, uncertainty and independent step. If there are no cues, the interface omits the evidence list. **Analyze another message** clears the input and result and returns focus to the editor.
3. In How it works, follow the two ordered paths. React submits to FastAPI, which runs masking, normalisation, contextual classification and evidence generation. React renders the response and verification guidance. Only fictional batch rows enter the separate Bronze, Silver and Gold path. The dashboard reads aggregate JSON.
4. In Analytics, choose a batch and risk band. Both sortable tables show new, repeated and total counts with a shared bar scale. Percentages describe the selected sample. The donut uses the selected counts. The batch comparison keeps every batch visible for the chosen risk band. Choose a legend entry or batch again to clear that filter. The buttons expose exact counts by accessible name. Hover or focus shows the breakdown and Escape dismisses it.
5. **Export filtered CSV** creates a local download from the current validated selection. Each row identifies the synthetic sample and both filters. The total, risk and category breakdowns describe the same records. Sum each breakdown separately. The export uses an explicit field list and includes no message text, record IDs, user submissions or pipeline database.
6. Pipeline reconciliation always covers all batches and bands. Expand each stage for its processing details. The footer links to the public GitHub repository, architecture documentation, privacy information and MIT license. All four endpoints returned HTTP 200 during review. Public documentation follows the published branch and may differ from the local candidate.

## Frozen source and data boundaries

| Item | Verified value |
| --- | --- |
| Branch | `evaluation/real-world-v1` |
| Base commit | `843b0fcc3f1ac200e4e2dd440bdf60316505738a` |
| Before SHA-256 | `82cd2c554d3574d36b81c42fdbedca3859e8ce825a2b0d513ca2804eeeb1d098` |
| After SHA-256 | `82cd2c554d3574d36b81c42fdbedca3859e8ce825a2b0d513ca2804eeeb1d098` |
| Aggregate JSON SHA-256 | `456a5b8027e90d66694c71c67303e43361a1bef4ceb879ade39df5e0a15601a1` |

The [candidate protocol](12-acceptance-preparation.md) hashes the Python sources under `scamshield` and `evaluation`. The fingerprint excludes UI files. Git checks separately confirmed unchanged API and detector sources, validation contracts, historical records, synthetic fixtures and acceptance requirements. No threshold, dependency or dataset changes were made.

| Synthetic step | Inputs | Rejected | Replayed IDs | Accepted | New templates | Repeats |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Initial demo-01 | 8 | 0 | 0 | 8 | 8 | 0 |
| Incremental demo-02 | 10 | 1 | 2 | 7 | 5 | 2 |
| Full replay of both batches | 18 | 1 | 17 | 0 | 0 | 0 |

The canonical snapshot balances 18 inputs against 1 rejected row, 2 skipped source IDs and 15 accepted records. The 15 accepted records contain 13 distinct templates and 2 later occurrences under fresh IDs. Reprocessing the fixtures reproduced the same dashboard bytes across 12 selections. The fresh database and screenshots stayed outside Git.

## Engineering checks

| Suite | Before | Final passes |
| --- | ---: | ---: |
| Python | 369 | 369 |
| Frontend | 73 | 75 |
| Chromium desktop and mobile | 42 | 50 |
| Total | 484 | 494 |

Two new unit tests check export reconciliation and field isolation. Four new browser scenarios run on both projects. They cover active navigation, sticky-header clearance, hero stability, restart, chart counts, filter toggling, keyboard tooltips, expandable stages and the downloaded CSV. Existing tests remained intact. A focused Python rerun passed 25 checks already included above. Privacy coverage includes inert markup, no supplied-link requests, transient message handling, stale result clearing, no browser persistence and identical synthetic analytics after a live check.

The first passes revealed header overlap, a delayed preview shifting an anchor, a missing resize API in the unit-test environment and selector ambiguities. The final implementation measures the header, reserves preview space and handles environments without layout observers. Browser checks cover the result caption and risk heading.

## Execution record

Codex ran locally on Windows NT 10.0.26300.0 using PowerShell, Git, Python 3.12.10, Node 24.19.0, npm 11.17.0, Vite 8.4.6, Vitest 4.1.12, Playwright 1.60.0 and Chromium 148.0.7778.96. The first worktree check was at 16:18:22 UTC on 29 December 2026. Build, test and gallery verification finished by 16:31:41 UTC. A precise backend model build, reasoning setting, metered token usage and active inference time were unavailable.

The linked worktree used the existing pinned Python environment from the first worktree. Playwright used a temporary copy of the repository configuration with only the Python executable path changed. The temporary file was removed after each run. Traces, video and automatic test screenshots stayed disabled. Separate local Chromium captures used fictional examples only. The 41-image gallery includes 1440 × 960, 768 × 1024 and 390 × 844 viewports plus full dashboard and diagram captures. Layout checks also covered 320, 360, 1024, 1041, 1100, 1280 and 1920 pixels. Physical devices, other browser engines, assistive speech output and formal WCAG conformance were outside this check.

Commands below use a worktree-local environment for reproducibility. The incremental run used the same new database and output paths outside Git for all three invocations.

```powershell
$py = '.\.venv\Scripts\python.exe'
& $py -B -c "from evaluation.study import candidate_digest; print(candidate_digest())"
& $py -m pip check
& $py -m ruff check scamshield tests evaluation
& $py -m ruff format --check scamshield tests evaluation
& $py -m pytest tests -q --tb=no
& $py -m pytest tests -q --tb=no -k "privacy or masking or rollback or replay or reconciliation"
$run = New-Item -ItemType Directory -Path (Join-Path $env:TEMP ([guid]::NewGuid().ToString()))
$db = Join-Path $run.FullName 'demo.sqlite'
$out = Join-Path $run.FullName 'demo.json'
& $py -m scamshield.pipeline.build --database $db --output $out --through demo-01
& $py -m scamshield.pipeline.build --database $db --output $out
$before = (Get-FileHash $out).Hash
& $py -m scamshield.pipeline.build --database $db --output $out
$before -eq (Get-FileHash $out).Hash
npm.cmd --prefix web run typecheck
npm.cmd --prefix web run test -- --reporter=dot
npm.cmd --prefix web run build
npm.cmd --prefix web run e2e
git diff --check
git status --short
```

## Local startup

For a fresh environment follow the [repository setup](../README.md) first. From this candidate worktree run the following commands with its dependencies installed.

```powershell
$py = '.\.venv\Scripts\python.exe'
& $py -m scamshield.pipeline.build
npm.cmd --prefix web run build
& $py -m uvicorn scamshield.api.main:app --host 127.0.0.1 --port 8000 --no-access-log
```

Open [the checker](http://127.0.0.1:8000/) or [analytics](http://127.0.0.1:8000/analytics). Use fictional messages only. No release, external publication or deployment was performed.
