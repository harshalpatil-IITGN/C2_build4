# Decision 8: What checks a draft before it leaves, and how many tries does the flow get?

| | |
|---|---|
| Owner | Roshni Patel, Flow and Safety Owner |
| Kind | Measure |
| Belongs to | Requirements R6 and R7, links D and E of the pipeline drawing |
| Status | decided on 2026-12-30 (provisional golden set; re-check after Anubhav merges `labeller_2`) |

## 1. Why it matters to the desk

If an unverified draft leaves the assistant, counsel can get paraphrased wording or a fabricated quote that fails `accept.py check`. If retries are unbounded, bad questions burn tokens; if we retry even when the model says no clause exists, we push it toward a false clause.

## 2. Options we considered

| Option | What it would cost |
|---|---|
| Option A: Raw substring match (`src/run.py` style), 0 retries | 1 call/question, zero risk of retry cost, but rejects valid quotes when the model normalizes curly apostrophes (`'`), punctuation, or spacing. |
| Option B: Raw substring match, 1 retry on fixable errors | Up to 2 calls/question; retries still fail when the same formatting mismatch repeats. |
| Option C: Exact contiguous word-token match (same tokenizer as `client/accept.py`), 1 retry only on fixable errors, immediate decline on `{"quotes": []}` | Same strictness on words and numbers (never accepts a flipped `"may not"` or changed date), avoids smart-quote false declines, and caps extra calls at 1. |

## 3. What we read

| Source, with its link | What we read or tried there | What we took from it |
|---|---|---|
| `client/accept.py` (`toks`, `quote_in_file`) | Scorer compares lowercase `[a-z0-9]+` word tokens and ignores case, punctuation, and spacing | Match word tokens instead of raw punctuation, while keeping contiguous exact order (stricter than 80% 5-word overlap). |
| `src/run.py` and `src/retrieve.py` | Baseline single-attempt path | Mask evidence before chat, verify against unmasked passages, and reuse `Retriever.search_safe`. |
| `docs/EVAL_LOG.md` | Harshal's provisional `bm25` run (`14/20`, `1/10`) | Use `RETRIEVAL_MODE=bm25` as the shared retrieval setting while isolating verifier and retry changes. |

## 4. What we tested ourselves

All runs used OpenRouter (`openai/text-embedding-3-small`, `openai/gpt-4o-mini`), `RETRIEVAL_MODE=bm25`, `TOP_K=4`, `TEMPERATURE=0`, `TOP_P=1`, on the 30 golden questions (20 answer, 10 decline; `labeller_2` matches `labeller_1` 30/30 on temp merge). All runs passed `client/accept.py pii` across 192 total logged calls (0 emails, 0 numbers, 0 names).

| Run | Verifier | `max_retries` | Chat calls (retries) | Right clause +/- SE | False clause +/- SE | Grounded | Result file |
|---|---|---|---|---|---|---|---|
| `bm25_r0` | raw substring | 0 | 28 (0) | 13/20 (65.0% +/- 10.7 pp) | 1/10 (10.0% +/- 9.5 pp) | 14/14 | `results/golden/flow/bm25_r0.json` |
| `bm25_r1` | raw substring | 1 | 35 (7) | 13/20 (65.0% +/- 10.7 pp) | 1/10 (10.0% +/- 9.5 pp) | 14/14 | `results/golden/flow/bm25_r1.json` |
| `bm25_tok_r1` | word-token exact | 1 | 30 (2) | 17/20 (85.0% +/- 8.0 pp) | 2/10 (20.0% +/- 12.6 pp) | 19/19 | `results/golden/flow/bm25_tok_r1.json` |
| `bm25_tok_strict_r1` | word-token + strict prompt | 1 | 30 (2) | 17/20 (85.0% +/- 8.0 pp) | 1/10 (10.0% +/- 9.5 pp) | 18/18 | `results/golden/flow/bm25_tok_strict_r1.json` |

Paired comparisons (`python -m src.eval_check compare`):
- `bm25_r0` -> `bm25_r1`: `+0.0 +/- 0.0 pp` (McNemar `p=1.0000`, 0 flips; 7 retries recovered 0).
- `bm25_r1` -> `bm25_tok_r1`: `+10.0 +/- 7.2 pp` (`p=0.3750`, `+4`: `G01`, `G07`, `G13`, `G23`; `-1`: `G24`).
- `bm25_tok_r1` -> `bm25_tok_strict_r1`: `+3.3 +/- 3.3 pp` (`p=1.0000`, `+1`: `G24`; `-0`).
- Harshal `bm25` -> `bm25_tok_strict_r1`: `+10.0 +/- 5.5 pp` (`p=0.2500`, `+3`: `G01`, `G13`, `G23`; `-0`).

## 5. What we chose, and why

We chose **Option C**: `src/verify.py` checks JSON shape, `1-3` citations, non-boolean chunk ID, `5-120` word tokens, and exact contiguous word-token match against the unmasked passage. Retries are bounded at `--max-retries 1` (hard cap `0-3`) and fire only on fixable verifier errors, never on `{"quotes": []}`. The real gain came from fixing the punctuation/smart-quote mismatch (`+4` right clauses, retries `7 -> 2`, still 100% grounded).

## 6. What we gave up, and what would change our mind

Keeping `max_retries=1` spent 2 extra calls on `G15` and `G22` without recovering them (0 flips from retries in `r0` vs `r1` too). We keep `1` only as a cheap bounded safety net for rare JSON slips; if cost/latency becomes tighter or a larger test shows `0` retries matches `1` over time, we would switch the default to `0`.

## 7. Who

| | Member |
|---|---|
| Whose idea was the option we chose? | Roshni Patel |
| Who argued for another option, and which one? | Tested Option A (`bm25_r0`) and Option B (`bm25_r1`) directly before moving to Option C |
| Who decided? | Roshni Patel (pending PR review) |
| Who reviewed this record? | Pending PR review: Anubhav lal Dass (Staging reviewer) |

## 8. The answer in 60 seconds

My first `src/verify.py` used raw substring matching with 1 retry. On the golden set, raw substring at `0` and `1` retry both scored `13/20` right and `1/10` false - 7 retries fired and recovered zero. Inspecting the passages showed the model was hitting punctuation and curly-apostrophe mismatches even when the right clause was in top-4. Switching to exact contiguous word-token matching (matching `client/accept.py`'s tokenizer without allowing word changes) lifted right clauses from `13/20` to `17/20`, cut retries from `7` to `2`, and kept `100%` grounded quotes. It also exposed `G24` as a prompt-level substitution error, which one general decline rule in the prompt fixed back to `1/10` false clauses (`17/20` right, `18/18` grounded, `+10.0 +/- 5.5 pp` over Harshal's `bm25`).
