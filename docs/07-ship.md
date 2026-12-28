# INT-021A | ScamShield AI v1.0.0 release preparation

**Target submission 31 December 2026.** The educational prototype runs locally from extracted source. **Publication is on hold.** The owner requires a [separate privacy remediation plan](07-privacy-remediation.md) and has kept the MIT and asset rights review pending. Keep the original review branch private. Hosted CI, review, merge, tag and release are pending. The failed detection gate blocks release under the [project instructions](../AGENTS.md), including a distributed local image.

## Publication audit · 28 December 2026

INT-020 was committed at `87ec7d4fa2159c70dc1f6d6db9ccb3295ce75c9c` on `review/int-013-014`. Initial status was clean. The sole remote, `origin`, uses the same GitHub HTTPS destination for fetch and push. Local main, origin/main, remote HEAD and default branch main all resolved to `96433bbfd074862f3bf03401c33e7f6aac0b745e`. Remote history comprised nine commits and one branch. The review branch was 11 commits ahead and zero behind. No local or remote tags were present.

**The repository is already public.** Anonymous access returned HTTP 200 for the repository. GitHub reported zero workflows, runs and releases. The proposed release page returned 404. The GitHub CLI lacked authentication, so settings, write access, merge policy, branch protection and Codex integration remain unverified. The review branch and its CI file exist locally only. Pushing that branch would immediately expose its history before PR review.

### Findings and decisions

A local scan covered 20 reachable commits, 94 distinct paths, 196 distinct blobs, commit messages and attribution. All 94 current files were included. Findings are summarized without copying personal values.

| Area | Evidence and required action |
| --- | --- |
| Git identity | Two names and two email addresses. One address outside GitHub’s noreply domain appears in author metadata across all nine public and eleven additional commits. Ordinary attribution is personal metadata, with no evidence it functions as a credential. Confirm acceptable exposure and license attribution. The current author configuration also uses a non-noreply address. For future commits, optionally choose the verified noreply address from GitHub email settings and set it with `git config --local user.email "<verified-noreply-address>"`. |
| Windows paths | Three references disclose the local profile in [prototype finalization](06-prototype-finalization.md) lines 69 and 78 and [UI refinement](06-ui-refinement.md) line 73. They are absent from public main. The owner requires remediation. Editing the current files alone leaves earlier commits readable. |
| Credentials and ownership | No confirmed API key, embedded credential, private key, employer-specific source or customer record surfaced. Reviewed patterns included cue definitions, fictional test identifiers, SVG coordinates and aggregate metrics. Confirm authorship and permission to publish. Pattern checks cannot establish ownership or rule out every secret. |
| Private data and builds | No tracked private case bundles, Codex transcripts, private evidence packs, databases, environment files, installed trees or compiled app artifacts found. Some reports mention external evidence folders. The tracked datasets are synthetic batches and aggregate study results. Keep private materials outside the repository. [.gitignore](../.gitignore) covers sampled secrets, databases, builds and private cases. Generic evidence paths can still be staged. |
| Licensing and artwork | The [MIT license](../LICENSE) dates to the initial commit. Confirm authority to retain it and rights to inline SVG icons, hero illustration and flag. The three [screenshots](screenshots) were captured locally with fictional inputs in INT-019 and passed PNG metadata checks again. Preserve applicable third-party notices. No alternate license was selected. |
| Dependencies and CI | Python manifests pin 15 runtime and six development packages. All 127 npm package entries use registry URLs and SHA-512 integrity values. The three runtime entries declare MIT. Development licenses vary. [CI](../.github/workflows/ci.yml) pins four actions, limits permissions to contents read, uploads stage outcomes only and runs no deployment. See [automation verification](08-automation.md). |

Scope covers locally reachable history and public repository metadata. Private settings, deleted objects, forks, external evidence directories and formal license or dependency vulnerability audits are outside this check.

## Draft release notes

### ScamShield AI v1.0.0 — Educational prototype

Practice evaluating suspicious messages with fictional examples. The checker highlights evidence for its risk band, explains uncertainty and suggests how to verify independently. India reporting guidance is available before submission. The dashboard explores two synthetic batches by risk and tactic, including repeated templates, empty selections and reset.

