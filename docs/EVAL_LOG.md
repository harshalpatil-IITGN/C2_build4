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
- Labellers' raw agreement and Cohen's kappa (`client/accept.py agree`): pending Roshni's independent `labeller_2` labels.
- Disagreements and how each was settled: pending joint adjudication.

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
