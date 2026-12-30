# Evaluation setup, verification, and Decisions 3/7/11 (R4/R5)

Anubhav lal Dass | Antigravity (Gemini Helium) | 29-30 December 2026

Purpose: Build the R4 golden set and blind-labelling helper, cross-check teammate runs, and finalize `docs/EVAL_LOG.md` and Decisions 3, 7, and 11 without fabricating numbers or exposing sealed/private data.

## Prompts sent (summary)

- Explain the Evaluation Owner role and plan Day 1-3 work against the Build 4 brief and the 3-day branch plan PDF.
- Draft `golden/golden_set.jsonl` from the actual public CUAD agreements (no CUAD labels, no `frozen_test.jsonl`), a stripped blind sheet for Roshni, a compact helper script (`src/eval_check.py`), `docs/EVAL_LOG.md`, and Decisions 3, 7, and 11.
- After each PR merge (`#1`-`#4`, `#7`, `#9`, `#13`, `#15`, `#17`), re-run local checks (ingest, R2 register score, `src/mask.py` PII counts, `accept.py agree`, and paired `eval_check compare` across Harshal's and Roshni's runs) and flag ownership/branch blockers.

## Answers (faithful summary)

- Read 15 public CUAD agreements from the local handover zip and wrote 30 original questions (`20` answer, `10` decline) covering prompt injection (`doc_9042.txt`), truncation (`doc_4857.txt`), merged Amendment No. 2 (`doc_3147.txt`), duplicates, encodings, HTML, hyphen breaks, nested zip, and unlinked `doc_1697.txt`.
- Replaced an initial 315-line helper with the 158-line stdlib `src/eval_check.py` (`check`, `blind`, `merge`, `compare` with paired SE and exact two-sided McNemar test).
- Checked `src/mask.py` locally (counts only, zero PII printed): 0/30 golden questions altered, `doc_6592.txt` blocked, register/ledger `PASS`, 4 bare staff names missed (`3` in `mail/`, `1` in `HANDOVER_NOTE.txt`).
- Merged Roshni's independent `labeller_2` sheet (`#15`), cross-checked all 8 real runs (`thin`, `bm25`, `hybrid`, `thin_k2`, `bm25_r0`, `bm25_r1`, `bm25_tok_r1`, `bm25_tok_strict_r1`), and finalized Decisions 3, 7, and 11 (`#17`).

## What I used, rejected, and why

- **Used:** `src/eval_check.py`, 30-question `golden/golden_set.jsonl`, stripped `golden/roshni_blind_sheet.jsonl`, `docs/EVAL_LOG.md` (with `reports/pilot_summary_previous_vendor.md` critique and exact paired stats), and Decisions 3/7/11.
- **Rejected:** Kept `client/client_key.json`, `client/frozen_test.jsonl`, `register/`, `finance/`, `mail/`, `HANDOVER_NOTE.txt`, and `doc_6592.txt` unread in chat despite asking whether to open them, to follow `ai/README.md` and keep evaluation uncontaminated. Rejected fabricated `labeller_2` values, baseline numbers, and premature `accept.py test` runs. Dropped the longer `src/eval_tools.py` in favor of `src/eval_check.py`.

## Verification

- `python -m src.eval_check check golden/golden_set.jsonl`: 30 (`20`/`10`), 15 linked `AGR_*` IDs, 30/30 L1/L2, 0 bad quotes, 0 frozen clashes, 0 sample overlaps.
- `python client/accept.py agree --file golden/golden_set.jsonl`: raw agreement `100%`, chance `56%`, Cohen's kappa `1.00`, 0 disagreements.
- `python client/accept.py check` on all 8 prediction files + `client/sample_answers.jsonl`: 0 missing quotes.
- `python client/accept.py register --file results/register_check.csv`: `12/14`, 0 false alarms, `PASS`.
- `python client/accept.py pii` across all 10 Evaluation Owner files: 0 emails, 0 phone/account numbers, 0 staff names, `PASS`.
- `python -m compileall -q src client`: exit 0; handover zip untracked.
