# INT-018 | Educational prototype finalization

**Ready for a presenter-led, local demonstration using fictional inputs. Production acceptance remains FAILED.** Neither public deployment nor distribution of a release image is approved. The [final strategy](05-final-strategy.md) and [acceptance requirements](01-understand.md#proposed-acceptance-targets) remain in force.

| Assessment | Decision | Basis |
| --- | --- | --- |
| Educational prototype | Ready | Visible limits before entry, uncertainty on all three bands, accessible reporting and synthetic-only dashboard |
| Engineering | Pass | 398 tests passed, no failures or skips, build and static checks passed |
| Privacy | Pass on tested paths | Masking, storage, logs, network and analytics regressions passed with fictional inputs |
| Production detection | **Failed** | 12/20 scams flagged High concern against a minimum of 18/20 |

[INT-016B](05-independent-acceptance.md) remains authoritative. Recall was **60%**, precision **92.31%** and one of 20 legitimate messages received High concern. Seven of eight missed scams received Insufficient context. The small AI-authored synthetic set cannot establish real-world accuracy. No acceptance cases were rescored or used for tuning.

## Changes and interface review

The checker displays this note before the editor and includes it in the field’s accessible description alongside the existing privacy prompt, counter and validation errors.

> **Educational prototype**
>
> Use fictional examples only. This checker can miss scams or flag legitimate messages by mistake. Always verify independently before acting.

The initial notice uses the existing teal palette and information icon. It remains present during errors. The focused result heading now describes the sender uncertainty and limits of the result. High concern warns that evidence does not prove fraud. Verify first and Insufficient context explicitly caution against assuming safety. Masked cues, explanations and independent actions remain visible where applicable.

Analytics now uses the exact three band names on the cards, matching the filter and chart. The previous “Lower concern” caption could imply reassurance. The synthetic demo label remains visible through loading, empty selections, error and retry. The subtitle excludes live checks and explains that no band establishes safety.

A separate local walkthrough caught a navigation issue after the first 396 checks passed. Following India reporting from Analytics loaded the checker before its fragment target existed. On a 360 × 800 viewport the heading remained below the screen. The reporting component now focuses the heading when the page opens at `/#reporting`. Reporting destinations and advice are unchanged.

- Chromium checks exercised 1366 × 900 desktop and 360 × 800 mobile emulation. The notice and 1930 were in view before entry. Tests covered keyboard input, result focus, descriptions for all three bands, validation, stale responses, retry, clearing, navigation, both reporting links and the dashboard’s filters, sorting, empty state and reset.
- I inspected the blank checker and synthetic dashboard at desktop and mobile sizes. Additional measurements at 320, 768 and 900 pixels found no page-level horizontal overflow. The layout kept the existing typography, spacing and colours. Screen-reader speech, physical devices, other engines and a full accessibility audit remain unverified. No reports were filed and no external reporting services were contacted.

## Verification and integrity

| Suite | Baseline passed | Final passed | Final failures / skips |
| --- | ---: | ---: | ---: |
| pytest | 299 | 299 | 0 / 0 |
| Vitest | 70 | 71 | 0 / 0 |
| Playwright desktop | 12 | 14 | 0 / 0 |
| Playwright mobile emulation | 12 | 14 | 0 / 0 |
| **Total** | **393** | **398** | **0 / 0** |

One new unit test and two browser scenarios run on both layouts account for the increase. Existing checks were extended for result descriptions, error states and dashboard labels. Ruff lint and format checks (36 Python files), TypeScript, production Vite build and Git whitespace checks passed. Git reported LF to CRLF conversion warnings for two test files. No checks were removed or weakened.

**Frozen source.** The clean starting branch was `review/int-013-014` at `d78d01079d8659dea2d674397b25c4062ea683b0`, the committed INT-017 decision. Before and after changes, `evaluation.study.candidate_digest()` matched the [INT-016B Python source SHA-256](05-independent-acceptance-results.json) over `scamshield` and `evaluation`.

```text
f820c6e72c0fdfeb2642147e7208f47e458bc0d8705f2914f0c74dbb1e5c7099
```

Versions remain `rules-v4`, `mask-v2` and `normalize-v1`. No changes to Python, thresholds, dependencies, historical data or evaluation artifacts.

**Privacy.** The existing tests exercised blank, invisible, malformed and oversized input, sanitized errors, no-store, grouped OTP masking, identifier variants, reviewed evidence and independent guidance. Seeded tests found no raw canary in checked logs or stored outputs. Browser checks found no submitted-link fetch, markup execution or persistence in the tested storage surfaces. Reload cleared the editor and results. Live analysis left the analytics response byte-identical. These local checks cannot guarantee masking of every identifier or cover third-party infrastructure.

**Pipeline.** A temporary SQLite build processed demo-01, added demo-02 and replayed both. A separate clean CLI build matched the existing dashboard snapshot. The table counts each input once on first ingestion.

| Scope | Read | Rejected | Replayed IDs | Added records | New templates | Repeats added |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| demo-01 | 8 | 0 | 0 | 8 | 8 | 0 |
| demo-02 | 10 | 1 | 2 | 7 | 5 | 2 |
| Combined | 18 | 1 | 2 | 15 | 13 | 2 |
| Full replay | 18 | 1 | 17 | 0 | 0 | 0 |

Bronze intake reconciled to 15 Silver records. Gold had 8 High concern, 4 Verify first and 3 Insufficient context. Both chart totals reconciled across all 12 selections. SQLite integrity, foreign keys, rollback and retry checks passed. Replay preserved Gold bytes and the historical SHA-256 `c731a594bee6c115490362eb48f0cd18a45eafeea32f42660dc668aeee86feca`. The snapshot’s production mode identifies the classifier used on synthetic fixtures. Release remains blocked.

## Local PowerShell walkthrough

The verified environment used Python 3.12.10, Node 24.19.0 and npm 11.17.0. For a fresh checkout only, install the locked dependencies with the Python launcher and Node available. The existing workspace already had these dependencies.

```powershell
Set-Location -LiteralPath '.'  # From the repository root (local profile path redacted)
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
npm.cmd --prefix web ci
```

For this prepared workspace, run the following commands. Stop on a failed build. FastAPI serves both the compiled interface and API.

```powershell
Set-Location -LiteralPath '.'  # From the repository root (local profile path redacted)
.\.venv\Scripts\python.exe -m scamshield.pipeline.build
npm.cmd --prefix web run build
.\.venv\Scripts\python.exe -m uvicorn scamshield.api.main:app --host 127.0.0.1 --port 8000 --no-access-log
```

Open [the checker](http://127.0.0.1:8000/) and [Analytics](http://127.0.0.1:8000/analytics). Try the built-in Bank alert, inspect the evidence and verification step, then open Analytics. Choose demo-02 and Insufficient context to see the empty state. Reset filters and follow India reporting back to the checker. Press Ctrl+C in PowerShell to stop the server. Local walkthroughs used port 8000 and the built-in fictional example. No local server was left running by these checks.

No known blockers remain for the supervised fictional demonstration. A release would require meeting the unchanged detection gate, repeating the core checks and completing the [release work](05-final-strategy.md#prioritized-closeout), including packaging and deployment safeguards.

## Execution evidence

Codex (GPT-6 family) used PowerShell, Git inspection, patch editing, Python, SQLite, npm, Playwright, local visual inspection and SHA-256 verification. Exact serving identifier, reasoning effort and token usage were unavailable. From 05:56:45 to 06:01:32 UTC on 28 December 2026, baseline through final engineering verification took 4 minutes 47 seconds, excluding report completion and final document checks.

The baseline and final verification commands were

```powershell
.\.venv\Scripts\python.exe -m pytest tests -q --tb=short
npm.cmd --prefix web run test -- --reporter=dot
npm.cmd --prefix web run typecheck
.\.venv\Scripts\python.exe -m ruff check scamshield tests evaluation
.\.venv\Scripts\python.exe -m ruff format --check scamshield tests evaluation
npm.cmd --prefix web run build
npm.cmd --prefix web run e2e
git diff --check
git diff --cached --check
```

Other commands included `git status --short --branch --untracked-files=all`, `git log -2`, `git show --stat --oneline -1`, `git rev-parse HEAD`, `git diff`, `Get-Content`, `rg`, version checks, inline Python for digest and pipeline comparisons, and `python -m scamshield.pipeline.build --database <temporary-db> --output <temporary-json>` via the virtual environment. Inline Node scripts ran Playwright against loopback Uvicorn with access logs disabled, using port 8148 for layout review and 8000 for the launch check. Browser tests used the configured port 8134. Temporary layout images contained only the blank form or synthetic dashboard.

### Git status at handoff

The branch and HEAD are unchanged. Eight modified files are unstaged, and this report is new and untracked. No commit, push, merge or deployment was performed.

```text
 M web/e2e/analytics.spec.ts
 M web/e2e/check.spec.ts
 M web/src/components/Reporting.tsx
 M web/src/components/Result.tsx
 M web/src/pages/Analytics.tsx
 M web/src/pages/CheckMessage.test.tsx
 M web/src/pages/CheckMessage.tsx
 M web/src/style.css
?? docs/06-prototype-finalization.md
```
