# Day 2 AI Chat Log — Arsum Javaid — Register Contradiction Check (R2), Decision 5 & Decision 9

## 1. Metadata
- **Member:** Arsum Javaid (`@arsumjavaid-cs`, Data Owner)
- **Tool / Model:** Antigravity (Gemini)
- **Purpose:** Build deterministic `src/register_check.py` (R2) comparing `data/clean/register_non_pii.csv` against `data/clean/contracts/*.txt` on `file`, `party`, `law`, and `date`; add closed-loop swapped-file recovery in `src/ingest.py`; and verify numbers against `client/accept.py register` without touching `client_key.json` or any PII columns.

## 2. Prompts Sent (Summary)
1. Sync `Data_Owner` with `origin/Staging` after PR #1 merged (`3e9c032`) and build a clean, readable `src/register_check.py` to generate `results/register_check.csv`.
2. Explain in plain English how the normalization rules work, why the register is necessary alongside the 40 contract files, and how register errors affect retrieval routing.
3. Check `origin/Retrieval_Owner:src/retrieve.py` (read-only) to verify how Chroma retrieval consumes `agreement_mapping.json`, then implement closed-loop swapped-file recovery (`AGR-9075` <-> `AGR-8142`) in `src/ingest.py` Step 6b.

## 3. Answers & Outputs (Summary)
- Built `src/register_check.py` (pure Python standard library, zero LLM calls) normalizing 27 governing-law spellings, 9 date formats + Excel serials, contract OCR glitches (`20t h`, `JANAURY`), filename casing/extensions, and corporate party suffixes, plus closed-loop swapped-file recovery in `src/ingest.py`.
- Generated `results/register_check.csv` and verified the before/after metrics I used in `docs/DATA_AUDIT.md` (Section 5) and my Decision 5, 9, and 13 records.

## 4. What I Used, What I Rejected, and Why
- **Used:** Deterministic normalization + swapped-file short-circuiting (`AGR-9075` <-> `AGR-8142`), multi-line governing-law clause regex (`[^.]{0,260}`), and requiring the primary distinctive party token plus >= 60% token overlap.
- **Rejected:** Iteration 1's loose >= 50% party-token match, which allowed the generic word `"performance"` in `"Phoenix Performance LLC"` to falsely match the swapped contract (`doc_9159.txt`), hiding the `file` swap on `AGR-8142` and causing 3 cascading false alarms (`party`, `law`, `date`). Also rejected using an LLM to judge register rows (unnecessary cost and trust-boundary risk) and rejected over-tuning regexes to chase the final 2 subtle misses at the risk of adding false alarms.

## 5. What I Verified, and How
- **Iteration 1 (`python client/accept.py register --file results/register_check.csv`):** `14 rows flagged -> 11 of 14 contradictions found, 3 false alarms (PASS)`.
- **Iteration 2 (after tightening party matching + multi-line law regex):** `12 rows flagged -> 12 of 14 contradictions found (at least 10), 0 false alarms (at most 5) -> PASS` (3 `file`, 4 `law`, 4 `date`, 1 `party`).
- Ran `python client/accept.py pii` on `src/register_check.py`, `results/register_check.csv`, `docs/DATA_AUDIT.md`, `docs/DECISIONS.md`, `docs/CONTRIBUTIONS.md`, `docs/decisions/05_register_contradictions.md`, `docs/decisions/09_register_trust.md`, and both `ai/` logs -> **PASS (0 leaks)**.
- Ran `python -m compileall -q src client` and `python client/accept.py check --pred client/sample_answers.jsonl` -> **PASS**.
