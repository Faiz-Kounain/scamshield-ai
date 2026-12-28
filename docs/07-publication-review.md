# INT-021B | Publication remediation and rights review

**Owner decision recorded in INT-021C.** The owner accepts retained Git attribution and confirms authority to publish the source, synthetic fixtures, branding, illustrations and screenshots under applicable terms including the existing MIT license. The owner authorized a source-only educational prototype and the sanitized branch push and PR. Final merge and release approval awaits hosted verification and review. Production acceptance failed. This decision supersedes the pending approvals in the [shipping checklist](07-ship.md) and [privacy plan](07-privacy-remediation.md).

## History and audit

| Scope | Verified revision |
| --- | --- |
| Existing public main, checked with git ls-remote | `96433bbfd074862f3bf03401c33e7f6aac0b745e` |
| Tested publication/v1-educational | `2383db7687fd2ce1a69fb0ddf7b67b482dc5d52f` |

A separate linked worktree holds twelve reconstructed commits in the original order above the nine public commits. Author names, email addresses, author dates and full messages matched pair by pair. New committer timestamps and ancestry give distinct IDs. The local Git metadata directory holds a private one-to-one mapping outside tracked files. Historical references to original development commits in earlier reports describe the private development record. Their hashes may not resolve in a public clone.

Every paired tree matched except the expected publication copies of [prototype finalization](06-prototype-finalization.md) and [UI refinement](06-ui-refinement.md) from their introduction onward. Three PowerShell location lines now use the repository root and mark the redaction. All evaluation reports, results, fixtures, application code and thresholds are identical to the original tip. Private case bundles and Codex records stayed in place. No original unpublished commit is an ancestor of the candidate.

The candidate audit traversed 21 commits, 96 distinct paths and 198 distinct blobs. It checked messages, attribution, file types, secret patterns, profile identifiers and paths, synthetic identifiers, private records and screenshot metadata. No matching profile path, confirmed secret, private case bundle, local database, environment file or session log surfaced. Reviewed hits included fictional test addresses, SVG coordinates, metrics and cue definitions. Some historical reports mention external evidence folder names. The non-noreply author address already appears in public main and remains in the reconstructed history. The owner accepted this attribution. Pattern checks cannot establish ownership or exclude every possible secret.

The linked worktree shares the original Git object store. Keep the original branch, mapping and repository metadata private. Never upload the working directory, all refs or a mirror. After separate authorization, publish only a freshly verified candidate ref. Before publication, review any subsequent documentation commit and repeat the ancestry and blob checks.

## Rights inventory

| Material | Evidence and third-party notices |
| --- | --- |
| App, tests and documentation | Git records a solo project developed with Codex assistance. Earlier reports document code and UI generation and review. Individual lines cannot reliably be assigned to human or model authorship. Owner confirmed publication rights for project source. |
| Identity, shield, icons and flag | [App](../web/src/App.tsx), [hero](../web/src/components/Hero.tsx) and [icons](../web/src/components/Icon.tsx) define inline vectors. The latter two originated in the public checker commit and were refined during Codex-assisted UI work. No imported icon pack or external image reference was identified. In-repository implementation alone cannot establish originality. Owner confirmed rights to branding and illustrations. No brand clearance is claimed. |
| Screenshots | INT-019 records three Playwright captures of this app with fictional or aggregate content. These are application captures made through Codex automation. PNG metadata checks passed. Owner confirmed screenshot rights. |
| Data | [Demo inventory](../data/synthetic/README.md) documents invented IDs and timestamps and two project fixture batches introduced in the foundation commit. Historical studies describe AI-assisted synthetic evaluation. Only aggregate study reports and engineering examples belong in the source distribution. Owner confirmed fixture rights. |
| Fonts | CSS uses Segoe UI, system-ui and sans-serif fallbacks. The source ships no font files. Keep fonts system-provided. |
| Project license | The initial commit includes [MIT](../LICENSE). Preserve its copyright and permission notice. The owner confirmed distribution authority under MIT and applicable asset terms. |
| External packages | React, React DOM and scheduler have installed MIT license files. The 15 Python runtime packages have installed license files, including MIT, BSD, Apache-2.0 and PSF terms. Colorama supplies a separate license file. Preserve package-specific notices, conditions and disclaimers for redistributed components, including applicable Apache NOTICE material. Review bundled browser, frontend and development components separately if distributing binaries. The tested source ZIP contains manifests and locks and installs packages locally. |

