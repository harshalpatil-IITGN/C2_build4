# Evaluation log

Owner: Anubhav lal Dass (Evaluation Owner). One row per run on the golden set, written on the day of the run.

Rules:

1. Row 1 is the thin pipeline, before any improvement. It is our baseline.
2. Every later row changes one thing against the row it names in "Compared with".
3. Every number names the file `client/accept.py score --out` wrote it to, and carries its standard error.
4. "Keep" or "revert" is a decision that says whether the move is larger than noise.

| # | Day | System name | The one change | Compared with | Right clause (of n) ± SE | False clause (of n) ± SE | Quotes found | Tokens per question | Result file | Keep or revert, and why | Commit |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 2026-12-30 | thin | dense, k=4 | - | 11/20 (55% +/- 11.1 pp) | 2/10 (20% +/- 12.6 pp) | 14/14 | 1309.8 | [thin](../results/golden/development/thin.json) | Development reference | 986d60f |
| 2 | 2026-12-30 | bm25 | BM25 | 1 | 14/20 (70% +/- 10.2 pp) | 1/10 (10% +/- 9.5 pp) | 15/15 | 1294.0 | [bm25](../results/golden/development/bm25.json) | Candidate, +13.3 +/- 10.3 pp paired, fewer false clauses | 986d60f |
| 3 | 2026-12-30 | hybrid | RRF with BM25 | 1 | 12/20 (60% +/- 11.0 pp) | 1/10 (10% +/- 9.5 pp) | 14/14 | 1323.6 | [hybrid](../results/golden/development/hybrid.json) | +6.7 +/- 6.6 pp paired, smaller gain than BM25 | 986d60f |
| 4 | 2026-12-30 | thin_k2 | k=2 | 1 | 9/20 (45% +/- 11.1 pp) | 1/10 (10% +/- 9.5 pp) | 11/11 | 735.9 | [thin_k2](../results/golden/development/thin_k2.json) | Revert, -3.3 +/- 5.7 pp paired | 986d60f |
| 5 | 2026-12-30 | bm25_r0 | LangGraph, raw substring, 0 retries | 2 | 13/20 (65% +/- 10.7 pp) | 1/10 (10% +/- 9.5 pp) | 14/14 | — (28 calls) | [bm25_r0](../results/golden/flow/bm25_r0.json) | Revert vs 2, -3.3 +/- 3.3 pp (`p=1.0000`) | 6aa55ad |
| 6 | 2026-12-30 | bm25_r1 | raw substring, 1 retry | 5 | 13/20 (65% +/- 10.7 pp) | 1/10 (10% +/- 9.5 pp) | 14/14 | — (35 calls, 7 retries) | [bm25_r1](../results/golden/flow/bm25_r1.json) | Noise, 0.0 +/- 0.0 pp (`p=1.0000`; 0 recovered) | 6aa55ad |
| 7 | 2026-12-30 | bm25_tok_r1 | word-token exact verifier, 1 retry | 6 | 17/20 (85% +/- 8.0 pp) | 2/10 (20% +/- 12.6 pp) | 19/19 | — (30 calls, 2 retries) | [bm25_tok_r1](../results/golden/flow/bm25_tok_r1.json) | Revert, +10.0 +/- 7.2 pp (`p=0.3750`) but fails false-clause term (`G24`) | 6aa55ad |
| 8 | 2026-12-30 | bm25_tok_strict_r1 | no-substitution prompt rule | 7 | 17/20 (85% +/- 8.0 pp) | 1/10 (10% +/- 9.5 pp) | 18/18 | — (30 calls, 2 retries) | [bm25_tok_strict_r1](../results/golden/flow/bm25_tok_strict_r1.json) | **Keep candidate** (passes all 3 terms; +10.0 +/- 5.5 pp vs 2, +23.3 +/- 11.2 pp vs 1) | 6aa55ad |

### Development runs by Harshal

These rows use provisional expect labels. Independent second labels and adjudication
are pending. Anubhav should re-score after agreement and rerun if any questions
or agreement IDs change. The scorer reports the parent HEAD at run time. The
R3 edits were in the working tree. The table names the retrieval implementation committed after measurement.
The 30 questions include two deliberately unlinked cases. The reader declines
both. Keep these in the denominator. The 20 answerable and 10 absent-clause
cases are provisional. Standard errors use sqrt(p*(1-p)/n). All four grounded
rates are 100% with plug-in SE 0. Tokens include reported chat and query
embedding usage, excluding the one-time corpus build. The log passed the PII
check across 267 entries. The official frozen run is still pending.

