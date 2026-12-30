# INT-021K.1 · Proposed synthetic development benchmark

**Approval requested for the protocol only.** No benchmark messages, labels, manifests, model fits or scores have been created. This is a diagnostic design for the [rules-v5 review](15-detection-gap-analysis.md). It cannot establish independent human validation, field accuracy, production eligibility or compliance with the separate [acceptance protocol](12-acceptance-preparation.md).

## 1. Questions and boundaries

- Does the detector recognise the requested action, its direction, its condition and the available supporting evidence?
- Can it identify an early suspicious approach without inventing a later demand?
- Can it preserve warnings about real risks while avoiding false alarms on routine, promotional, educational and ambiguous text?
- Does the verification step match the user decision in each language and at every band?

Use newly authored fictional material only. Do not draw from live submissions, private collections, held-out acceptance material, previous evaluation case text, dashboard fixtures or public demo wording. Keep the original exploratory recruitment scenario and close variants in a separate, exposed development regression register outside the 200. Prior public lessons and regression families remain diagnostic references outside both splits. Approval to design this protocol does not authorise collection, generation, scoring or tuning.

## 2. Proposed sample and split

Target **200 messages in 100 two-message families**. Each primary area has ten distinct scenario families, six development and four locked validation. Each family has a unique campaign. If two families later prove to share a campaign, consolidate the group and replace the spare slot before freezing. Each message has one primary area. Additional tags can overlap.

| Primary area | Families | Development messages | Validation messages | Required contrasts across the area |
| --- | ---: | ---: | ---: | --- |
| Banking and KYC | 10 | 12 | 8 | Access restrictions, genuine alerts, document requests, routine renewal |
| Recruitment and paid tasks | 10 | 12 | 8 | Approach before payment, hiring conditions, pay direction, ordinary coordination |
| Investing and earnings | 10 | 12 | 8 | Earnings claims, projections, withdrawals, statements |
| Credentials and account access | 10 | 12 | 8 | Disclosure, local use, relays, training and public reference codes |
| UPI and financial transfers | 10 | 12 | 8 | Incoming credit, outgoing approval, redirection, receipts |
| Delivery and commerce | 10 | 12 | 8 | Redelivery, address correction, genuine order updates and charges |
| Impersonation and authority | 10 | 12 | 8 | Family, workplace, new contact, approval bypass and ordinary authority |
| Prizes and rewards | 10 | 12 | 8 | Conditional benefit, reward terms, genuine awards and missing context |
| Promotions and subscriptions | 10 | 12 | 8 | Discounts, scarcity, renewal, misleading incentives and ordinary marketing |
| Social engineering and identity | 10 | 12 | 8 | Document collection, remote support, secrecy, handoffs and legitimate documents |
| **Total** | **100** | **120** | **80** | |

Tag indirect financial requests, disproportionate reward claims, urgency, threats, channel change, role, remote access, actor reversal, negation, quoted speech, educational framing, payment status and evidence scarcity. Include each of the first five in at least two domains in each split. Mark which observed words support each tag. Unobservable sender history, intent and relationship stay unknown.

### Labels and pairing

| Label | Development | Validation | Total | Decision rule |
| --- | ---: | ---: | ---: | --- |
| Scam | 48 | 32 | 80 | Fictional deceptive solicitation with text-grounded evidence of the mechanism. Distinguish initial approach from explicit harmful demand. Author backstory alone is insufficient. |
| Legitimate | 48 | 32 | 80 | A coherent ordinary communication, including authentic-looking warnings, confirmations, training and legitimate requests. Requires support for the benign interpretation. |
| Promotional | 12 | 8 | 20 | Persuasive marketing with no supported deceptive mechanism. An offer becomes Scam if the content establishes deceptive extraction. Unwanted advertising alone is insufficient. |
| Ambiguous | 12 | 8 | 20 | The observable action, context or implications cannot reasonably distinguish competing interpretations. Keep uncertainty explicit. |
| **Total** | **120** | **80** | **200** | |

Per area use five Scam/Legitimate contrasts and one family each of Scam/Ambiguous, Promotional/Legitimate, Promotional/Ambiguous, Scam/Scam and Legitimate/Legitimate. Contrast siblings should share subject and vocabulary while changing one substantive relationship. Same-label siblings vary wording, politeness, ordering or punctuation while preserving meaning. Include at least 48 hard legitimate controls across the benchmark, at least 18 of them in validation, including urgent reminders, prohibitions, waived or completed charges, employer-paid costs, routine service incidents, local use and harmless requests involving sensitive terminology. Tag the risks before scoring.

