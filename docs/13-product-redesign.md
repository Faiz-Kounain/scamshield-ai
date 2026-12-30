# INT-021J · ScamShield AI product redesign

**Local review candidate · 29 December 2026 · educational prototype**

Open the [checker](http://127.0.0.1:8241/) and [analytics](http://127.0.0.1:8241/analytics) with the local server running. Use the three fictional samples or another made-up example. Financial loss takes priority over analysis. The India helpline 1930 is available before submission.

## Scope and candidate identity

I started with a clean linked worktree on `evaluation/real-world-v1`. Git reported `843b0fcc3f1ac200e4e2dd440bdf60316505738a` as the branch tip with the educational v1.0.0 tag as its parent. I compared the candidate and source digest with the owner’s handoff and the [frozen protocol](12-acceptance-preparation.md). All frontend changes are local, unstaged and available for review. The published tag and public branch retain their existing commits.

| Measurement | Observed value |
| --- | --- |
| Candidate SHA-256 before and after | `82cd2c554d3574d36b81c42fdbedca3859e8ce825a2b0d513ca2804eeeb1d098` |
| Published aggregate JSON SHA-256 | `456a5b8027e90d66694c71c67303e43361a1bef4ceb879ade39df5e0a15601a1` |
| Optimised radar asset SHA-256 | `2db163c7aef8b5004abb4ecaada7a1639eb4cead76197e4bfe5664ff6a4ccb8e` |

The candidate digest covers sorted, LF-normalised Python sources in `scamshield` and `evaluation`. The UI diff and asset checksum account for the presentation work. I checked the protected source paths separately. The checker still uses the existing rule engine, masking, input handling, API contract and three band identifiers.

**Release remains blocked.** The [historical study](05-independent-acceptance.md) recorded 12/20 synthetic scams flagged and 1/20 legitimate examples flagged by rules-v4. The approved gate requires at least 18/20 scams and at most 2/20 legitimate examples flagged. Independent acceptance of rules-v5 remains unresolved. The checker exercises used public fictional UI samples and synthetic fixtures. I did not open or score any private acceptance bundle during this milestone.

The visual comparison is stored separately. The local gallery includes original PNGs from both entry points.

## What changed for a visitor

| Journey | Before | Redesign |
| --- | --- | --- |
| Find the checker | A short banner above two competing panels. Only checking and analytics had navigation entries. | A navy workspace places the headline and radar beside the white editor. The helpline appears before checking on desktop and mobile. India reporting is reachable directly from the header. |
| Understand a result | A single result section followed the form. | A focused heading names the band. The contextual explanation, uncertainty, masked cues with reasons, independent action, reviewed routes and rule version have distinct places. Editing clears the previous result. |
| Practise | Three examples in the checker. | The three examples still load into an editable field. A separate eight-topic library lets people compare a fictional request with a warning sign and a separate verification route. These lessons describe tactics. Topic-level detection performance is unverified. |
| Handle an incident | Reporting links shared the right column with the helpline. | The helpline stays in the first view. The safety centre covers money already lost, how to pause, how to find a separate channel and what to check. The reporting section distinguishes a suspected communication, financial loss and other cybercrime. Filing requires user action. |
| Interpret a chart | Filterable counts and two tables with bars. | The dashboard adds selection shares, clearer KPI hierarchy, a shared chart scale and a consolidated view of intake, rejection, replay, acceptance and repeated templates. Full-pipeline totals are labelled separately from filtered charts. |
| Evaluate the product | A short footer gave little explanation. | Methodology, a reproducibility guide, privacy and coverage FAQs, historical limitations and a task-based footer explain the prototype. |

## Reference review and design choices

The desktop and mobile reference checks used a separate browser session and public web inspection. They supplied layout ideas. The application serves its own assets and system fonts.

- [RakshaAI](https://www.rakshaai.co/) placed the check form near the headline. Its mobile header collapsed the menu, and the headline dropped from about 58 px to 36 px. The redesign keeps the task close to the headline and gives the warning and example controls room at narrow widths.
- [Fraud.net](https://www.fraud.net/) grouped technical and industry material under task-oriented navigation. Its dark presentation and distinct text weights informed the site hierarchy. The checker, safety, awareness and technical destinations stay within two existing entry points.
- [ScamAdviser](https://www.scamadviser.com/) foregrounded a direct input, separate reporting action and consumer education. The live browser reached an automated access challenge, so I used its readable public page structure. Responsive typography for that reference remains unverified.

The interface uses midnight navy, slate, mint, an original line mark, system typography and a purpose-made radar illustration. Codex generated the original illustration using the built-in image tool and converted it locally to a 103,406-byte WebP. Labels and visible numbers carry meaning alongside colour. The educational notice stays above the form, with details on the previous missed detection target, independent acceptance and limitations in the FAQ.

I retained the approved phone and reporting destinations. The [India reporting guide](01-understand.md) links to both government sources. The [National Cyber Crime Reporting Portal](https://www.cybercrime.gov.in/) accepts complaints. [Sanchar Saathi](https://www.sancharsaathi.gov.in/) accepts suspected fraud communications through Chakshu. I checked additional educational content against the [RBI fraud booklet](https://rbi.org.in/commonman/Upload/english/Content/PDFs/English%20BEAWARE.pdf) and [SEBI scam guide](https://investor.sebi.gov.in/spot-any-scam.html). Playwright inspected the link targets. I did not file a report, use a live financial service or call the helpline.

## Architecture and data boundaries

- `App` manages desktop navigation, the mobile menu, fragment focus, route selection and the footer. Home links use native sections. The existing `/analytics` entry supports reloads through FastAPI.
- `Hero`, `Helpline` and `CheckMessage` form the first screen. The existing editor keeps submission transient, offers Clear, cancels delayed requests on edit, clears on page hide and announces errors. The server performs the check. `Result` displays the supplied band, cues, uncertainty and independent step. All examples are fictional.
- `Guide` contains the interactive library, safety checklist, on-demand synthetic preview, methodology and questions. The preview fetches the checked synthetic snapshot on first view, handles failure and links to the dashboard. The app loads its own WebP, JavaScript, CSS and JSON locally. The checker uses the existing same-origin POST. Browser storage, logs, analytics and the offline data pipeline exclude message submissions.
- `Analytics` retains batch and band selections, reset, empty selection recovery, loading, failure, retry, sort cycles and accessible chart tables. Shares use the selected accepted count. Empty selections omit percentages. The offline Bronze, Silver and Gold explanation connects source-ID replay prevention and masked template grouping with published aggregates.
- `style.css` owns shared controls, navigation, editor and result styles. `product.css` covers the guide, footer and responsive states. `analytics.css` handles the dashboard, chart tables, filters and pipeline. React, FastAPI, the deterministic rules and existing dependencies supply all behaviour.

## Visual review and accessibility

I launched FastAPI locally against the compiled Vite UI. I saved the baseline before editing. Playwright Chromium captured each subsequent build with the real synthetic snapshot. All images and the clickable index are private, outside the worktree.

1. The first desktop and tablet captures showed a rectangular edge around the illustration and crowded sample controls. I softened the radar edges, aligned the panel and moved the examples after the primary action. The editor’s next Tab now reaches Analyze. The disclosure and 1930 remain in view.
2. The second review covered all bands, the educational sections, tablet charts and mobile navigation. I corrected the collapsed menu links and responsive header, tightened small-screen controls, distinguished selected lessons and improved the evidence layout. I separated the synthetic dashboard heading from the persistent disclosure.
3. I reviewed the pipeline and result states again, clarified filtered shares, added the per-stage descriptions and adjusted scroll margins. A cross-page keyboard test revealed that focusing a tall section could leave its heading above the mobile viewport. Explicit section alignment put the methodology heading at 95 CSS px on mobile and 120 px on desktop. The browser test now requires the entire heading in view.

Chromium checks covered 360 × 800, 390 × 844, 768 × 1024, 1024 × 768, 1280 × 850, 1440 × 960 and 1920 × 1080. The home workspace, analysis and dashboard fit each requested width. The primary checker action stayed in the first viewport at the tested sizes. The chart supports native column and row headers, captions, labelled sort controls, visible counts and announced filter changes. Chromium’s accessibility tree exposed the labelled text field, helpline, both tables, column and row headings and filter controls. Keyboard checks covered skip navigation, independent guidance, result focus, reporting, menu dismissal, lesson selection, disclosures, reset and sorting.

The computed-colour screen found zero below-threshold text pairs for the sampled opaque backgrounds at the seven widths using 4.5 to 1 for normal text and 3 to 1 for large text. Focus rings, text labels, alert and status regions, keyboard targets, reduced motion and 44 px primary controls were checked. The skip link expands on focus. Inline guidance links follow paragraph line height. This review used headless Chromium with desktop and touch emulation. Physical-device, speech output, cross-engine testing and a formal WCAG audit remain open.

The apparent sub-24 px controls detected by a geometric scan were inline text links and the skip link in its clipped, unfocused state. Keyboard checks verified that the skip link expands, reaches the main content and places the helpline next in the tab order. The dashboard shares use the synthetic selection as denominator. The three labels in the standard dashboard are High concern, Verify first, Insufficient context. Each category retains the new and repeat counts and the combined total.

## Engineering checks

| Suite | Reported baseline | Current pass |
| --- | ---: | ---: |
| pytest | 369 | 369 |
| Vitest | 73 | 73 |
| Chromium desktop | 17 | 21 |
| Chromium mobile | 17 | 21 |
| **Total** | **476** | **484** |

Baseline counts came from the brief. The original 34 browser checks passed separately and in the final 42-check run. Four additional scenarios ran in each project. They exercise menu focus and the lesson controls, preview outage, aggregate agreement and shares, internal navigation and help controls. Existing assertions remain intact.

- TypeScript, production build, Ruff lint and Ruff format passed. The pinned environment passed pip check. I normalised mixed line endings in the touched files to LF. Git whitespace checks passed. The final format and logic diff is limited to the requested work.
- The preview’s initial fallback fetched a snapshot during a test render without visibility detection. Three unit tests caught the extra request. The preview now waits for visibility or offers the dashboard link. Playwright also caught hidden touch targets and duplicate dashboard text. I corrected both and reran the original assertions.
- The 25 focused reruns selected by the privacy, masking, rollback, replay and reconciliation expression passed. These tests also ran in the 369-test Python suite. Chromium checks covered inert markup, supplied-link isolation, browser storage, cookies, logs, stale results, delayed response cancellation, request failures and identical synthetic JSON before and after live checks. No real reports were filed.
- On fresh synthetic storage, batch one accepted 8 and produced 8 templates. Batch two read 10, rejected 1, skipped 2 completed IDs and added 7 accepted messages, 5 templates and 2 repeats. The full sample reconciled 18 inputs with 1 rejected, 2 replays and 15 accepted, comprising 13 templates and 2 repeats. All 12 selections validated, including the empty filter combination. A complete replay added 0 records and 0 templates. The rebuilt snapshot matched the served bytes, SHA-256 `456a5b8027e90d66694c71c67303e43361a1bef4ceb879ade39df5e0a15601a1`.
- Engineering and security tests describe the educational demo. The [six formal acceptance gates](01-understand.md) still apply. The acceptance requirements cover all 40 verification steps, grounded evidence, zero guarantees, official reporting, accuracy, privacy and pipeline checks. The separate protected study remains pending. This milestone includes no independent detection measurement, production approval, deployment or publication.

## Private visual evidence

Open `index.html` in the private evidence directory to compare the baseline, passes and final views, including 119 final PNGs. Opening a thumbnail displays the original image. The evidence folder lives outside Git. All message examples in the captures come from fictional UI examples or a neutral, invented schedule reminder.

| Review view | Local PNG names relative to the evidence root |
| --- | --- |
| Original desktop and mobile | `before-1440home.png`, `before-390home.png`, `before-1440analytics.png`, `before-390analytics.png` |
| Home and dashboard | `final-W-home.png`, `final-W-full.png`, `final-W-analytics.png`, `final-W-dashboard.png` at all seven widths |
| Checker | `final-W-checker.png`, `final-W-focus.png`, `final-W-error.png`, `final-W-busy.png`, `final-W-limited.png` |
| High concern | `final-W-analysis0.png`, `final-W-result0.png`, `final-W-result0-full.png` |
| Verify first | `final-W-analysis1.png`, `final-W-result1.png`, `final-W-result1-full.png` |
| Insufficient context | `final-W-analysis2.png`, `final-W-result2.png`, `final-W-result2-full.png` |
| Awareness and safety | `final-W-awareness.png`, `final-W-lesson.png`, `final-W-safety-section.png`, `final-W-reporting-section.png` |
| Methodology and limitations | `final-W-methodology.png`, `final-W-method-link.png`, `final-W-faqs.png`, `final-W-limitations.png` |
| Dashboard states | `final-W-preview.png`, `final-W-charts.png`, `final-W-pipeline.png`, `final-W-filtered.png`, `final-W-empty.png`, `final-W-loading.png`, `final-W-outage.png` |
| Mobile menu | `final-390-menu.png`, `final-390-menu-full.png` |

Substitute 1440 or 390 for W for detailed states. Home, checker and dashboard overview captures also cover 360, 768, 1024, 1280 and 1920. The gallery covers local application states only. The three risk states use the built-in bank and parcel examples and a fictional bus departure.

## Files and reproducibility

The working directory was the local evaluation worktree. I used the existing pinned virtual environment in the first worktree. PowerShell commands below reflect the local verification workflow. The initial UI audit used Get-Content, rg, git status, git branch, git log and git worktree list. I used Node with Playwright for reference review, browser exercises, focus and layout checks and screenshots. The E2E command used a temporary copy of the existing Playwright config in web with only the Python executable path substituted. Each temporary config was removed in a finally block. With a local .venv the repository’s normal command works directly.

```powershell
git status --short --branch
git rev-parse HEAD
git worktree list --porcelain
$py=Join-Path (git worktree list --porcelain | Select-Object -First 1).Substring(9) '.venv/Scripts/python.exe'
& $py -B -c "from evaluation.study import candidate_digest;print(candidate_digest())"
& $py -B -m ruff check scamshield tests evaluation
& $py -B -m ruff format --check scamshield tests evaluation
& $py -B -m pytest tests -q --tb=no
& $py -B -m pytest tests -q --tb=no -k "privacy or masking or rollback or replay or reconciliation"
& $py -B -m pip check
npm.cmd --prefix web run typecheck
npm.cmd --prefix web run test -- --reporter=dot
npm.cmd --prefix web run build
$unique="product-"+[guid]::NewGuid().ToString("N")+".config.ts"
$path=Join-Path $PWD ("web/"+$unique)
$cfg=Get-Content -Raw web/playwright.config.ts
try {
  $config=$cfg.Replace('.\\.venv\\Scripts\\python.exe',$py.Replace('\','/'))
  [IO.File]::WriteAllText($path,$config)
  npm.cmd --prefix web run e2e -- --config $unique
  if ($LASTEXITCODE) {throw "Browser checks failed"}
} finally {
  if (Test-Path -LiteralPath $path) {Remove-Item -LiteralPath $path}
}
git diff --check
git diff --exit-code HEAD -- scamshield evaluation tests data
git diff --cached --quiet
```

The three synthetic builds used fresh database and snapshot paths under the evidence directory. The second and third calls used the same arguments. I compared the second and third digests and the existing aggregate with Get-FileHash.

```powershell
$folder=New-Item -ItemType Directory -Path (Join-Path $env:TEMP ('pipeline-'+[guid]::NewGuid().ToString('N')))
$db=Join-Path $folder.FullName 'demo.sqlite'
$out=Join-Path $folder.FullName 'demo.json'
& $py -B -m scamshield.pipeline.build --database $db --output $out --through demo-01
& $py -B -m scamshield.pipeline.build --database $db --output $out
& $py -B -m scamshield.pipeline.build --database $db --output $out
```

To reopen the prototype on this machine from the evaluation worktree, use the following loopback-only commands. The existing checked aggregate is available in build/analytics.json.

```powershell
$py=Join-Path (git worktree list --porcelain | Select-Object -First 1).Substring(9) '.venv/Scripts/python.exe'
npm.cmd --prefix web run build
& $py -B -m uvicorn scamshield.api.main:app --host 127.0.0.1 --port 8241 --no-access-log
```

Modified and added files reviewed for this milestone

- `web/src/App.tsx`
- `web/src/analytics.css`
- `web/src/components/Hero.tsx`
- `web/src/components/Icon.tsx`
- `web/src/components/Reporting.tsx`
- `web/src/components/Result.tsx`
- `web/src/pages/Analytics.tsx`
- `web/src/pages/CheckMessage.tsx`
- `web/src/style.css`
- `web/e2e/product.spec.ts`
- `web/src/pages/Guide.tsx`
- `web/src/product.css`
- `web/src/radar.webp`
- `docs/13-product-redesign.md`

## Execution record

Codex ran as an interactive coding agent on Windows 11 with Python 3.12.10, Node 24.19.0, npm 11.17.0, Playwright 1.60.0 and Chromium 148.0.7778.96. The current runtime identified its model as `gpt-6.2-sol`. Separate per-phase model IDs, configured reasoning effort, metered token use and active inference time were unavailable. The work used PowerShell, Git worktrees, source inspection, browser and web inspection, built-in image generation, local illustration encoding, React/TypeScript editing, Chromium screenshots, screenshot review and local test runners. Reference inspection and the generated illustration were confined to development. The running app uses local assets.

The final runs took 5.96 s for pytest, 1.75 s for Vitest and 21.6 s for the 42 browser checks. Execution windows overlap. Development remains local. Independent acceptance is still required before release review.

The elapsed wall interval from the first baseline at 11:23:35 UTC through the report checkpoint at 15:36:54 UTC was 4 h 13 min 19 s, including the interruption. These host timestamps measure elapsed time. Active processing time is unavailable.
