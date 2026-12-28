# INT-018A | Interface refinement

**Ready for a supervised educational demonstration with fictional examples. Production release remains BLOCKED.** The [INT-016B decision](05-independent-acceptance.md) stands. The frozen detector flagged 12/20 scams against a minimum of 18/20, with 60% recall and 92.31% precision on that synthetic sample. No acceptance set was rerun.

## Baseline and scope

The starting tree was clean on `review/int-013-014` at `f7a539b3ff421cb5297b5448db5119e3fe9fad7c`. That commit contains [INT-018](06-prototype-finalization.md). The [project requirements](01-understand.md) and [final strategy](05-final-strategy.md) still apply. Only frontend presentation, browser regression coverage and this report changed.

## Before and after

| Area | Observed in baseline screenshots | Final design |
| --- | --- | --- |
| Header and hero | The large light hero pushed the form down. Mobile navigation had uneven space. | A navy header, mint active underline and compact two-tone title frame the original shield, message and envelope artwork. The inline SVG now uses circuit traces. Two mobile navigation links share the row. India reporting stays directly accessible. |
| Checker | On the 390 px screen the main action required scrolling. Example buttons wrapped unevenly. | Shorter editor, inline educational notice and tighter spacing keep Analyze visible at all six tested sizes. The counter and privacy reminder stay adjacent to the field. Mobile examples use a three-column layout. |
| Result | A small risk badge was visually separate from the uncertainty text. | A tinted summary groups the focused heading, risk icon and uncertainty. Reviewed excerpts precede the verification panel. The result footer repeats the prototype designation and rules version. |
| Analytics | Four cards had similar visual weight. Separate small bars made the combined total hard to compare. | The navy total card anchors the risk breakdown. Stacked bars use one maximum row total across both filtered charts. New, Repeat and Total remain explicit table cells with column headers. Sorting, filtering, reset, empty results and retry retain their previous behavior. |
| Pipeline | Similar icons and small arrows made the processing stages hard to scan. | Distinct stage colors, icons and directional separators show the sequence horizontally or vertically. Scope stays visible as all batches and risk bands. |

Shared CSS sets the system font, navy and teal palette, neutral surfaces, card spacing, borders, shadows and control radii. Red, amber and slate distinguish the three bands with accompanying text and icons. Teal and violet distinguish new and repeated templates. Motion is restricted to control transitions and the loading indicator when reduced motion is off. No dependencies, web fonts, remote assets, tracking or external inference were added.

## Rendered checks and private evidence

I launched the built app on loopback and inspected actual Chromium captures. The first revision still placed the bottom of Analyze at 821 px in the 360 × 800 viewport. After reducing mobile hero padding and initial editor height, the bottom was at 796 px. I also widened the desktop chart tracks by fixing the widths of the three numeric columns.

| Viewport in CSS pixels | Analyze bottom in pixels | Horizontal overflow across checker, result and analytics |
| --- | ---: | --- |
| 360 × 800 | 796 | None |
| 390 × 844 | 776 | None |
| 768 × 1024 | 762 | None |
| 1024 × 768 | 694 | None |
| 1440 × 960 | 698 | None |
| 1920 × 1080 | 698 | None |

No unintended overlap or clipping was observed in the inspected views. DOM checks compared page and component widths. Playwright exercised keyboard navigation, heading focus, input descriptions, the 1930 link, reporting, loading and error states, empty filters and reset. The header, examples and main action buttons measured at least 44 CSS pixels high. Reduced motion disabled control transitions. Sampled computed text and background colors met 4.5:1 in the checked views. This was a targeted check of CSS colors, without pixel sampling of the hero gradient.

Private evidence root relative to the repository is `../scamshield-evidence/06-document/INT-018A-f7a539b/`. The `baseline` folder holds six PNGs at 390 and 1440 px. The `review` and `final` folders each hold 18 full-page PNGs. Each width uses `<width>-checker.png`, `<width>-result.png` and `<width>-analytics.png`. The result captures use only the built-in fictional Bank alert. No private evaluation cases or user submissions were captured.

| Requested evidence | Path under the private root |
| --- | --- |
| Desktop checker | `final/1440-checker.png` |
| Desktop result | `final/1440-result.png` |
| Desktop analytics | `final/1440-analytics.png` |
| Mobile checker | `final/390-checker.png` |
| Mobile analytics | `final/390-analytics.png` |

## Verification

