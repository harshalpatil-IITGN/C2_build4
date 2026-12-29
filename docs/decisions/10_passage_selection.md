# Decision 10. How many passages should reach the writer, and when is evidence weak?

| Field | Detail |
|---|---|
| Owner | Harshal Patil, Retrieval Owner |
| Kind | Argue |
| Belongs to | R3, link C. Handoff to Roshni for decisions 8 and 12. |
| Status | Open. AI-assisted evidence draft, 30 December 2026. Pending owner review and decline calibration. |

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

## 5. Current implementation and evidence

The starting limit is four passages. Dense ranks smaller cosine distances first, BM25 ranks positive scores highest first, and hybrid ranks larger fusion scores first. Missing IDs, blocked questions and empty results decline before chat.

## 6. Trade-off and revisit condition

The positive BM25 filter still admitted one false answer. Dense and hybrid lack a calibrated cutoff. Compare four and six end to end on adjudicated questions and measure the false answers a stricter threshold prevents against the correct answers it loses.

## 7. Who

Harshal owns passage selection. Roshni owns the final decline path. Owner to record alternatives discussed, who decided and who completed review.

## 8. Owner's 60-second explanation

Harshal to explain where the four misses occurred between retrieval and selection, and what evidence would justify sending two extra passages.
