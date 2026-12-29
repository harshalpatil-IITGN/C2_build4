# Decision 6. Which search method should rank a matched agreement's passages?

| Field | Detail |
|---|---|
| Owner | Harshal Patil, Retrieval Owner |
| Kind | Measure |
| Belongs to | R3, link C |
| Status | Open. AI-assisted evidence draft, 30 December 2026. Pending independent labels and owner review. |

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

[Evaluation rows 1–3](../EVAL_LOG.md) use four passages and the same writer at commit 986d60f. The provisional set has 20 answerable and 10 absent-clause questions. All three systems grounded every answer.

| Mode | Right clause ± SE | False clause ± SE | Tokens/question |
|---|---:|---:|---:|
| Dense | 55% ± 11.1 pp | 20% ± 12.6 pp | 1,309.8 |
| BM25 | 70% ± 10.2 pp | 10% ± 9.5 pp | 1,294.0 |
| Hybrid | 60% ± 11.0 pp | 10% ± 9.5 pp | 1,323.6 |

## 5. Current implementation and evidence

BM25 is the leading candidate. It gained seven correct outcomes and lost three against dense search, a paired change of +13.3 ± 10.3 percentage points (McNemar p = 0.3438). Dense remains the reference run.

## 6. Trade-off and revisit condition

The sample combines several question types. Every run used exact ID routing. Repeat the comparison after adjudication and check party-name and paraphrase questions separately before making a claim about those cases.

## 7. Who

Harshal proposed the hybrid experiment. Owner to record who advocated each alternative, who decided and who completed review.

## 8. Owner's 60-second explanation

Harshal to explain the seven gains and three losses, the small sample and how a party-name query could change the choice.
