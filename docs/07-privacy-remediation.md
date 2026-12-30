# INT-021A | Privacy remediation plan

> **v1.1.0 reader guide.** See [current privacy practices](privacy.md) for the checker and dashboard. This historical plan records an earlier hold. The [publication decision for the previous version](07-publication-review.md) and [current release review](release-notes.md) each have their own scope.

**Owner decision — publication on hold.** The owner requested a separate remediation plan and kept the existing MIT license and publication rights review pending. This is a proposal. The original branch and historical evidence remain local.

## Exposure and trade-off

Public main already contains ordinary author contact metadata. A future noreply address can limit further exposure. Changing local Git settings cannot remove public copies. Any request to remove existing public metadata requires a separate decision.

The eleven unpublished commits include three Windows profile paths in two reports. Pushing the branch, merging it into another public branch or sharing a Git bundle containing that ancestry would disclose the paths. A later cleanup commit leaves those earlier versions accessible.

## Proposed approach requiring owner approval

Keep public main history intact and preserve the full original development history privately. A separate publication branch based on public main would carry reviewed copies of the changes. Its new commits would have different identifiers. The original eleven commits would stay outside public ancestry. If the owner requires those exact commits in the public history, keep publication paused because those objects contain the paths.

1. Confirm approval for this history arrangement and for the intended author identity. Review Git author and committer settings privately before creating any commits. Preserve required attribution.
2. Use an isolated clone of public main. Transfer only reviewed files from the intended source snapshot, excluding Git metadata, ignored files, temporary archives, evaluation inputs and private evidence. Keep the original reports and checksums intact in the private checkout.
3. In publication copies only, replace the profile paths in the prototype finalization report at lines 69 and 78 and UI refinement report at line 73 with repository-relative commands or neutral descriptions. Annotate the redactions. Preserve all measurements, failed gates and evaluation labels. Review other private folder references and mark historical commit references that are available only in the private record.
4. Compare the candidate against the original snapshot. Account for every difference. Check the frozen source digest, evaluation results and dataset checksums. Confirm source, artwork, screenshot and dependency rights before publication.
5. Audit every proposed outgoing commit, message, author, committer, path and blob. Verify no unpublished original commit is reachable from the publication tip. Confirm that the three profile paths are absent throughout the outgoing range. Inspect the release ZIP independently and run the complete engineering and replay checks from it.
6. Record the reviewed SHA and aggregate findings privately. Obtain explicit approval before pushing only that branch. Recheck the public PR diff and hosted CI against the approved revision. Stop on any unexpected ancestry, identifier or artifact.

The [shipping checklist](07-ship.md#publication-sequence-and-checklist) continues after privacy and rights clearance. Production acceptance remains blocked independently of publication review.