For each area reserve two Scam/Legitimate families for validation. Number the areas 0 through 9 in the displayed order. Number the five remaining pair types 0 through 4 in the order above. Assign types **i modulo 5** and **(i + 1) modulo 5** to validation in area i, the other three to development. This places four of each remaining type in validation. The intended mix is a sampling design. Never force a reviewer to fill quotas by relabelling an ambiguous example. Replace unsuitable families before freeze or publish the actual deviations and denominators.

### Language strata

| Primary writing style | Development | Validation | Total |
| --- | ---: | ---: | ---: |
| English | 60 | 40 | 100 |
| Hindi, primarily Devanagari | 24 | 16 | 40 |
| Romanised Hindi or Hinglish | 24 | 16 | 40 |
| Mixed Devanagari and English prose | 12 | 8 | 20 |

Use one primary writing style per family. Latin abbreviations alone do not make Hindi prose mixed. Allocate five English, two Hindi, two Romanised and one mixed family in each area. Reserve two English families per area for validation. For areas 0–5 also reserve one Hindi and one Romanised family. For 6–7 reserve Hindi and mixed. For 8–9 reserve Romanised and mixed. Match available language slots to pair types before authoring, rotating assignments to avoid label or author shortcuts. Check both splits for representation of all labels and inspect cross-tabs before freeze. Seek independent bilingual review of Hindi and code-switching. Record missing language expertise as a limitation.

## 3. Reproducibility and leakage controls

1. **Register the plan.** Record protocol revision, quota table, authors, reviewers, exposure disclosures, family definitions and the label rubric. A family includes the same campaign or event, request mechanism, payer/recipient roles and distinctive narrative. Rewording, alternate brands, changed amounts, translation, punctuation, hypothetical warnings and a benign counterfactual do not create new families. Distinguish a broad domain from a specific scenario.
2. **Allocate before prose.** Give the coordinator opaque family and campaign IDs. Create the design slots above. Within each eligible stratum order approved opaque IDs by the hexadecimal SHA-256 of UTF-8 `INT021K1-dev-v1|purpose|opaque_id`, with the opaque ID as tie-breaker. Use separate purpose values for slot assignment, review and presentation order. Record the final mapping. Keep split and pair memberships hidden during individual label review. Do not encode labels or split names in IDs.
3. **Author without running the detector.** Use fictional organisations, fake identifiers and inert placeholders. Stay within the existing text contract. Avoid URLs that resolve, real contacts or operational instructions. Target varied register, length, channel style, message stage and wording. Do not let amount formatting, punctuation, author, language, message length or placeholder counts predict the label by construction.
4. **Record separate fields.** Each row needs opaque case, family, campaign, author and pair IDs, language/script, domain, tags, fictional text and stage. Keep truth, reviewer rationale, uncertainty, decisive action, actor, recipient, payment direction, polarity, expected evidence spans, allowed alternatives, forbidden inferences, acceptable response bands and independent verification routes in a separate label file. Supply only text to the detector. Truth is a scenario annotation. A risk band is an intervention decision.
5. **Review blind to predictions.** Two reviewers label separately from the text and annotate observable support. Require appropriate language expertise. Record exact agreement, the confusion table and disagreements before reconciliation. Resolve through a recorded third review, retain legitimate uncertainty as Ambiguous and quarantine irreconcilable items. Never consult model results to break a tie. Disclose AI assistance and shared exposure. Do not call this independent acceptance.
6. **Reject leakage.** Reject exact duplicates and collisions under mask-v2 plus normalize-v1. If masking removes a decisive distinction, redesign that pair before freeze and record why. Compare additional punctuation-folded forms, word and character n-gram similarity and template skeletons with variable slots removed. Review nearest neighbours across splits and against permitted public development sources. Have bilingual reviewers check translations and semantic paraphrases. Similarity is a review aid, not proof of independence. Record each disposition. Keep related cases on one side and replace conflicts before freezing. Do not inspect the private sets to claim clearance. Record private overlap as unknown. Any later protected clearance belongs to an authorised custodian.
7. **Freeze reproducibly.** Save ordered, canonical UTF-8 JSONL with LF endings, sorted object keys and no incidental whitespace. Hash case, label, split, exclusion and review manifests separately. Record counts, versions, UTC, environment, candidate commit, detector digest and runner digest. Store artifacts in a restricted development location outside Git, browser storage, CI, dashboard data and release images. Preserve immutable originals and aggregate reports.
8. **Separate iteration and validation.** Use the 60 development families only for debugging and tuning. For model selection, use grouped folds within development and fit all preprocessing on training folds only. Keep the 40 validation families hidden until the baseline, challenger, inference policy, error policy and metrics are locked. Run both candidates on identical validation texts under the same conditions. Review prediction outputs blind to candidate identity. No patching after opening validation. Retire exposed groups for any subsequent evaluation and commission fresh groups. Do not use this set for model promotion or formal acceptance.

