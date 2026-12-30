# INT-021E | Real-world evaluation protocol

**Planning only.** The owner collects genuine, permission-cleared messages. Collection starts empty. No model output enters labeling. This study is separate from the synthetic dashboard, development examples, frozen studies and the existing synthetic acceptance procedure. Keep v1.0.0 as the baseline. Production acceptance failed and the educational source exception applies only to the authorized prototype.

## Collect 100 unique messages

Keep the private workbook and its copies outside every Git checkout, deployment context, CI job, evidence pack and chat. Only this protocol and non-sensitive audit metadata may enter Git. Use the offline workbook in the owner's restricted collection folder. The Plan sheet counts IDs with text and a matching class and group. The Collection sheet has 100 entry rows, numbered 4 to 103. Work in a local encrypted environment. Save as XLSX, close it when idle and avoid cloud sync, online spreadsheets and clipboard history.

| Expected label | Collection group | Count |
| --- | --- | ---: |
| Scam | Banking and KYC | 10 |
| Scam | Employment | 10 |
| Scam | Investment | 10 |
| Scam | OTP and credentials | 10 |
| Scam | Payment and UPI | 10 |
| Scam | Delivery and impersonation | 10 |
| Legitimate | Legitimate | 25 |
| Promotional spam | Promotional spam | 10 |
| Ambiguous | Ambiguous | 5 |
| **Total** | **Distinct eligible records** | **100** |

Collect consecutive eligible examples from a defined period within each quota, recording broad channel and language counts privately. Use owner-received or explicitly permitted material. Do not solicit scams, contact senders, scrape restricted sources or collect third-party histories. Exclude invented, AI-written, translated, paraphrased, dashboard and previous study cases. Record gaps honestly. Never fill quotas with generated text. Seek varied campaigns and genuine urgent counterexamples. Use one primary group per row based on the main requested action. Record secondary cues in notes.

## Sanitize before entry

1. Work offline on a trusted device. Disable link previews, automatic hyperlinks, macros, external connections, cloud clipboard and automatic uploads. Never open, resolve, expand, preview, scan online or fetch submitted destinations. Never submit cases to the running checker, chat, hosted CI or an external model.
2. Remove headers, addresses, real names, signatures, handles, telephone numbers, email addresses, personal dates, employer and customer identifiers. Replace them with typed tokens such as [NAME], [PHONE] and [EMAIL]. Replace all OTPs, PINs, passwords, recovery phrases, tokens and access keys with [CODE] or [SECRET]. Replace account and card details, UPI IDs, QR contents and transaction or tracking references with [ACCOUNT], [PAYMENT_ID] or [REFERENCE]. Mask identifying amounts and balance details.
3. Replace the entire URL including encoded parameters, path, fragments and shortener with [LINK]. Retain surrounding wording about what the recipient must do. Note visible features such as shortening only if observable without opening the link. Keep original language, punctuation, urgency, threats, negations and the distinction between a warning and a request. Preserve role descriptions without identifying the sender. Never invent missing context.
4. Review redacted text and notes independently before storage. Use a plain-text editor offline. In Excel use text-formatted cells and Paste Special as values. For leading =, +, - or @ use Excel's text-entry apostrophe and check that the resulting value is literal text. Reject formulas, hyperlinks, connections and unexpected workbook content at intake. Keep a single message within one cell. Avoid CSV round trips, which can reactivate formulas. If redaction destroys the meaning, exclude the record and log only a reason code.
5. Keep original inbox content at its source. Avoid screenshots, raw exports, clipboard copies and re-identification keys. Restrict access to approved reviewers, protect any temporary copies and document a deletion date. Set a retention limit of 30 days after the study unless consent requires earlier deletion. Keep only approved aggregates thereafter. Recheck Excel recovery, backup and sync settings. If a disclosure occurs, pause collection, isolate affected files, notify the owner, revoke exposed credentials as appropriate and invalidate affected freezes.

## Field rules

| Required field | Instructions |
| --- | --- |
| message_id | Unique opaque non-personal code assigned independently of the label. Never use an account or source ID. |
| message_text | One redacted original in its received language. Preserve meaningful script and line breaks. |
| expected_label | Choose one of the four exact workbook labels before scoring. |
| scam_category | Use the appropriate scam group or the matching non-scam group in the quota table. |
| language | Use English, Hindi, Hinglish or a consistent other language name. For mixed text identify the mixture. This records coverage only. |
| source_type | Choose SMS, Messaging app, Email, Social media or Other. Omit sender and platform account details. |
| scenario_family | Reuse an opaque family code across variants of the same underlying request, script or campaign, even across languages, labels or channels. |
| labeling_notes | Brief redacted justification, independent evidence type and uncertainty. Omit personal data, links and detector predictions. |

The collector and a second reviewer independently assign labels from sanitized material before any predictions. Hide the collector's labels, categories and notes from the second reviewer. Use a language-qualified reviewer when needed. Log disagreements privately, adjudicate from existing independent evidence and record agreement counts. If independent review is unavailable, document the single-review limitation and defer claims of independent acceptance.

Use **Scam** for substantiated deception seeking a benefit, credential or harmful action. Use **Legitimate** for independently corroborated genuine communication. Use **Promotional spam** for unsolicited marketing without established deceptive intent. Use **Ambiguous** when context or evidence cannot establish intent. Sender display names, pressure and spelling alone cannot settle a label. Resolve conflicts without viewing a score. Preserve genuine uncertainty even if it prevents reaching quotas.

## Validation before freezing

