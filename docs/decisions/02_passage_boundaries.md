# Decision 2. How should we split an agreement into passages?

| Field | Detail |
|---|---|
| Owner | Harshal Patil, Retrieval Owner |
| Kind | Settle |
| Belongs to | R3, link C |
| Status | Open. AI-assisted evidence draft, 30 December 2026. Pending owner review. |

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

The [passage audit](../../results/golden/retrieval_audit.json) checked all 20 provisionally answerable questions. A hit means at least one complete reference quote fits in a passage from the correct file and section. These are exhaustive counts on the draft set.

| Words / overlap | Passages | Questions covered |
|---|---:|---:|
| 120 / 20 | 1,384 | 18/20 |
| 220 / 0 | 644 | 17/20 |
| 220 / 40 | 773 | 20/20 |
| 320 / 40 | 503 | 20/20 |

## 5. Current implementation and evidence

The baseline uses 220 words with 40 words of overlap. The overlap preserved three additional evidence spans at the same length. Both longer configurations covered all 20 questions.

## 6. Trade-off and revisit condition

The 220/40 index adds 129 passages over 220/0. Test 320/40 on final answers if the lower passage count justifies sending up to 400 extra words across four full passages.

## 7. Who

Harshal owns this decision. The proposal originated in the retrieval chat. Record the participants, any dissent, the decision maker and the actual reviewer after discussion.

## 8. Owner's 60-second explanation

Harshal to explain how the three recovered spans affected his choice and what an end-to-end test of 320/40 would establish.