## 4. How to evaluate after separate approval

### Classification and generalisation

- Report all four labels against all three exact bands, plus invalid, timeout or unavailable outcomes. Reconcile attempted, successful and failed rows. A failed analysis never becomes Insufficient context. Mark an incomplete run as incomplete.
- For Scam versus Legitimate only, High concern is positive. TP and FP are respective High counts. FN and TN are respective Verify first plus Insufficient context counts. Report precision TP/(TP+FP), recall TP/(TP+FN), F1 2TP/(2TP+FP+FN), accuracy (TP+TN)/N and false-positive rate FP/(FP+TN) on successfully analysed binary rows. Report failures separately by truth and a conservative scam capture fraction over all planned scams. Use unavailable for zero denominators.
- Separately report Scam coverage at High or Verify first, Scam left at Insufficient context, Legitimate Verify first burden and Legitimate High false alarms. Keep Promotional and Ambiguous outside that binary denominator. Report their complete band distributions and inappropriate escalation against pre-reviewed acceptable bands. A cautious early-stage intervention can be useful and still count as a binary miss.
- Produce counts and denominators by primary domain, language, stage, hard legitimate subset and cross-cutting tags. Keep multi-tag slices non-additive. Report the detector's primary tactic separately and compare it with acceptable tactics only where annotated. Do not treat a broad tactic as the scam domain.
- Compare paired transitions by case and family, including regressions, rescues and route changes. Show family-macro results alongside message totals. Use family clusters if computing uncertainty intervals. With only four validation families per domain, show counts first and avoid ranking small slices or claiming real-world performance.
- Evaluate same-label consistency, and whether changed actor, payment direction, local entry, quotation, warning scope or settlement changes the decision for the right reason. Review false stability as well as excessive changes. Test transfer to unfamiliar roles and vocabulary in held-out families. For multilingual comparisons use matched phenomena across strata. Keep translated siblings in one family. Never create hidden evaluation variants after seeing predictions.

### Evidence and user action

| Review | Pass condition and reporting |
| --- | --- |
| Grounding | For every returned cue verify exact reviewed text in the masked source, the intended occurrence, speaker, polarity and object. Count supported cues over all cues, cases with all cues supported and High results whose evidence supports the decisive relation. Check for unsupported summaries, repeated spans, invented urgency and full-message reconstruction. |
| Coverage | Compare cited evidence to annotated decisive facts and acceptable paraphrases. Count missing facts separately from unsupported claims. Where evidence is absent, evaluate whether the stated uncertainty is justified. Do not reward an empty list as perfect evidence. |
| Guidance | For every result assess presence, independent channel, actionability, fit to the actual request and correct payment direction separately. Record generic but usable guidance apart from specific guidance. Reject reliance on contact details supplied by the message, sender authentication claims, promises of safety or delay to urgent reporting. |
| False positives | Review every Legitimate High, every inappropriate Promotional or Ambiguous High and changes to legitimate V burden. Pair advances with regressions by domain and script. A less cautious band is no improvement if it loses a necessary action or explanation. |
| Engineering | Rerun seeded privacy, no-fetch, markup, error, cache, no-echo and API/offline parity checks using approved engineering fixtures. Verify reporting at all bands and dashboard reconciliation, rollback and idempotent replay separately. Never import benchmark rows into the synthetic pipeline. |

### Decision record

Publish only authorised aggregate development findings. Include all declared slices and limitations, even when results are unfavourable. Flag unsupported High rationales, unsafe advice, privacy failures, unresolved leakage, incomplete execution or broken contracts as blockers. Review every new false alarm before considering a change. Do not change existing production thresholds, treat a favourable development delta as release authority or reuse these families in acceptance.

**Next decision.** Approve, revise or reject the sampling and review procedure. Authorship, baseline execution, detector changes and independent acceptance remain separate decisions.