Only begin after owner delivery. A private custodian validates the eight exact headings, skips wholly empty rows and rejects partial rows, whitespace or invisible-only fields, duplicate IDs after trim and case folding, unsupported labels, inconsistent category pairs and embedded active content. Check the API's 2,000-code-point trimmed limit and 32 KiB encoded request size. Quarantine over-limit messages without truncation. Check for residual identifiers manually and with offline pattern review. Return only row numbers and reason codes. Require 100 eligible rows and reconcile all nine groups. Tabulate language, channel and family counts, missingness and exclusions. Excel selection lists can be bypassed by pasting.

For duplicate review only, normalize a separate copy using Unicode NFKC, case folding, standardized redaction tokens and collapsed whitespace. Preserve the original sanitized input for eventual evaluation. Compare exact normalized hashes and all pairwise sets of character trigrams using Jaccard similarity. Flag scores at or above 0.80, inspect short messages and review translated, forwarded, transliterated and semantically related variants by hand. Keep the first eligible copy of a confirmed duplicate by collection order. Replenish from permitted sources. Link near variants and common campaign families transitively. Check against prior development and demo families privately. A custodian with authorized access handles any private overlap comparison. Exclude exposed families from final acceptance.

## Reproducible split design for later use

The following is a design. No assignments exist.

1. Lock labels and family links first. Normalize strings to NFC and LF, preserving internal wording. Sort by opaque ID. Serialize the eight fields as UTF-8 JSON Lines with sorted keys, literal Unicode, compact separators, one LF per record and no BOM. Record the canonical SHA-256 privately with version, UTC time, reviewers, exclusions and normalization policy. Hash the workbook separately for transfer integrity. Do not publish text, per-record hashes or manifests.
2. Use the connected family components as indivisible units. Aim for the following reference counts. These are planning targets only.

| Label | Development | Validation | Final acceptance |
| --- | ---: | ---: | ---: |
| Scam | 36 | 12 | 12 |
| Legitimate | 15 | 5 | 5 |
| Promotional spam | 6 | 2 | 2 |
| Ambiguous | 3 | 1 | 1 |
| **Total** | **60** | **20** | **20** |

3. Use seed INT-021E-v1. Sort components by decreasing size then ascending SHA-256 of the seed, a pipe and sorted comma-separated IDs. For each group try each partition and minimize the sum of squared differences from the table across all label cells and split totals, plus category deviations from 60/20/20 weighted 0.25. Break ties in development, validation, final order. Repeatedly apply the single group move or pair swap with greatest strictly positive improvement, resolving ties by the earlier group order and partition order. Stop when none improves the objective. Check disjointness and flag missing classes, dominant campaigns and skew by category and language. If infeasible, collect additional independent families or report the imbalance before any tuning. Family isolation takes priority.
4. Hash sorted ID-to-partition assignments and each canonical partition. Record the algorithm version, seed, actual counts and hashes in an access-controlled manifest. Retain a read-only encrypted master under the custodian's control. Never give the full master or acceptance key to developers, Codex or CI. Supply only a separately exported development subset. Use validation for deliberate candidate selection and track each look. Keep labels and notes away from the prediction interface.
5. Freeze one candidate by source digest, rule, masking and normalization versions and record the environment. The independent evaluator checks all fingerprints and family separation again, passes only sanitized text to the locked detector offline and joins labels by ID after prediction. Run final acceptance once. Any exposure during development retires the exposed families and requires a new unseen set. Correct material data errors under a new version with an audit trail.

## Future reporting

Report every risk band by all four labels and include errors and abstentions. Count High concern as positive, Scam as positive truth and Legitimate as negative truth. Both lower bands count as misses on scams. Report TP, FP, FN, TN, precision, recall, F1, accuracy, denominators and uncertainty intervals. Flag undefined ratios. Report spam and ambiguous distributions separately. Check evidence, independent actions, privacy and safety language. Suppress small identifying breakdowns.

This 20-message final subset is exploratory. The formal gate still requires an independent 20 scams and 20 legitimate cases, at least 18 scams High and at most two legitimate High, plus every other [approved gate](01-understand.md#proposed-acceptance-targets). The [synthetic study](05-independent-acceptance.md) remains historical. Collection quotas, small subgroups, uncertain intent, single-owner sourcing, language mix, correlated templates and redaction limit generalization. No language or field accuracy claim follows from recording these examples.

## INT-021E execution

On 28 December 2026, Codex used the assigned model gpt-6.2-sol. Reasoning effort and token usage were unavailable. From 12:22:22 to 12:28:05 UTC the elapsed time through the verification checkpoint was 343 seconds.

PowerShell, Git, the bundled Node spreadsheet runtime and Python ZIP/XML inspection created and checked the workbook. Git worktree add created evaluation/real-world-v1 at the verified v1.0.0 commit c4d6be3. Git status, rev-parse, diff --check, check-ignore and directory-root probes checked separation. Windows access controls limited ordinary file access to the owner. A profile-level Git checkout ruled out the initial directory, so the collection lives outside the user profile and all worktrees.

The private collection folder contains ScamShield-collection.xlsx and READ-FIRST.md. Its Plan sheet reconciled 100 required, zero entered and 100 outstanding. The eight input columns contained 800 empty text-formatted cells, three selection lists and zero input formulas. The scope covered collection design and template structure. Engineering tests and dataset processing were outside this stage.

At handoff, .gitignore is modified and docs/09-real-world-evaluation.md is new and unstaged. The original review checkout is clean. All application and historical study files match the release.
