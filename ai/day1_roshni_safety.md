# R8 masking rules and Day 1 safety setup

Roshni Patel | Antigravity (Gemini Helium) | Tuesday, 29 December 2026

## Request

Review the team delivery plan, `golden/README_LABELLING.md`, and repo state for the Flow and Safety Owner role. Create `src/mask.py`, complete `docs/DATA_RULES.md`, draft Decision 4, update role tracking, and prepare push-ready changes on `Flow_and_Safety_Owner` for a PR into `Staging`.

## Assistant response and implementation

- Synced `Flow_and_Safety_Owner` from `origin/Staging` (through PR #5, `d04b2f1`). Confirmed Flow and Safety opens PRs to `Staging` (reviewed by Anubhav), not to `Data_Owner`.
- Added stdlib-only `src/mask.py` matching Harshal's `mask(question) -> str` contract (`""` on blocked inputs), with ordered masking for emails, IFSC/IBAN/labeled bank details, 10+ digit runs, local in-memory `OWNER`/`ENTERED_BY` names when the ignored handover zip is present, and honorific/header names.
- Completed `docs/DATA_RULES.md` (removed `TEMPLATE:` blocker for `src/index.py`), drafted `docs/decisions/04_masking_rules.md`, linked it in `docs/DECISIONS.md` (restoring rows 3, 7, 9, and 13 from `origin/Staging` after the merge), and recorded PR #2 review in `docs/CONTRIBUTIONS.md`.
- Left `golden/roshni_blind_sheet.jsonl` unfilled (inherited from `origin/Staging` PR #5) because `handover/partner_desk_handover.zip` and `data/clean/contracts/` are not in this checkout and blind labels must come from reading the full cleaned contracts.

## What I used, rejected, and why

- Used ordered block + regex masking with an optional in-memory local name loader so zero PII is committed and CI needs no extra packages.
- Rejected adding spaCy NER on Day 1 because it risks masking company names in contract questions.
- Rejected copying `labeller_1` into `roshni_blind_sheet.jsonl` without reading the cleaned contracts.

## Verification

Verified `python -m compileall -q src client`, `python client/accept.py check --pred client/sample_answers.jsonl`, and synthetic masking checks (hard blocks, 23 redaction/preservation cases, temp synthetic zip loader, and synthetic `accept.py pii`). Real zip name loading and `python client/accept.py pii --log logs/llm_calls.jsonl` remain pending on Day 2.
