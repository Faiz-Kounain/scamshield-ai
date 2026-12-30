# v1.1.0 · Educational prototype

**Local preparation only.** The owner selected frozen rules-v6 at `2bf0527` for documentation and review. Final publication authorization is pending. The previous v1.0.0 educational source approval applied to rules-v4. There is no authorization here for a hosted checker, production use, commercial deployment or a runtime image.

[README and installation](../README.md) · [API](api.md) · [Privacy](privacy.md) · [Architecture](architecture.md)

## Changes since v1.0.0

The [approved design](13-product-redesign.md) and [analytics refinement](14-ui-refinement.md) first documented the rules-v5 interface. The current [screenshots](screenshots/README.md) supersede those layout descriptions for local demonstration.

- The checker now keeps the editor, decision, summary and independent action together. Keyboard focus follows the band and returns to the editor on restart. The desktop and mobile layouts share the same evidence, educational disclaimer and reporting options.
- The scam library, safety centre and architecture walkthrough explain how to interpret each result. The footer names the detector candidate. The version number in this document identifies the proposed source bundle.
- Rules-v6 connects nearby actors, requests, recipients and conditions. Context-sensitive cues can preserve masked spelling. A warning against an action may resemble a request. Short excerpts can omit the words that change the meaning.
- Dashboard selections support chart interaction, sorting and aggregate CSV. Expand Bronze, Silver and Gold to inspect global totals. Generate fresh analytics for v6. Keep older databases and historical reports separate.

## Evaluation record

The outcome in this table is **High concern among messages labelled as scams**. Both lower bands count as misses. Legitimate controls use a separate denominator. Promotional and ambiguous items are excluded from both columns.

| Study | Scam High | Legitimate High | Interpretation |
| --- | ---: | ---: | --- |
| [Historical independent synthetic acceptance, v4](05-independent-acceptance.md) | 12/20 | 1/20 | Failed the required scam minimum. Keep the original result and decision. |
| [Shared development set, v5](17-rules-v6-development.md) | 4/48 | 0/48 | Baseline using the same 120 fictional messages as v6. |
| Shared development set, v6 | 41/48 | 0/48 | Seven misses. The wording and labels informed development. |
| Reserved synthetic comparison, v5 | 7/32 | 0/32 | Earlier aggregate comparison on 80 reserved messages. |
| Reserved synthetic comparison, v6 | 9/32 | 0/32 | Two additional High results. Twenty-three scams fell below High. |

The development set also contained 12 promotions and 12 ambiguous messages. Neither detector assigned High to either group there. In the reserved comparison the material was AI-authored, the access history was incomplete and independent blinding was unverified. These are prior reported aggregates. The documentation review did not reopen the underlying cases. Related scenarios and small samples limit generalization. A zero count on one group does not establish a zero false-alarm rate in use.

The [six original gates](01-understand.md#proposed-acceptance-targets) still apply. Freeze independent families before tuning. Require at least 18/20 scams and at most 2/20 legitimate messages in High concern, independent steps on 40/40, grounded High results and no safety guarantees. Keep the reporting walkthrough, dashboard checks, privacy checks and transactional replay criteria. No independent rules-v6 acceptance pass has been established. Engineering test counts cannot substitute for those evaluations.

## Research boundary

An isolated multilingual E5-small similarity experiment found additional fictional threats and also escalated legitimate warnings. Similar wording could obscure who was being asked to act. A separate quantized Qwen study stopped during runtime preparation when Windows Application Control blocked execution. It produced no inference measurements. Neither experiment participates in the checker or synthetic pipeline. No semantic weights, model binaries, API keys or inference services are needed.

## Eight-stage lifecycle

The numbered documents record what was known at each milestone. Their dates, commit references, results and earlier owner decisions retain their original scope. Use the [current instructions](../README.md#run-locally-on-windows) for this candidate.

| Stage | Evidence and current status |
| --- | --- |
| 1. Understand | [User decisions and six gates](01-understand.md). Original targets retained. |
| 2. Plan | [Design proposal](02-plan.md). [ADR 001](adr/001-fingerprint-only-silver.md) records the storage decision. |
| 3. Build | [Checker](../web/src/pages/CheckMessage.tsx), [shared detector](../scamshield/core/detection.py), [dashboard](../web/src/pages/Analytics.tsx) and [batch build](../scamshield/pipeline/build.py). |
| 4. Test | [Initial test evidence](04-test.md) and [v6 development verification](17-rules-v6-development.md). The 563 reported engineering checks preceded the inline correction. Its separate focused check covered 58 frontend tests and eight browser checks including captures. Counts overlap. |
| 5. Review | [Original review](05-review.md) and [acceptance decision](05-independent-acceptance.md). Detection acceptance remains blocked. |
| 6. Document | [Earlier readiness record](06-documentation-release-readiness.md), [UI refinements](14-ui-refinement.md) and [current captures](screenshots/README.md). |
| 7. Ship | [Historical publication review](07-publication-review.md). Preparation authorized for this version. Distribution awaits final review. |
| 8. Automate | [Workflow](../.github/workflows/ci.yml) and [historical local checks](08-automation.md). Require a successful full hosted run for the exact proposed revision. |

## Documentation verification

For this review, an isolated copy of the approved application, lockfiles and demo fixtures used the existing pinned dependencies. The production UI build passed TypeScript and Vite. Both batches produced 12 selections and replay added zero records with identical snapshot bytes. A loopback Chromium walkthrough checked the sample result against the API example, validation errors, no-store header, dashboard isolation, empty selection, reset and CSV. These focused checks did not include a fresh dependency download, full suite, hosted CI or acceptance rerun.

The footer opens project documentation on the public main branch. Until that revision matches the candidate, prefer the files bundled with this checkout. Verify those destinations and reporting routes during the release review.

## Publication review

1. Prepare only reviewed educational source and fictional dashboard fixtures. Work from an audited base and allowlist files. Review every outgoing commit, attribution, path, blob and the extracted archive. Exclude experimental extensions and workflows, model files, runtime binaries, private data, individual predictions, credentials, absolute machine paths, generated databases, build trees and diagnostic artifacts.
2. Keep historical evidence intact. Review historical documents for publication separately. Check the [MIT notice](../LICENSE), third-party terms, rights for the radar artwork and six new screenshots, and the public footer links against the proposed revision.
3. Repeat the [installation and verification steps](../README.md#run-the-tests) on an isolated clean extraction. Test restart, privacy, desktop and mobile keyboard access, links, dashboard filters, CSV and replay. Review hosted verification, the final source hash and owner authorization before distribution.
4. Demonstrate from a local machine with fictional examples. Explain a warning and a limitation, then show why a live check leaves the dashboard counts unchanged. Retain the previous approved release as fallback.