## Educational distribution decision

The [repository instructions](../AGENTS.md) record the narrow exception for v1.0.0 educational source distribution. Use fictional examples and loopback setup. The six production gates still apply to deployment and runtime images.

[Fresh evaluation](05-independent-acceptance.md) recorded 12/20 scams High against a minimum of 18, with 1/20 legitimate High, 60% recall and 92.31% precision. The small synthetic study cannot estimate field accuracy. No scoring rerun occurred.

### Confirmed submission fields

- **GitHub Repository Link** (required) — use the public repository root after confirming it serves the reviewed revision. Public main currently predates these changes.
- **Live Project URL / Runnable Release Link** (required) — use the public versioned GitHub release page ending in `/releases/tag/v1.0.0` once authorized and published. Check both links signed out and repeat setup from the downloaded ZIP. Hosted CI and the published download remain unverified.

## Local verification and execution evidence

A temporary source ZIP from the candidate contained 96 files. Windows package and browser caches were available. The [installation guide](../README.md#run-locally-on-windows) and [test commands](../README.md#run-the-tests) apply. All **402 engineering tests passed**, zero failures or skips.

| Verification | Measured command seconds | Outcome |
| --- | --- | --- |
| venv, pip install, pip check | 4.812 + 9.858 + 0.708 | Passed |
| Ruff lint and format check | 1.516 + 1.376 | Passed, 36 formatted files |
| pytest including masking, privacy and pipeline recovery | 6.351 | 299 passed |
| First batch, incremental, replay | 2.381 + 0.795 + 2.352 | Exact counts and identical Gold bytes |
| npm ci, Vitest | 3.092 + 2.737 | 71 passed |
| TypeScript and production build | 3.646 | Passed |
| Chromium installation and Playwright | 0.848 + 17.921 | 16 desktop and 16 mobile-emulation tests passed, including live isolation |

The second batch added seven records and five templates. The combined 18 inputs reconciled to one rejection, two replayed IDs and 15 accepted records with 13 templates and two repeat occurrences. Gold contained 12 selections. Full replay counted 17 replays and one rejection with zero additions.

- Frozen rules-v4, mask-v2 and normalize-v1 source SHA-256 matched `f820c6e72c0fdfeb2642147e7208f47e458bc0d8705f2914f0c74dbb1e5c7099`.
- Gold SHA-256 matched `c731a594bee6c115490362eb48f0cd18a45eafeea32f42660dc668aeee86feca`.
- Local documentation paths and heading anchors passed. Git whitespace checks passed. External URLs and hosted rendering were outside this check.
- Codex model `gpt-6.3-astra`. Reasoning effort and token usage unavailable. Elapsed time from 11:33:21 UTC on 28 December 2026 to 11:36:27 UTC was 186 seconds through the reporting checkpoint.
- Tools included PowerShell, Python, Git object inspection and local branch creation, dependency metadata review, npm and browser automation. Commands included git ls-remote, rev-list, ls-tree, cat-file, read-tree with a temporary index, hash-object, update-index, write-tree, commit-tree, worktree add, archive, diff --check, log --check and status. The pipeline ran with --through demo-01 and twice in full. No remote write occurred.
- Original checkout clean on review/int-013-014. Candidate worktree on publication/v1-educational has this report as its only untracked file. The test ZIP and audited commit predate this report.
