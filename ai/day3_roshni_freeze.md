# R8 signature-line masking fix and pre-freeze check

Roshni Patel | Antigravity (Gemini Helium) | Wednesday, 30 December 2026

## Request

Check all branch/tag/artifact status before freeze, fix the 4 bare desk staff names missed by `src/mask.py` (3 in `mail/`, 1 in `HANDOVER_NOTE.txt`) without hardcoding names or printing PII, update `docs/DATA_RULES.md`, `docs/decisions/04_masking_rules.md`, and Roshni's PR #13 entry in `docs/CONTRIBUTIONS.md`, run safe checks, and push to `Flow_and_Safety_Owner` for a PR into `Staging`.

## Assistant response and implementation

- Confirmed `Flow_and_Safety_Owner` (`9b19bd5`) is already synced with `origin/Staging` (`5bd571c`). Confirmed only Decisions 2, 6, and 10 (Harshal) remain `open`, and `results/final/`, `results/test_runs.log`, `logs/llm_calls.jsonl`, and `video/` are absent on `origin/Staging`. Did not run `accept.py test`.
- Inspected only abstract line shapes (no text or names printed) and found the 4 misses sat on standard email signature lines (`Name | Title...` or `Name` followed by title + `M: +phone`).
- Added `SIG_PIPE_RE`, `SIG_BLOCK_RE`, and `_replace_sig_name` in `src/mask.py` (16 lines, stdlib-only, runs after phone/email masking, skips `SKIP_WORDS`, works in CI without the zip).
- Updated `docs/DATA_RULES.md`, `docs/decisions/04_masking_rules.md`, and added `#13` under Roshni's `Pull requests I wrote` in `docs/CONTRIBUTIONS.md`.

## What I used, rejected, and why

- Used two general email-signature regexes instead of scraping `mail/` or hardcoding names, keeping zero PII in Git and CI safe.
- Rejected inspecting `client/client_key.json` or adding spaCy NER.

## Verification

- `src/mask.py` on local zip (counts/booleans only, temp files deleted): `0/30` golden questions altered, `0/40` clean contracts triggered or blocked, `doc_6592.txt` hard-blocked, `accept.py pii` **PASS** (`0/0/0`) on clean contracts (40), `mail/` (8), `HANDOVER_NOTE.txt`, register CSV (raw and 42 rows), ledger CSV (raw and 309 rows), combined (360 items), and CI no-zip fallback synthetic tests.
- `python -m compileall -q src client`, `client/accept.py check --pred client/sample_answers.jsonl`, `git ls-files` handover check, and `accept.py pii` on all edited doc/code files passed.
