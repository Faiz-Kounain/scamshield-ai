# Privacy and local use · v1.1.0

**Use the fictional samples.** Keep real names, phone numbers, account details, passwords, private codes and live correspondence out of the checker. The application runs on your machine when you follow the [loopback instructions](../README.md#run-locally-on-windows).

## What crosses the browser boundary

- The editor holds the submitted text. **Analyze message** sends the original trimmed text to the local FastAPI process over HTTP. The server validates it and masks recognised identifiers before classification. Both processes see the input. Masking is incomplete and cannot guarantee anonymity.
- The response contains bounded evidence, a risk band, uncertainty and a separate verification step. The UI renders text and leaves supplied links inert. Editing or clearing removes the old result. The server sets `Cache-Control: no-store` for analysis responses and uses fixed error messages.
- The application excludes submissions from analytics, databases, browser persistence and application logs. The in-memory rate limiter retains peer addresses and recent attempt times. Closing the page cannot erase operating-system memory, clipboard history, browser extensions or diagnostic recordings. Disable access logging as documented and avoid debug traces, screen recordings of personal data and shared network servers.
- Reporting and project links open external sites only on user action. Those sites apply their own privacy practices. The checker never files a complaint or sends the message to an inference provider.

## What the dashboard stores

Only the approved fictional fixtures enter the [offline pipeline](architecture.md#offline-data-flow). SQLite retains source IDs, timing, classifications and template fingerprints. Fingerprints can reveal matches and permit guessing. Keep the database local. The published JSON and filtered CSV contain synthetic counts and selection metadata. Submitting a message cannot change them.

## Publication review

The [historical privacy plan](07-privacy-remediation.md) and [v1.0 publication review](07-publication-review.md) record earlier decisions. The [v1.1.0 review checklist](release-notes.md#publication-review) governs this candidate. Keep owner authorization, public-history checks and review of the final archive separate from technical verification.
