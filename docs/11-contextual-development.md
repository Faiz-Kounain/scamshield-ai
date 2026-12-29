# INT-021H · Contextual analysis candidate

**Local development candidate on evaluation/real-world-v1. Production remains blocked.**
The branch starts at c4d6be31adfe65f6b06b6e9402bf3438a2a8fe86. The published educational release uses rules-v4. All inputs in this study were newly written synthetic development cases. The 93 private records and historical evaluation sets were excluded from access and scoring.

## Detector and result changes

The prior engine linked some financial conditions and secret requests across masked clauses. A flat list of individual reasons left readers to infer how the cues interacted. The candidate keeps the shared detector and returns a bounded summary derived from the selected reviewed cues and band. The response contract verifies the summary against that vocabulary and blocks whole-submission echoes. The UI reads the summary and uncertainty separately when focus moves to the result. Examples of independent actions include opening a merchant's app directly, checking a careers page, consulting a regulator's register and checking the direction of a payment.

The candidate adds deadlines, scarcity and sales cues, links account restrictions to access requests through a supplied destination, and recognizes additional credential relays, advance costs, workplace claims and selected Romanized Hindi phrases. Time pressure alone cannot trigger High. A role paired with an incidental expense and a help article about restoring access deserve different treatment from bypassing approval and requesting credentials. The analysis uses local patterns and fixed excerpts without external inference or user-supplied link fetching.

## Synthetic development comparison

The [paired cases](../tests/test_contextual.py) were written before the baseline run. The same 16 deceptive requests and 16 ordinary controls informed implementation and regression tests. Four commercial examples and four incomplete fragments have descriptive results only. Additional probes and guard tests are outside these denominators. High concern counts as positive. Verify first and Insufficient context count as negative.

| Candidate | TP | FN | FP | TN | Precision | Recall | F1 | Accuracy |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| rules-v4 | 7 | 9 | 1 | 15 | 87.50% | 43.75% | 58.33% | 68.75% |
| rules-v5 | 16 | 0 | 0 | 16 | 100% | 100% | 100% | 100% |

| Group | v4 High / Verify / Insufficient | v5 High / Verify / Insufficient |
| --- | --- | --- |
| Deceptive requests | 7 / 4 / 5 | 16 / 0 / 0 |
| Ordinary controls | 1 / 5 / 10 | 0 / 6 / 10 |
| Promotions | 0 / 2 / 2 | 0 / 4 / 0 |
| Fragments | 0 / 0 / 4 | 0 / 0 / 4 |

A locked bank account followed by a link to restore access moved from Insufficient context to High concern. A Hinglish demand for a deposit before getting work made the same transition. A security training example moved from High concern to Insufficient context. A limited-stock shopping link moved from Insufficient context to Verify first.

All 40 candidate responses included a summary, reviewed action and explicit uncertainty. Generic fallback actions fell from 33 to 17. Every High result had supporting evidence. These checks measure coverage of authored scenarios. They cannot estimate real-world performance, independent generalization or whether users understand the advice.

## Local engineering evidence

- Python 3.12.10. Final pytest run passed 369 in 7.14 seconds. Ruff lint and format passed. The first candidate run failed four batch tests on the v4 fingerprint guard. The batch utility now binds each supported version to its own source digest and rejects prior-version locks on the new candidate. Approval checks remain mandatory. Only synthetic test fixtures exercised that utility.
- Vitest passed 73 in 2.25 seconds. TypeScript and Vite production build passed. Playwright passed 34 in 27.0 seconds across desktop and mobile emulation, including focus, independent guidance, inert rendering, no supplied-link requests, reporting, dashboard filters and live-analysis isolation.
- The synthetic build uses a new v5 SQLite path. Rebuild with `python -m scamshield.pipeline.build` before starting the checker. A fresh first batch accepted eight distinct rows. The ten-row second batch rejected one and replayed two, adding seven records and five templates. Final totals were 15 records, 13 templates and two repeats across 12 Gold selections. Full replay added zero records and zero templates and produced identical JSON. Gold SHA-256 was `456a5b8027e90d66694c71c67303e43361a1bef4ceb879ade39df5e0a15601a1`.
- Source digests via `evaluation.study.candidate_digest` cover the Python application and evaluation packages. The v4 digest was `f820c6e72c0fdfeb2642147e7208f47e458bc0d8705f2914f0c74dbb1e5c7099`. The v5 digest was `82cd2c554d3574d36b81c42fdbedca3859e8ce825a2b0d513ca2804eeeb1d098`. Masking and normalization remain mask-v2 and normalize-v1.
- Commands included Git status, rev-parse, diff and diff --check, local Python evaluation using analyze, binary and audit, python -m pytest -q --tb=short, python -m ruff check ., python -m ruff format --check ., python -m scamshield.pipeline.build --through demo-01, full build and replay, npm --prefix web run test, build and e2e. The existing Python environment was temporarily linked for the Playwright launcher.
- Codex gpt-6.3-astra used local PowerShell, Git inspection, code editing, Python evaluation, Node and Playwright. Reasoning effort, token usage and complete interaction duration were unavailable. The work remains unstaged on the evaluation branch.

## Decision and limits

A synthetic request describing a fee indirectly as a processing contribution returned Insufficient context. Negation scope, unrelated adjacent clauses, uncommon transliterations and ambiguous financial terms remain important failure modes. The summary explains the selected cues and can miss the primary request in a mixed message. A cautious label cannot authenticate a sender.

Use fresh families for independent acceptance. Preserve 20 scams and 20 legitimate controls, at least 18 scams and at most two legitimate messages classified High, independent actions on all 40, evidence on every High result and all other project gates. The historical v4 acceptance finding remains 12/20 scams detected, 60% recall and 92.31% precision. The v5 candidate has no independent acceptance result.
