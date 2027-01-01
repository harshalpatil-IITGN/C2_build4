# Decision 2. How should we split an agreement into passages?

| Field | Detail |
|---|---|
| Owner | Harshal Patil, Retrieval Owner |
| Kind | Settle |
| Belongs to | R3, link C |
| Status | decided on 2027-01-01 |

## 1. Why it matters to the desk

A renewal clause can put the notice deadline in the next sentence. A passage boundary between them can leave the desk with a renewal term and no way to stop it.

## 2. Options considered

| Option | Cost |
|---|---|
| Follow headings alone | Broken formatting can hide a boundary. This option still needs a separate trial. |
| Fixed length without overlap | Fewer embeddings, with a risk of cutting evidence in two. |
| Respect agreement boundaries, then overlap word windows | Repeats some words and can return two copies of a clause. |

## 3. Sources

| Source | What it shows | Relevance |
|---|---|---|
| [Decision 13](13_merged_file_handling.md) | A contract and amendment share a filename. | Split at the audited line before applying overlap. |
| [Index](../../src/index.py) and [AI log](../../ai/day2_harshal_baseline.md) | Word windows advance by size minus overlap. | Measure complete quotes within their proper section. |

## 4. What we tested

The [passage audit](../../results/golden/retrieval_audit.json) checked all 20 answerable questions. A hit means at least one complete reference quote fits in a passage from the correct file and section. These are exhaustive counts on the development set.

| Words / overlap | Passages | Questions covered |
|---|---:|---:|
| 120 / 20 | 1,384 | 18/20 |
| 220 / 0 | 644 | 17/20 |
| 220 / 40 | 773 | 20/20 |
| 320 / 40 | 503 | 20/20 |

## 5. What we chose, and why

Use 220-word windows with 40-word overlap inside audited agreement sections. Overlap recovered three complete evidence spans compared with 220/0; 220/40 covers 20/20 reference spans with 773 passages. Keep 320/40 as an unselected alternative because final-answer quality and extra prompt length have not been compared.

## 6. Trade-off and revisit condition

The 220/40 index adds 129 passages over 220/0. Test 320/40 on final answers if the lower passage count justifies sending up to 400 extra words across four full passages.

## 7. Who

| Field | Member or evidence |
|---|---|
| Decision owner | Harshal Patil, finalized at his request on 2027-01-01 |
| Selected option origin | Retrieval implementation and AI discussions linked above |
| Alternative advocate | No named dissent is recorded |
| Reviewer | Roshni Patel requested on this PR; review pending |

## 8. Explanation to prepare for the viva

The 220/40 choice preserves the full reference clause in all 20 answerable development questions. Without overlap three quotes crossed a boundary. The extra 129 passages are an acceptable indexing cost; a controlled final-answer comparison could justify 320/40.

AI assistance is disclosed in ai/day5_harshal_decisions_and_readiness.md.
Harshal should explain the choice and its limitations unaided. The 30 development
labels are now independently agreed (raw agreement 100%, kappa 1.00); the expected
labels did not change. Official frozen-test performance remains pending.
