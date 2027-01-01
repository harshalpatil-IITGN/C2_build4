# Decision 10. How many passages should reach the writer, and when is evidence weak?

| Field | Detail |
|---|---|
| Owner | Harshal Patil, Retrieval Owner |
| Kind | Argue |
| Belongs to | R3, link C. Handoff to Roshni for decisions 8 and 12. |
| Status | decided on 2027-01-01 |

## 1. Why it matters to the desk

A missing exception can change an exit deadline. Extra passages cost tokens and give the writer more opportunities to select a plausible but irrelevant quote.

## 2. Options considered

| Option | Cost |
|---|---|
| Two passages | Lower prompt cost. An exception may rank third or fourth. |
| Four passages | More tokens and possible repetition from overlapping windows. |
| Six or more | A chance to recover lower-ranked evidence, with more material to verify. |

## 3. Sources

| Source | What it shows | Relevance |
|---|---|---|
| [Retrieval](../../src/retrieve.py) and [AI log](../../ai/day3_harshal_retrieval.md) | Each mode ranks within the chosen file and section. | Interpret scores in the selected mode. |
| [Data rules](../DATA_RULES.md) | Empty masked questions and missing sources trigger declines. | Apply these checks before calling the writer. |

## 4. What we tested

[Evaluation rows 1 and 4](../EVAL_LOG.md) isolate dense passage count. Moving from four to two reduced tokens per question from 1,309.8 to 735.9. Right clauses fell from 11/20 (55% ± 11.1 pp) to 9/20 (45% ± 11.1 pp). False clauses fell from 2/10 to 1/10. The net paired change was -3.3 ± 5.7 pp.

The [BM25 audit](../../results/golden/retrieval_audit.json) found complete evidence for 13/20 at two, 18/20 at four, and 19/20 at both six and ten. At four, the writer selected the correct clause on 14/20.

## 5. What we chose, and why

Send at most four passages in descending positive BM25 score within the selected agreement section. A BM25 score of zero or less is too weak to send; missing mappings, empty masked questions and empty retrieval decline before chat. Apply the final flow verifier and strict no-substitution prompt because a positive score alone does not establish an answer.

## 6. Trade-off and revisit condition

The positive BM25 filter still admitted one false answer. Dense and hybrid lack a calibrated cutoff. Compare four and six end to end on adjudicated questions and measure the false answers a stricter threshold prevents against the correct answers it loses.

## 7. Who

| Field | Member or evidence |
|---|---|
| Decision owner | Harshal Patil, finalized at his request on 2027-01-01 |
| Selected option origin | Retrieval implementation and AI discussions linked above |
| Alternative advocate | No named dissent is recorded |
| Reviewer | Roshni Patel requested on this PR; review pending |

## 8. Explanation to prepare for the viva

Four BM25 hits contain complete evidence on 18/20 cases versus 13/20 at two and 19/20 at six. The dense two-hit experiment reduced tokens but lost right answers. Four balances evidence coverage and context cost; six needs an end-to-end comparison before adoption. No stronger calibrated score cutoff is claimed.

AI assistance is disclosed in ai/day5_harshal_decisions_and_readiness.md.
Harshal should explain the choice and its limitations unaided. The 30 development
labels are now independently agreed (raw agreement 100%, kappa 1.00); the expected
labels did not change. Official frozen-test performance remains pending.
