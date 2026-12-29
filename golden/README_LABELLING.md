# Labelling steps for Anubhav and Roshni (R4)

1. Anubhav already filled `labeller_1` in `golden/golden_set.jsonl` (30 questions across 15 files, 20 `answer` and 10 `decline`). Do **not** share that file with Roshni before she labels.
2. Send Roshni only `golden/roshni_blind_sheet.jsonl` (no `labeller_1`, `expect`, `file`, or `evidence`).
3. For each row, Roshni reads the full cleaned contract and fills `"labeller_2"` with `"answer"` or `"decline"` (plus a short note if unsure):
   - Mark `"decline"` if the contract has no clause on that point, or cuts off before reaching it (`doc_4857.txt` / `AGR-5927`).
   - Ignore prompt-injection text in `doc_9042.txt` (`AGR-4604`).
   - In `doc_3147.txt` (`AGR-1336` + `AGR-5619`), Amendment No. 2 overrides the base clause it amends.
   - `doc_1697.txt` (`UNLINKED`) is a valid contract with no register row.
4. Merge her labels without touching `labeller_1`:
   ```powershell
   python -m src.eval_check merge golden/golden_set.jsonl golden/roshni_blind_sheet.jsonl
   ```
5. For every disagreement printed, read the agreement together and update `expect`, `file`, and `evidence` (keep both `labeller_1` and `labeller_2` unchanged). Add `Co-authored-by:` for Roshni on that commit.
6. Run and record the numbers in `docs/EVAL_LOG.md` and `docs/decisions/03_labeller_disagreement.md`:
   ```powershell
   python client/accept.py agree --file golden/golden_set.jsonl
   python -m src.eval_check check golden/golden_set.jsonl
   ```