Same model and prompt across runs, OpenAI text-embedding-3-small and gpt-4o-mini,
temperature 0 and top_p 1. In paired order vs thin, BM25 gained 7 and lost 3
(p=0.3438), hybrid gained 3 and lost 1 (p=0.6250), and k=2 gained 1 and lost 2
(p=1). The BM25 gain exceeds the team's one paired SE criterion on these draft
labels. Keep thin as the reference until independent review.

For a local repeat of the scoring use
`python -m src.retrieval_eval --rescore thin bm25 hybrid thin_k2` on the
matching question set. This replaces the score summaries with the current
commit ID. Use a separate folder for subsequent runs.

### Retrieval diagnostics for Harshal

The [local audit](../results/golden/retrieval_audit.json) counts at least one whole
normalized reference quote per positive question in its own file and section.
At 220 words, adding 40 words of overlap increased this count from 17 to 20 of 20
and increased passage count from 644 to 773. A 320/40 setting also covered 20,
with 503 passages and more words per full hit. Coverage measures availability
before ranking. BM25 returned complete evidence in 10, 13, 18, 19 and 19 of 20
at k=1, 2, 4, 6 and 10. Only 14 of 20 ended with a correct clause at k=4.
BM25 sorts by descending positive score, with ties in document order.
A positive score can still produce a false answer. No calibrated refusal
threshold has been established. Roshni and Harshal should review the shared
decline policy on adjudicated negatives. Exact IDs are routed before ranking.
The runs measure the mixed development set, with no separate party-name test.

## The golden set these numbers come from

