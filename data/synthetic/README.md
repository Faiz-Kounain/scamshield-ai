# Synthetic data — demo only

Dashboard and pipeline checks only. Exclude these families from detector development, training and evaluation. Read `<batch_id>.jsonl` in manifest order. IDs and timestamps are invented.

| Batch | Input | Replays | Rejected | Accepted | New templates | Repeat occurrences | Distinct in selection |
| --- | --- | --- | --- | --- | --- | --- | --- |
| demo-01 | 8 | 0 | 0 | 8 | 8 | 0 | 8 |
| demo-02 | 10 | 2 | 1 | 7 | 5 | 2 | 7 |
| Combined | 18 | 2 | 1 | 15 | 13 | 2 | 13 |

Hand count by source suffix — 001 through 008 introduce eight templates. The first two recur with their original timestamps. Reject 009 for whitespace. After case folding and spacing normalization, 010 repeats 001 and 011 repeats 002. IDs 012 through 016 add five distinct templates. A second pass over demo-02 yields nine replays, one rejection and zero additions.
