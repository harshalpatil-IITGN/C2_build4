# R4 blind labelling, R6-R8 LangGraph flow, real runs, and Decisions 4/8/12

Roshni Patel | Antigravity (Gemini Helium) | Wednesday, 30 December 2026

## Request

Sync from GitHub, finish Day 1 blind-sheet labelling on the local handover zip, build and run the Day 2/3 LangGraph flow (`src/verify.py`, `src/flow.py`) using OpenRouter, test `max_retries=0` vs `1`, run `accept.py pii`, export `docs/graph.png`, write Decisions 4, 8, and 12 with real measured numbers only, and prepare the PR into `Staging`.

## Assistant response and implementation

- Verified `handover/partner_desk_handover.zip` SHA-256 (`AB01270E...B4ED0`) and ran `python src/ingest.py` (40 clean files, 7 excluded, swapped links recovered).
- Read all 15 cleaned contracts independently (without viewing `labeller_1`) and filled `golden/roshni_blind_sheet.jsonl` (20 `answer`, 10 `decline`). Left `golden/golden_set.jsonl` untouched for Anubhav to merge.
- Tested `src/mask.py` on the real zip (counts/booleans only): `OWNER` 4/4 (`ENTERED_BY` has 3 single-word entries, skipped), emails 4/4, phones 14/14, ledger accounts 42/42, bank codes 42/42, payment refs 300/300, `doc_6592.txt` blocked, 40 clean contracts `accept.py pii` PASS; raw `mail/` stress test left 3 bare signature-line names unmasked.
- Created Python 3.12 `.venv` via `uv`, installed `requirements.txt`, exported `docs/graph.mmd` and `docs/graph.png`, and built the OpenRouter Chroma index (`thin_openrouter`: 40 files, 773 passages).
- Built `src/verify.py` and `src/flow.py`, then ran four measured `RETRIEVAL_MODE=bm25` golden runs:
  - `bm25_r0` (raw substring, 0 retries): 13/20 right, 1/10 false, 14/14 grounded, 28 calls.
  - `bm25_r1` (raw substring, 1 retry): 13/20 right, 1/10 false, 14/14 grounded, 35 calls (7 retries, 0 recovered).
  - `bm25_tok_r1` (word-token exact match, 1 retry): 17/20 right, 2/10 false (`G24`), 19/19 grounded, 30 calls (2 retries).
  - `bm25_tok_strict_r1` (word-token + general no-substitution prompt, 1 retry): 17/20 right, 1/10 false (`G24` fixed), 18/18 grounded, 30 calls (2 retries; `+10.0 +/- 5.5 pp` vs Harshal's `bm25`).
- Completed `docs/decisions/04_masking_rules.md`, `08_draft_checks_and_retries.md`, and `12_when_to_decline.md` (all `decided`), updated `docs/DATA_RULES.md`, rows 4/8/12 in `docs/DECISIONS.md`, and Roshni's block in `docs/CONTRIBUTIONS.md`.

## What I used, rejected, and why

- Switched `src/verify.py` from raw substring to exact contiguous word-token matching to match `client/accept.py`'s tokenizer without allowing word/number changes.
- Added one general no-substitution rule to `PROMPT` instead of golden-specific rules or an uncalibrated BM25 score cutoff on `n=10`.
- Left `src/mask.py` unchanged and reported the 3 raw `mail/` misses honestly.
- Left teammates' files (`golden/golden_set.jsonl`, `docs/EVAL_LOG.md`, `src/run.py`, `src/retrieve.py`, `src/index.py`) untouched.

## Verification

- `python -m compileall -q src client` passed.
- `client/accept.py check` passed on `client/sample_answers.jsonl` and all 4 `results/golden/flow/*.jsonl` files (0 missing quotes).
- `client/accept.py pii --log logs/llm_calls.jsonl` passed across all 192 logged calls (0 emails, 0 numbers, 0 desk-staff names).
- Temp-copy `src.eval_check merge` + `accept.py agree` + `src.eval_check check` gave 0 disagreements, 100% raw agreement, Cohen's kappa 1.00.
- Leak/ASCII scan passed on all modified/new tracked files.
- Still pending team freeze: Anubhav merging `roshni_blind_sheet.jsonl` into `golden_set.jsonl` and logging official runs, `results/test_runs.log` frozen-test runs (once code freezes), `README.md`, Video Chapter 5, and final `Staging -> main` release PR + `v1-freeze` tag.