- Questions: 30 original questions (provisional `labeller_1`: 20 `answer`, 10 `decline`).
- Agreements covered: 15 files — 15 linked `AGR_*` IDs (since `doc_3147.txt` splits into `AGR-1336` and `AGR-5619`, matching `src/index.py`) plus `doc_1697.txt` (`UNLINKED`). Note: `src/retrieve.py` returns no hits for `UNLINKED` because register lookup misses it; we kept `G17`/`G18` on purpose to surface that gap.
- Pack edge cases covered: prompt injection (`doc_9042.txt`), truncation (`doc_4857.txt`), merged amendment (`doc_3147.txt`), kept duplicates (`doc_7080.txt`, `doc_3142.txt`), normalized `FILE_REF`s (`doc_9563.txt`, `doc_9525.txt`), HTML (`doc_5156.txt`), hyphen breaks (`doc_7140.txt`), UTF-16-LE (`doc_8292.txt`), `cp1252` (`doc_3322.txt`), nested `scan_batch_2019.zip` (`doc_3244.txt`, `doc_4468.txt`, `doc_7003.txt`), and register-contradicted agreements (`AGR-8446`, `AGR-3169`).
- Standard error scale ($\sqrt{p(1-p)/n}$): on `n = 20` answerables at 60%, SE is ±11.0 pp; on `n = 10` declines at 15%, SE is ±11.3 pp; on `n = 30` overall at 60%, SE is ±8.9 pp.
- Evidence & clash check: `python -m src.eval_check check golden/golden_set.jsonl` passes with 0 bad quotes (checked against `client/quote_index.bin` and Arsum's `data/clean/contracts/`), 0 clashes with `client/frozen_test.jsonl`, and 0 overlaps with `client/sample_questions.jsonl`.
- Labellers' raw agreement and Cohen's kappa (`client/accept.py agree` after merging `golden/roshni_blind_sheet.jsonl` in `ce504d3`): `30 questions. Labeller 1 said "decline" on 10, labeller 2 on 10. Raw agreement 100%. Agreement expected by chance 56%. Cohen's kappa 1.00. Final labels: 20 with a clause, 10 without.`
- Disagreements and how each was settled: `0` disagreements across `G01`-`G30`. Both `labeller_1` and `labeller_2` are preserved on every row; `expect` is unchanged from the provisional runs, so Rows 1-8 match `golden/golden_set.jsonl`.

## Day 3 verification of Roshni's flow runs (PR #13, no LLM calls)

- `accept.py check` on all 4 `results/golden/flow/*.jsonl` files: `0` missing quotes (`14/14`, `14/14`, `19/19`, `18/18`).
- `bm25_r0` vs `bm25`: `14/20 -> 13/20` right, `1/10 -> 1/10` false, flips `+0 / -1` (`G07`), `-3.3 pp ± 3.3 pp`, McNemar `p=1.0000`.
- `bm25_r1` vs `bm25_r0`: `13/20 -> 13/20` right, `1/10 -> 1/10` false, flips `+0 / -0`, `0.0 pp ± 0.0 pp`, McNemar `p=1.0000`.
- `bm25_tok_r1` vs `bm25_r1`: `13/20 -> 17/20` right, `1/10 -> 2/10` false, flips `+4` (`G01, G07, G13, G23`) / `-1` (`G24`), `+10.0 pp ± 7.2 pp`, McNemar `p=0.3750`.
- `bm25_tok_strict_r1` vs `bm25_tok_r1`: `17/20 -> 17/20` right, `2/10 -> 1/10` false, flips `+1` (`G24`) / `-0`, `+3.3 pp ± 3.3 pp`, McNemar `p=1.0000`.
- `bm25_tok_strict_r1` vs `bm25`: `14/20 -> 17/20` right, `1/10 -> 1/10` false, flips `+3` (`G01, G13, G23`) / `-0`, `+10.0 pp ± 5.5 pp`, McNemar `p=0.2500`.
- `bm25_tok_strict_r1` vs `thin`: `11/20 -> 17/20` right, `2/10 -> 1/10` false, flips `+10` (`G01, G04, G07, G09, G13, G16, G20, G23, G24, G29`) / `-3` (`G02, G15, G22`), `+23.3 pp ± 11.2 pp`, McNemar `p=0.0923`.
- Remaining misses on `bm25_tok_strict_r1` (re-scored against merged `golden/golden_set.jsonl`): `G02` (`false clause`), `G15`, `G17`, `G22` (`wrongly declined`), `0` `wrong clause`. Per-question token totals are not stored in Roshni's flow JSONs, so call counts from `docs/decisions/08_draft_checks_and_retries.md` are shown instead.

## Day 2 integration checks (`3dea0c4`, no LLM calls)

**Independent cross-check of Harshal's 4 development runs (`src/eval_check.py compare` + `accept.py check`):**

- `accept.py check` on `thin`, `bm25`, `hybrid`, `thin_k2`: `0` missing quotes on all 4 runs (`14/14`, `15/15`, `14/14`, `11/11`).
- `bm25` vs `thin`: `11/20 -> 14/20` right, `2/10 -> 1/10` false, flips `+7` (`G04, G07, G09, G16, G20, G24, G29`) / `-3` (`G02, G15, G22`), `+13.3 pp ± 10.3 pp`, McNemar `p=0.3438`.
- `hybrid` vs `thin`: `11/20 -> 12/20` right, `2/10 -> 1/10` false, flips `+3` (`G04, G16, G24`) / `-1` (`G02`), `+6.7 pp ± 6.6 pp`, McNemar `p=0.6250`.
- `thin_k2` vs `thin`: `11/20 -> 9/20` right, `2/10 -> 1/10` false, flips `+1` (`G24`) / `-2` (`G03, G22`), `-3.3 pp ± 5.7 pp`, McNemar `p=1.0000`.
- Note: `bm25` and `hybrid` both fixed `G04` (truncated file) and `G24` (absent clause) but regressed on `G02` (prompt-injected `doc_9042.txt` where only non-renewal exists).

**Register check (R2, rebuilt after PR #4):**

```
python src/ingest.py
python src/register_check.py
python client/accept.py register --file results/register_check.csv
Register check: 12 rows flagged.
Contradictions found: 12 of 14 (at least 10). False alarms: 0 (at most 5). PASS
```

`data/clean/agreement_mapping.json` auto-recovers swapped links (`AGR-9075` -> `doc_9159.txt`, `AGR-8142` -> `doc_3617.txt`) and keeps `AGR-5905` mapped to `None`. Golden-set alignment after rebuild: `map_mismatch=0`, `exact_miss=0`.

**Masking check (R8, Roshni's PR #7 `src/mask.py` tested locally via `accept.py pii`, no PII printed):**

| Input tested | Emails | Phone/account | Staff names | Result |
|---|---:|---:|---:|---|
| 30 golden questions (`mask(q) == q`) | 0 | 0 | 0 | PASS (0/30 altered) |
| `doc_6592.txt` (internal circular) | — | — | — | PASS (hard-blocked `""`) |
| `register/` CSV (lines and full file) | 0 | 0 | 0 | PASS |
| `finance/` ledger CSV (lines) | 0 | 0 | 0 | PASS |
| `mail/` (8 desk mails) | 0 | 0 | 3 | **FAIL** |
| `HANDOVER_NOTE.txt` | 0 | 0 | 1 | **FAIL** |

Finding for Flow & Safety Owner: `src/mask.py` catches all emails, phone/account numbers, register/ledger rows, and the circular without touching any golden question, but still lets 4 bare staff names through (3 in `mail/`, 1 in `HANDOVER_NOTE.txt`) before hosted mail/note calls.

## Why the previous vendor's 94 percent cannot be compared with our numbers

From `reports/pilot_summary_previous_vendor.md` (47/50 reported, "zero hallucinations"):

1. **No decline questions** (`Questions whose answer is absent from the agreement: 0`). Counsel rejects tools that invent clauses on absent points. Our golden set has 10/30 declines (33%) and the client's test has 40/100 (40%).
2. **Tuned on the test set** (`Runs: The prompt was tuned on the same 50 questions over 11 runs; the last run is reported`). That measures overfitting, not accuracy on unseen questions.
3. **Tiny biased sample, prompt author wrote the test** (`Agreements used: 5 (the five shortest in the batch)` and `Questions: 50, ten per agreement, written by the engineer who wrote the prompt`). Also `7 of 46` files failed to load and were skipped.
4. **Self-judged with unchecked quotes** (`Judge: The same model that produced the answers` and `Citations: Shown to the user; not checked against the file`). Without code checking quotes against the source file, "zero hallucinations" is unproven.
5. **Personal data sent to the model** (`Personal data: Register rows were sent with the prompt for context`), violating counsel's privacy rule.

If the vendor's 50-question test had been unbiased and independent, one binomial standard error at $p = 47/50 = 0.94$ would be:

$$\text{SE} = \sqrt{\frac{0.94 \times 0.06}{50}} \approx 0.034 \text{ (}\pm 3.4\text{ percentage points)}$$

Even that ignores clustering (10 questions per contract on only 5 contracts), which widens the true error bar further.

## Frozen-test runs

Leave blank until `v1-freeze`. Run `python client/accept.py test` once for `thin` and once for the final flow.

| System | Commit | Right clause (of 60) | False clause (of 40) | Quotes found | Terms passed |
|---|---|---|---|---|---|
| | | | | | |


## Official frozen-test runs (v1-freeze, 100 unseen questions)

Executed once per system at commit `f261a9d` on 2027-01-02 (`results/test_runs.log`, never tuned against frozen labels). All `302` outbound model calls in `logs/llm_calls.jsonl` (`98` embed + `98` `thin` chat + `106` `flow` chat) passed `client/accept.py pii` with `0` emails, `0` phone/account/payment numbers, and `0` desk staff names. Both prediction files passed `client/accept.py check` with `0` missing quotes.

| System | Date (IST) | Config | Grounded quotes (>= 98%) | Right clause (of 60, >= 60%) +/- SE | False clause (of 40, <= 15%) +/- SE | Breakdown (right / wrong / wrongly declined / correct decline / false) | Calls logged | Result file | Commit |
|---|---|---|---|---|---|---|---|---|---|
| `thin` | 2027-01-02 00:33 | Dense Chroma, `k=4`, `temp=0`, `top_p=1` | **48/48 (100% PASS)** | 31/60 (51.7% +/- 6.5 pp) | 11/40 (27.5% +/- 7.1 pp) | 31 / 6 / 23 / 29 / 11 | 98 embed + 98 chat | [thin.json](../results/final/thin.json) | `f261a9d` |
| `flow` | 2027-01-02 00:39 | Pure local `bm25`, 6-node LangGraph, word-token verifier, strict prompt, `max_retries=1` | **42/42 (100% PASS)** | 31/60 (51.7% +/- 6.5 pp) | 7/40 (17.5% +/- 6.0 pp) | 31 / 4 / 25 / 33 / 7 | 0 embed + 106 chat | [flow.json](../results/final/flow.json) | `f261a9d` |

**Honest takeaway for `v1-freeze` -> `v2-improved`:** Three of five client terms pass outright (**100% grounded quotes**, **12/14 register contradictions with 0 false alarms**, and **0 PII leaks** across 302 calls). Compared with `thin`, `flow` eliminated query-embedding calls (`98 -> 0`), cut false clauses by **10.0 pp (`11/40 -> 7/40`, just 1 question above the `<= 6/40` ceiling)**, and cut wrong clauses (`6 -> 4`), while right-clause recall stayed at **31/60 (`51.7% +/- 6.5 pp`)** vs the `36/60` (`60%`) target — demonstrating why small 30-question golden sets carry wide uncertainty and giving clear, measurable targets for `v2-improved` after presentation feedback.