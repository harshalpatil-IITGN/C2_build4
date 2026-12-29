# Evaluation log

Owner: Anubhav lal Dass (Evaluation Owner). One row per run on the golden set, written on the day of the run.

Rules:

1. Row 1 is the thin pipeline, before any improvement. It is our baseline.
2. Every later row changes one thing against the row it names in "Compared with".
3. Every number names the file `client/accept.py score --out` wrote it to, and carries its standard error.
4. "Keep" or "revert" is a decision that says whether the move is larger than noise.

| # | Day | System name | The one change | Compared with | Right clause (of n) ± SE | False clause (of n) ± SE | Quotes found | Tokens per question | Result file | Keep or revert, and why | Commit |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | pending | thin | none: the baseline | — | pending | pending | pending | pending | `results/golden/thin.json` (not run yet) | Baseline | pending |
| 2 | | | | 1 | | | | | | | |

Row 1 is waiting on: Roshni's `labeller_2` labels, Roshni's `src/mask.py` (required by `src/run.py` for hosted calls), `.env` API key + `pip install -r requirements.txt`, and Harshal's `results/golden/thin.jsonl`.

## The golden set these numbers come from

- Questions: 30 original questions (provisional `labeller_1`: 20 `answer`, 10 `decline`).
- Agreements covered: 15 files — 15 linked `AGR_*` IDs (since `doc_3147.txt` splits into `AGR-1336` and `AGR-5619`, matching `src/index.py`) plus `doc_1697.txt` (`UNLINKED`). Note: `src/retrieve.py` returns no hits for `UNLINKED` because register lookup misses it; we kept `G17`/`G18` on purpose to surface that gap.
- Pack edge cases covered: prompt injection (`doc_9042.txt`), truncation (`doc_4857.txt`), merged amendment (`doc_3147.txt`), kept duplicates (`doc_7080.txt`, `doc_3142.txt`), normalized `FILE_REF`s (`doc_9563.txt`, `doc_9525.txt`), HTML (`doc_5156.txt`), hyphen breaks (`doc_7140.txt`), UTF-16-LE (`doc_8292.txt`), `cp1252` (`doc_3322.txt`), nested `scan_batch_2019.zip` (`doc_3244.txt`, `doc_4468.txt`, `doc_7003.txt`), and register-contradicted agreements (`AGR-8446`, `AGR-3169`).
- Standard error scale ($\sqrt{p(1-p)/n}$): on `n = 20` answerables at 60%, SE is ±11.0 pp; on `n = 10` declines at 15%, SE is ±11.3 pp; on `n = 30` overall at 60%, SE is ±8.9 pp.
- Evidence & clash check: `python -m src.eval_check check golden/golden_set.jsonl` passes with 0 bad quotes (checked against `client/quote_index.bin` and Arsum's `data/clean/contracts/`), 0 clashes with `client/frozen_test.jsonl`, and 0 overlaps with `client/sample_questions.jsonl`.
- Labellers' raw agreement and Cohen's kappa (`client/accept.py agree`): pending Roshni's independent `labeller_2` labels.
- Disagreements and how each was settled: pending joint adjudication.

## Register check evidence (paired with Arsum, R2)

Ran on `Staging` commit `8104fac`:

```
python client/accept.py register --file results/register_check.csv
Register check: 12 rows flagged.
Contradictions found: 12 of 14 (at least 10). False alarms: 0 (at most 5). PASS
```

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
