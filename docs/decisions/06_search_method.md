# Decision 6. Which search method should rank a matched agreement's passages?

| Field | Detail |
|---|---|
| Owner | Harshal Patil, Retrieval Owner |
| Kind | Measure |
| Belongs to | R3, link C |
| Status | decided on 2027-01-01 |

## 1. Why it matters to the desk

An analyst might ask to "walk away" while the contract says "terminate without cause". Other questions use precise party names or agreement numbers. A plausible clause from a different deal could mislead the desk.

## 2. Options considered

| Option | Cost |
|---|---|
| Dense search | Embeds each query. Similar language can rank above an exact reference. |
| BM25 | Skips the query embedding. Paraphrases may lack matching words. |
| Hybrid | Combines two rankings and requires an embedding plus a local keyword search. |

## 3. Sources

| Source | What it shows | Relevance |
|---|---|---|
| [Agreement routing](09_register_trust.md) | Two register references were swapped. | Resolve the agreement first. |
| [Retrieval code](../../src/retrieve.py) and [AI log](../../ai/day3_harshal_retrieval.md) | Rank fusion adds 1/(60 + rank) across lists. | Compare retrieval modes on the same passages. |
| [Decision 7](07_keep_threshold.md) | Paired error and false-clause rule. | Check gains and regressions together. |

## 4. What we tested

[Evaluation rows 1–3](../EVAL_LOG.md) use four passages and the same writer at commit 986d60f. The development set has 20 answerable and 10 absent-clause questions. All three systems grounded every answer.

| Mode | Right clause ± SE | False clause ± SE | Tokens/question |
|---|---:|---:|---:|
| Dense | 55% ± 11.1 pp | 20% ± 12.6 pp | 1,309.8 |
| BM25 | 70% ± 10.2 pp | 10% ± 9.5 pp | 1,294.0 |
| Hybrid | 60% ± 11.0 pp | 10% ± 9.5 pp | 1,323.6 |

## 5. What we chose, and why

Select BM25 for the final flow after exact agreement-ID routing and audited file/section selection. On unchanged labels, BM25 gives 14/20 right clauses and 1/10 false clauses, compared with dense 11/20 and 2/10 and hybrid 12/20 and 1/10. Keep the dense thin pipeline as the reproducible baseline and retain optional hybrid for future experiments.

## 6. Trade-off and revisit condition

The sample combines several question types. Every run used exact ID routing. Repeat the comparison after adjudication and check party-name and paraphrase questions separately before making a claim about those cases.

## 7. Who

| Field | Member or evidence |
|---|---|
| Decision owner | Harshal Patil, finalized at his request on 2027-01-01 |
| Selected option origin | Retrieval implementation and AI discussions linked above |
| Alternative advocate | No named dissent is recorded |
| Reviewer | Roshni Patel requested on this PR; review pending |

## 8. Explanation to prepare for the viva

BM25 gained seven correct outcomes and lost three versus dense, a paired gain of 13.3 +/- 10.3 percentage points. It also skips query embedding cost. These 30 cases do not establish statistical significance or standalone party-name resolution; new paraphrase and party-name cases could favor hybrid.

AI assistance is disclosed in ai/day5_harshal_decisions_and_readiness.md.
Harshal should explain the choice and its limitations unaided. The 30 development
labels are now independently agreed (raw agreement 100%, kappa 1.00); the expected
labels did not change. Official frozen-test performance remains pending.
