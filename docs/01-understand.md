# ScamShield AI — Understand

**Proposal for the GeeksforGeeks × OpenAI Build with Codex Challenge** · One developer, seven days

The initial commit contains a short README describing message detection and analytics, an MIT license and a Python-oriented ignore file. There is no application, dataset or test suite yet. Architecture and technology choices are open.

## Problem and impact

Someone receives a plausible message and must decide whether to pay, reply or share information before they can confirm who sent it. A mistake can cost money or expose an account. Dismissing a genuine alert can also delay action on real fraud.

Consumers reported **$470 million in losses** to the US Federal Trade Commission in 2024 from scams that began by text. Reports included delivery problems, job offers and fake fraud alerts. These reports describe US losses and cannot establish the odds that a particular message is fraudulent. [FTC, Top text scams of 2024](https://www.ftc.gov/news-events/data-visualizations/data-spotlight/2025/04/top-text-scams-2024)

## Users and decisions

**Assumptions to validate.** These illustrative scenarios describe possible needs. No user interviews have been conducted for this assessment.

| User | Situation and pain point | Decision to support |
| --- | --- | --- |
| Student | A recruiter demands a deposit before an interview. Fear of losing the opportunity adds pressure. | Pause payment and check with the placement office. |
| Working professional | A manager apparently requests gift cards during a meeting. The deadline discourages questions. | Confirm through the company directory before buying anything. |
| Older adult | A bank alert threatens an account freeze and asks for a one-time code. The callback number looks convenient. | Keep the code private and call the number on the bank card. |
| Non-technical user | A parcel notice asks for a small fee. Inspecting the link is confusing. | Open the retailer's app and check the order directly. |

## Where common checks fall short

- Spam filters can miss changing tactics. A message reaching the inbox offers limited evidence about its origin. [FTC phishing guidance](https://consumer.ftc.gov/articles/how-recognize-avoid-phishing-scams)
- A URL-only check has nothing to inspect when a message asks for a reply or a call. A keyword rule for “urgent” can flag a genuine deadline and miss a politely worded payment demand. These are examples of scope limits, with no comparative performance claim.

## Proposed seven-day MVP

**Assumptions.** Users can paste short English text before acting. A small, manually reviewed synthetic dataset is feasible. The hypothesis is that seeing the exact request, a plain-language reason and one independent verification step together helps users choose a safer action.

**Essential**

- Accept one pasted message from SMS, chat or email. Prompt users to remove secrets. Reject empty or oversized input.
- Identify requests for money, credentials or codes and pressure tactics. Show a masked excerpt and explain the concern. Use “High concern”, “Verify first” or “Insufficient context”. Always give a concrete next step, even when evidence is weak.
- Provide independent verification steps and India-specific reporting options at every risk level. Keep urgent financial fraud guidance visible before submission.
- Build a **professional interactive analytics dashboard** on one screen with a persistent **Synthetic data — demo only** label. Show accepted records, unique templates and repeat counts. Use two bar charts to compare new and repeated messages by tactic and risk band across both synthetic batches. Let users filter by batch and risk band, reset filters and see a clear empty state. Use readable contrast and direct labels. Keep live submissions out of this dataset.

**Example result** — “Pay a deposit to unlock your interview” → **High concern**. The sender makes payment a condition of getting an interview. Pause payment and contact the placement office through your campus portal.

### User journey

1. **Submit.** Remove personal details and paste the suspicious message.
2. **Understand.** Read the risk band, highlighted request and reason for concern. If context is missing, see what remains uncertain.
3. **Verify independently.** Pause the requested action and check through a known app, directory or trusted phone number obtained separately from the message.
4. **Choose a reporting route.** Select the option below that fits what happened. Users submit reports themselves through official channels.

### Reporting guidance for India

**If money was lost, call 1930 immediately.** Skip the message check and independent verification if they would delay reporting. File a complaint through the [National Cyber Crime Reporting Portal](https://www.cybercrime.gov.in/), which also accepts other cybercrime complaints. [Ministry of Home Affairs guidance](https://www.mha.gov.in/MHA1/Par2017/pdfs/par2022-pdfs/RS06042022/3908.pdf)

**If you received a suspected fraud attempt by call, SMS or WhatsApp within the past 30 days**, use **Chakshu** on [Sanchar Saathi](https://www.sancharsaathi.gov.in/) to report the communication. If you have already been a victim of cybercrime, use the complaint route above. [Department of Telecommunications guidance](https://www.sancharsaathi.gov.in/SancharSaathiDocuments/ImportantDocuments/DoT%20combats%20Cyber-frauds%3A%20Central%20system%20to%20stop%20spoofed%20calls%20to%20be%20commissioned%20shortly.pdf#page=2)

### Seven-day scope

**Core MVP** — Days 1–2 for examples, labels, masking and incremental batch processing. Days 3–4 for the message check, verification and reporting guidance. Day 5 for the single-screen dashboard using the two prepared batches. Days 6–7 for acceptance testing, fixes and a demo.

**Priority enhancements after the core MVP passes all acceptance checks**

1. Analyze screenshots after users review, correct and redact the extracted message text.
2. Let users switch between English and Hindi explanations, verification steps and reporting guidance. Have a bilingual reviewer check that both versions convey the same risk and urgency.

Defer near-duplicate grouping and further languages until after these enhancements.

## Data engineering demonstration

1. **Ingest** two batches of synthetic messages with source ID, batch ID, timestamp and text. Validate required fields and record rejection reasons by ID. Keep evaluation labels separate from detector inputs.
2. **Mask** personally identifiable information (PII) before logging or storing examples. Replace emails, phone numbers, account identifiers, codes and URL parameters with typed placeholders. Preserve cues such as “send the code”.
3. **Process incrementally** using stable source IDs to skip completed records on replay. Mark a record complete only when its result is saved. Retry failures without adding duplicate results.
4. **Deduplicate** by normalizing case and whitespace in masked text. Count distinct source records separately from unique templates. Review collisions where masking merges different messages.
5. **Analyze** new and repeated templates by batch, tactic and risk band. Reconcile input, rejected, replayed and accepted counts. Label charts as sample composition so viewers can interpret them without inferring population trends.

## Risks and safeguards

| Risk | Proposed safeguard |
| --- | --- |
| Privacy | Masking can miss names or unusual identifiers. Process pasted text transiently, exclude it from logs and analytics, and use synthetic data for demonstrations. |
| Security | Treat embedded instructions, markup and links as untrusted text. Render inert text, never fetch supplied links and restrict guidance to reviewed actions. |
| False positive | A legitimate reminder could be ignored. Explain the cue and give a way to check the request independently before the deadline. |
| False negative | A subtle impersonation could pass as routine. Avoid safety guarantees, flag missing context and recommend independent confirmation before sending money or secrets. |

## Proposed acceptance targets

These are demo targets, not measured results. Freeze 40 held-out synthetic cases before tuning, with 20 scams and 20 legitimate messages including urgent reminders. Keep template variants together and separate from development examples. Record expected cues and actions in advance.

| Check | Pass condition |
| --- | --- |
| Misses and false alarms | At least 18/20 scams receive “High concern” and at most 2/20 legitimate messages do. Count both other bands as misses on scams. Report all three bands by true label. |
| Guidance | All 40 results include an independent next step and zero safety guarantees. Every high-concern result identifies a cue present in the message. |
| Reporting | Walk through a recent suspicious SMS, a financial loss and another cybercrime. Each shows the appropriate Indian reporting route. The 1930 helpline is visible before submission. |
| Dashboard | Check both batches, one risk band and an empty selection against the processed data. Totals and charts match each selection, reset restores the full sample, and the synthetic label stays visible throughout. |
| Privacy and security | Zero seeded identifiers in stored outputs or logs. Zero link fetches or executed markup in adversarial fixtures. |
| Pipeline | A second batch of 10 rows with 2 replayed IDs, 1 invalid row and 7 new valid IDs including 2 repeats of prior templates adds 7 records and 5 unique templates. Replaying it adds zero records or templates. |

This small synthetic check leaves real-world accuracy and user comprehension unverified.