The source includes a React and TypeScript interface, FastAPI backend, contextual rules-v4, mask-v2 and normalize-v1, and the incremental SQLite Bronze–Silver–Gold pipeline. Live checks run in memory. The dashboard reads aggregate synthetic data. Use fictional text only. Masking can miss unfamiliar identifiers.

**Detection limitations.** On the [fresh synthetic evaluation](05-independent-acceptance.md), 12/20 scams and 1/20 legitimate messages received High concern. Precision was 92.31% and recall was 60%. Twenty ambiguous messages were excluded from binary scoring. The required minimum was 18 scams. Indirect and multilingual requests can be missed. A lower band never establishes safety. This small evaluation cannot estimate real-world accuracy. Production acceptance failed.

**Run from source.** Extract the source ZIP and open PowerShell in the folder containing README.md. Use Python 3.12 with the Windows launcher and Node.js 24 with npm. Package downloads may require network access. Stop on any command failure.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pip check
npm.cmd --prefix web ci --no-audit --no-fund
.\.venv\Scripts\python.exe -m scamshield.pipeline.build
npm.cmd --prefix web run build
.\.venv\Scripts\python.exe -m uvicorn scamshield.api.main:app --host 127.0.0.1 --port 8000 --no-access-log
```

Open the [checker](http://127.0.0.1:8000/) and [dashboard](http://127.0.0.1:8000/analytics). Try Bank alert, verify the independent action, then filter demo-02 by Insufficient context and reset. Stop with Ctrl+C. See the [illustrated guide and future work](../README.md), [architecture and recovery](architecture.md) and [test commands](../README.md#run-the-tests). Git diff checks apply only to Git checkouts. When copying these notes to GitHub, point repository-relative links at the tagged files.

## Proposed pull request

**Title** — Finalize the educational checker, synthetic analytics verification and CI

**Body**

- Refine contextual detection and masked explanations, add prototype disclosures and improve responsive checker and analytics interactions. Retain independent verification and India reporting guidance.
- Harden identifier masking, malformed input handling and privacy regressions. Live checks leave the synthetic snapshot unchanged.
- Verify 18 inputs, one rejection, two replayed IDs, 15 accepted records and 13 templates. The second batch adds seven records and five templates. Full replay adds zero and preserves Gold bytes.
- Document the architecture, screenshots, PowerShell setup, study findings and local release rehearsal. Add full GitHub Actions checks for main pushes, PRs targeting main and manual runs, plus weekly Python and pipeline verification.
- Local source archive at 87ec7d4 passed 299 Python, 71 frontend and 32 browser tests. Hosted CI pending. Detection remains below acceptance at 12/20 scams High. Review privacy, evidence handling and release limitations before merge.

**Optional PR comment** if the owner verifies Codex review is installed and enabled for this repository

> @codex review Please check response and log privacy, live-to-dashboard isolation, replay integrity, Actions permissions and whether any user-facing copy overstates the frozen evaluation.

## Publication sequence and checklist

These are future owner-authorized steps. Stop at any unresolved prerequisite.

- [ ] Obtain approval for the proposed publication history, complete privacy remediation and verify the candidate independently. Preserve the original local review branch.
- [ ] Complete the pending MIT, source and artwork rights review. Confirm the current public visibility is intentional and verify the two exact form field labels.
- [ ] Review the intended documentation diff and authorize a separate documentation commit if including this file. Refresh the audit for any new commits. Check that the authenticated GitHub account has access and that Actions and merge commits are allowed.
- [ ] In the separately approved publication checkout, require a clean tree, the audited publication branch and zero commits behind. Review new remote changes if the base moved.

```powershell
gh auth status
git fetch origin
git status --short --branch
git rev-list --left-right --count origin/main...HEAD
git diff --check origin/main...HEAD
git log --oneline origin/main..HEAD
```

- [ ] Only after explicit push permission, push the audited publication branch by its exact name. Never push the original review branch. On GitHub select Pull requests → New pull request, base main, compare the approved publication branch. Review Files changed, update the proposed body with the verified candidate revision and create the PR. Request authorized review.
- [ ] Open Checks → Engineering verification → verify. Alternatively run `gh pr checks --watch` from the publication branch. Require a full successful run on the latest PR revision. Confirm installation, privacy tests, replay, build and both browser projects ran. Inspect the aggregate artifact and record the run URL, SHA and conclusion. If absent, inspect Actions permissions and workflow approval. An absent or cancelled check cannot pass.
- [ ] After review and explicit merge approval, choose **Create a merge commit** to preserve ancestry. Verify the main push run in Actions against the merged SHA. Confirm main contains the reviewed commits.
- [ ] Keep release blocked while a core gate fails. Recheck the six [acceptance gates](01-understand.md#proposed-acceptance-targets) and obtain release authorization. Require the planned image and operational checks before distributed deployment.
- [ ] Once cleared, verify the exact passing main SHA and that v1.0.0 is unused. On GitHub select Releases → Draft a new release → Choose a tag → create v1.0.0 targeting that verified commit. Use the reviewed notes and inspect the source contents before authorized publication. Record the tag SHA and release URL.
- [ ] Download the published ZIP anonymously, extract into an unused folder, repeat installation, startup, synthetic walkthrough, full tests and replay. Compare results with the tagged revision. Record any differences.
- [ ] Verify both submission fields against the actual form before 31 December. Provisional candidates are the repository root and versioned release page. Derive them locally using the commands below. In a signed-out browser verify each opens the intended content without login and the source download works. If the second field requires a hosted app or evidence URL, a release page cannot fulfill it. Keep that field pending until verified.

```powershell
$repositoryUrl = (git remote get-url origin) -replace '\.git$',''
$repositoryUrl
"$repositoryUrl/releases/tag/v1.0.0"
```

## INT-021A execution evidence

A temporary `git archive` ZIP of committed HEAD extracted to 94 files without a Git checkout. Windows package and Chromium caches were available. All **402 tests passed**, with zero failures or skips. This rehearsal predates the new shipping document. Published archive verification remains pending.

| Local command group | Measured seconds | Result |
| --- | ---: | --- |
| Python environment, pip install and dependency check | 4.784 + 10.519 + 1.843 | Passed |
| Ruff check and format check | 2.348 + 1.267 | Passed, 36 files |
| pytest | 5.301 | 299 passed |
| First batch, both batches, full replay | 1.466 + 1.455 + 1.424 | 12 final selections, byte-identical replay |
| npm ci, Vitest and production build | 2.844 + 2.632 + 3.610 | 71 passed, TypeScript and Vite passed |
| Chromium install and Playwright | 0.874 + 22.635 | 16 desktop and 16 mobile-emulation tests passed with loopback Uvicorn |

The candidate SHA-256 matched the frozen record at `f820c6e72c0fdfeb2642147e7208f47e458bc0d8705f2914f0c74dbb1e5c7099`. Gold matched `c731a594bee6c115490362eb48f0cd18a45eafeea32f42660dc668aeee86feca`. Historical study data was neither loaded for scoring nor changed.

- Codex used `gpt-6.3-astra` with PowerShell, repository search, Git inspection, read-only GitHub queries, Python pattern checks, Playwright and Markdown editing. Reasoning effort and token counts unavailable. Wall time from 11:01:42 UTC to 11:06:07 UTC on 28 December 2026 was 4 min 25 s through the reporting checkpoint.
- Inspection commands included `git status`, `git branch -avv`, `git remote get-url`, `git tag --list`, `git log --all`, `git rev-list --all`, `git ls-tree -r`, `git cat-file --batch`, `git ls-files`, `git check-ignore --no-index`, `git ls-remote`, `git diff`, `rg`, `Get-Content` and inline Python. Authenticated CLI probes via `gh repo view`, `gh api` and `gh run list` exited 4. Anonymous checks used `Invoke-RestMethod`, `Invoke-WebRequest` and `curl.exe`.
- Local verification used `git archive --format=zip -o $zip HEAD`, `Expand-Archive`, the installation and test commands above and in the README, quiet pip installation, `pytest tests -q --tb=no`, pipeline `--through demo-01` followed by two full builds, and `Get-FileHash`. Playwright managed startup on port 8134. The port 8000 launch was previously verified in [INT-019](06-documentation-release-readiness.md).
- After owner feedback, Git handoff on `review/int-013-014` at `87ec7d4` includes two untracked files, `docs/07-ship.md` and `docs/07-privacy-remediation.md`. No staged changes or remote mutations.
