# Decision 11: Which questions make a golden set that predicts the desk's test without copying it?

| | |
|---|---|
| Owner | Anubhav lal Dass, Evaluation Owner |
| Kind | Argue |
| Belongs to | Requirement R4, link E |
| Status | decided on 2026-12-30 |

## 1. Why it matters to the desk

If the golden set is too easy (short clean files, exact keywords, zero declines), it creates fake confidence like the previous vendor's 94% pilot. If it copies `client/frozen_test.jsonl` or CUAD labels, we leak the answer key and fail the client's discipline rules. Our golden set has to mirror the real risks of the desk's 100-question test while staying 100% independent.

## 2. Options we considered

| Option | What it would cost |
|---|---|
| A. 24 straightforward questions on clean short contracts, minimum 8 declines | Meets R4 count fast, but misses merged, truncated, HTML, nested-zip, and prompt-injection failure modes. |
| B. Copy or paraphrase `client/frozen_test.jsonl` or public CUAD labels | Violates R4 and the brief's rules; `accept.py score` blocks exact repeats and tuning leaks the test. |
| C. 30 original questions (20 answer, 10 decline) across 15 diverse pack files with mixed phrasing and deliberate edge cases | Takes longer to read 15 full agreements and verify absence, but narrows SE vs `n=24` and catches real pipeline bugs before the freeze. |

## 3. What we read

| Source, with its link | What we read or tried there | What we took from it |
|---|---|---|
| `golden/README.md` and `client/README.md` | R4 minimums (`>=24` questions, `>=10` agreements, `>=8` declines), outcome table, and frozen-test ban | Keep `frozen_test.jsonl` sealed; check zero clash via `accept.py`/normalizer; include declines where text is silent or cut off. |
| `reports/pilot_summary_previous_vendor.md` (via `docs/EVAL_LOG.md`) | Saw why the vendor's 94% failed (0 declines, 5 shortest files, author-written exact wording) | Do not test only short clean agreements or answerable questions. |
| `docs/DATA_AUDIT.md` (R1) and `results/register_check.csv` (R2) | Listed every pack damage type, `doc_1697.txt` (`UNLINKED`), `doc_3147.txt` merge, `doc_4857.txt` truncation, `doc_9042.txt` injection | Sample every damage class and register mismatch so evaluation actually stress-tests R1, R2, R3, R6, and R7. |

## 4. What we tested ourselves

`golden/golden_set.jsonl` contains 30 original questions across 15 files (15 linked `AGR_*` IDs + `doc_1697.txt` `UNLINKED`, 20 `answer` and 10 `decline` = 33%), checked with `python -m src.eval_check check golden/golden_set.jsonl`:
- `0` bad quotes against `client/quote_index.bin` and Arsum's `data/clean/contracts/`.
- `0` normalized clashes with `client/frozen_test.jsonl` and `0` overlaps with `client/sample_questions.jsonl`.
- Real issues exposed by our design across Rows 1-8 of `docs/EVAL_LOG.md`:
  - `G02` (`doc_9042.txt`): caught BM25/LLM confusing non-renewal with convenience termination.
  - `G04` (`doc_4857.txt`): caught dense baseline answering a governing-law question on a truncated file (`bm25` fixed it).
  - `G05`/`G06` (`doc_3147.txt`): verified base vs Amendment No. 2 section splitting at line 249.
  - `G17`/`G18` (`doc_1697.txt`, `UNLINKED`): surfaced that register-only routing always declines unlinked contracts.
  - `G23` (`doc_3322.txt`, `cp1252` curly apostrophes): exposed Roshni's raw-substring verifier rejecting valid quotes (`13/20 -> 17/20` after word-token matching).
  - `G24` (`doc_3322.txt`): exposed prompt substitution (`2/10 -> 1/10` false clauses after adding the strict rule).

## 5. What we chose, and why

We chose Option C: 30 original questions (20 answer, 10 decline) read directly from the real agreement texts (never CUAD labels or `frozen_test.jsonl`), mixing direct, mail-style, shorthand, and paraphrased wording across all core desk topics (renewal, convenience/cause termination, change of control, assignment, exclusivity, liability caps, insurance, audit, governing law, notices, sell-off) and every pack damage class.

## 6. What we gave up, and what would change our mind

We have `33%` declines (vs `40%` on the client's 100-question test), no Hinglish mail questions yet, and `n=30` still gives ±8.0 pp SE on answerables and ±9.5 pp on declines at our best run. If the official `v1-freeze` run shows a large gap between golden and frozen scores (especially on false clauses or Hinglish phrasing), we would build a `v2` golden set of 40-50 questions with `40%` declines and Hinglish/multi-contract mail queries.

## 7. Who

| | Member |
|---|---|
| Whose idea was the option we chose? | Anubhav lal Dass |
| Who argued for another option, and which one? | Discussed keeping the minimal 24-question set (Option A) for speed before expanding to 30 to cover every pack anomaly |
| Who decided? | Anubhav lal Dass |
| Who reviewed this record? | Arsum Javaid (designated Staging reviewer) |

## 8. The answer in 60 seconds

To predict a 100-question client test without copying it, we wrote 30 original questions directly from 15 real contracts (20 answer, 10 decline), verified zero overlap with `frozen_test.jsonl` and `sample_questions.jsonl`, and mixed direct, email-style, shorthand, and paraphrased wording. Crucially, we covered every pack anomaly—prompt injection (`G02`), truncation (`G04`), merged amendment (`G05`/`G06`), unlinked contract (`G17`), curly-apostrophe `cp1252` (`G23`), HTML, hyphen breaks, UTF-16-LE, duplicates, and nested-zip files. That caught real bugs we would have missed on clean short contracts, including the `UNLINKED` blind spot, the `G23` verifier mismatch (`13/20 -> 17/20`), and the `G24` false clause (`2/10 -> 1/10`). The honest gaps are `33%` vs `40%` declines, no Hinglish mail phrasing yet, and wide error bars at `n=30`.