| Suite | Baseline passed | Final passed | Final failed / skipped |
| --- | ---: | ---: | ---: |
| pytest | 299 | 299 | 0 / 0 |
| Vitest | 71 | 71 | 0 / 0 |
| Playwright desktop | 14 | 16 | 0 / 0 |
| Playwright mobile emulation | 14 | 16 | 0 / 0 |
| **Total** | **398** | **402** | **0 / 0** |

All 398 existing tests were preserved. Two additional scenarios run in both browser projects. They test first-screen visibility, touch dimensions and reduced motion, and compare actual segment widths with the displayed counts for full, filtered and empty data. Ruff lint, Ruff formatting (36 files), TypeScript, Vite production build and Git whitespace checks passed. Git emitted LF-to-CRLF notices for three files.

**Integrity.** Before and after the changes, `evaluation.study.candidate_digest()` matched the [frozen Python checksum](05-independent-acceptance-results.json) for `rules-v4`, `mask-v2` and `normalize-v1`.

```text
f820c6e72c0fdfeb2642147e7208f47e458bc0d8705f2914f0c74dbb1e5c7099
```

**Data.** In a temporary database, both batches reconciled to 18 read, one rejected, two replayed IDs, 15 accepted records, 13 distinct templates and two repeats. Batch two added seven records and five templates. Replay added zero of either. All 12 Gold selections balanced across both charts. Full totals were 8 High concern, 4 Verify first and 3 Insufficient context. SQLite integrity and foreign keys passed. Clean and replayed Gold matched the dashboard bytes and historical SHA-256 `c731a594bee6c115490362eb48f0cd18a45eafeea32f42660dc668aeee86feca`.

**Privacy and limitations.** Live checks left analytics byte-identical. Seeded regression tests passed for masking, log and storage isolation, inert markup and absence of submitted-link requests. Capture sessions reported zero third-party requests. Reporting guidance and external destinations are unchanged. Checks covered local Chromium and mobile emulation. Physical devices, other browser engines, screen-reader speech, host controls and full accessibility conformance remain unverified.

## Local PowerShell commands

Use the prepared [INT-018 environment](06-prototype-finalization.md#local-powershell-walkthrough). Stop if a build fails.

```powershell
Set-Location -LiteralPath '.'  # From the repository root (local profile path redacted)
.\.venv\Scripts\python.exe -m scamshield.pipeline.build
npm.cmd --prefix web run build
.\.venv\Scripts\python.exe -m uvicorn scamshield.api.main:app --host 127.0.0.1 --port 8000 --no-access-log
```

Open [the checker](http://127.0.0.1:8000/) or [Analytics](http://127.0.0.1:8000/analytics). Use fictional examples only. Stop the server with Ctrl+C.

## Codex evidence

Codex (GPT-6 family) used PowerShell, Git, source inspection, patch editing, Python and SQLite, npm, Playwright, local screenshot inspection and checksum verification. Exact model identifier, reasoning effort and token usage were unavailable. From 06:10:14 through 06:17:50 UTC on 28 December 2026, review, implementation and engineering verification took 7 minutes 36 seconds, excluding report completion and final file checks.

Principal commands run from the repository root included

```powershell
git status --short --branch --untracked-files=all
git log -2 --format='%H %s'
git show -1 --stat --oneline
git diff --stat
git diff --cached --stat
.\.venv\Scripts\python.exe -m pytest tests -q --tb=short
npm.cmd --prefix web run test -- --reporter=dot
npm.cmd --prefix web run typecheck
.\.venv\Scripts\python.exe -m ruff check scamshield tests evaluation
.\.venv\Scripts\python.exe -m ruff format --check scamshield tests evaluation
npm.cmd --prefix web run build
npm.cmd --prefix web run e2e
git diff --check
git diff --cached --check
git diff --exit-code HEAD -- scamshield evaluation tests data docs web/package.json web/package-lock.json
```

Additional commands included `Get-Content`, `Get-ChildItem`, `rg`, inline virtual-environment Python with `-B -c` for the digest and `-B -X utf8 -` for temporary pipeline builds and report verification. Inline Node scripts launched Playwright against local Uvicorn on port 8148 with access logs off. The automated browser suites used port 8134.

### Git status

The same branch and HEAD remain in place with ten unstaged changes and one new report. Screenshots are outside Git. Nothing was staged, committed, pushed, merged or deployed.

```text
 M web/e2e/analytics.spec.ts
 M web/e2e/check.spec.ts
 M web/src/App.tsx
 M web/src/analytics.css
 M web/src/components/Hero.tsx
 M web/src/components/Result.tsx
 M web/src/main.tsx
 M web/src/pages/Analytics.tsx
 M web/src/pages/CheckMessage.tsx
 M web/src/style.css
?? docs/06-ui-refinement.md
```
