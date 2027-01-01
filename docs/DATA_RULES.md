# Data rules: what may leave our code

Owner: Roshni Patel (Flow and Safety Owner). Drafted 2026-12-29 to unblock hosted retrieval/baseline calls; final sign-off after checking `accept.py pii` on real logged runs.

Counsel's rule in the handover: names, phone numbers, and bank details of the desk's people and its partners' people do not go to any outside model. `src/mask.py` enforces this rule before any text reaches `src/llm_log.py` and the model provider.

| Class | Examples in this pack | Where it appears | What our code does | Where in code |
|---|---|---|---|---|
| Allowed | Public agreement text, `AGR-XXXX` IDs, dates, dollar figures, clause wording | `data/clean/contracts/*.txt` (after `src/ingest.py` excludes `doc_6592.txt`) | Sent as retrieved; `AGR` IDs and amounts stay intact | `src/ingest.py`, `src/index.py`, `src/retrieve.py` |
| Masked first | Email addresses, phone numbers, account/payment references, IFSC/IBAN codes, desk staff names | User questions, pasted mail snippets, outbound chat/embedding prompts | Replaced with `[EMAIL]`, `[PHONE]`, `[ACCOUNT]`, `[BANK_DETAIL]`, or `[NAME]` before the call | `src/mask.py` (`mask(text) -> str`) |
| Never sent | API keys, `INTERNAL CIRCULAR` (`doc_6592.txt`), raw register/ledger rows with PII columns (`OWNER`, `OWNER_EMAIL`, `OWNER_PHONE`, `REMARKS`, `BENEFICIARY_ACCOUNT`, `BANK_CODE`, `PAYMENT_REF`, `ENTERED_BY`), frozen test questions | `.env`, `handover/partner_desk_handover.zip`, `doc_6592.txt`, `client/frozen_test.jsonl` | Excluded at ingest or hard-blocked (`mask` returns `""` and the runner declines) | `src/ingest.py`, `src/mask.py`, `src/run.py` |

## How we detect it

`mask(text)` runs in this order so longer tokens are replaced before shorter ones:

1. **Block check:** returns `""` on API keys (`sk-...`, `OPENAI_API_KEY=`, `OPENROUTER_API_KEY=`), `INTERNAL CIRCULAR`, or raw PII column headers (`BENEFICIARY_ACCOUNT`, `BANK_CODE`, `OWNER_EMAIL`, `OWNER_PHONE`, `PAYMENT_REF`).
2. **Emails:** standard address pattern -> `[EMAIL]`.
3. **Bank/payment codes:** IFSC (`[A-Z]{4}0[A-Z0-9]{6}`), IBAN, and labeled `account`, `ifsc`, `iban`, `swift`, `bic`, `routing`, `beneficiary`, `payment ref`, `utr`, `card` values (requiring a digit, or 8-11 uppercase chars for SWIFT/BIC) -> `[BANK_DETAIL]`.
4. **Digit runs (10+ digits):** catches phone numbers (10 digits, leading `+`, or `(area)`) as `[PHONE]` and longer account/payment runs (11+ digits) as `[ACCOUNT]`. Dates (`2026-12-29`), agreement IDs (`AGR-4169`), and comma-formatted sums (`$5,000,000.00`) are left alone.
5. **Known staff names:** when `handover/partner_desk_handover.zip` exists locally, `src/mask.py` reads `OWNER` and `ENTERED_BY` in memory (never written to disk or committed) and masks multi-word matches as `[NAME]`. In this pack, `OWNER` yields 4 multi-word names; `ENTERED_BY` holds 3 single-word entries, which are skipped to avoid masking ordinary single words.
6. **Contextual names:** honorifics (`Mr./Ms./Dr. ...`) and labeled headers/sign-offs (`From:`, `To:`, `Contact:`, `Regards,`, `Thanks,`) followed by capitalized 2-3 word names, skipping common corporate/contract phrases -> `[NAME]`.
7. **Email signature lines:** line-start capitalized 2-3 word names followed by `|` (title/contact separator) or by a `[PHONE]`/`[EMAIL]` contact line (directly below or after one title line), skipping `SKIP_WORDS` -> `[NAME]`. Runs after phone/email masking and also works in CI without the zip.

Measured on the handover pack (counts only, zero PII printed): `0/30` golden questions altered, `0/40` clean contracts altered by signature rules, `doc_6592.txt` hard-blocked, and `client/accept.py pii` passed on all 40 clean contracts, `mail/` (8 files), `HANDOVER_NOTE.txt`, register CSV (raw and 42 rows), and ledger CSV (raw and 309 rows). What it still misses: an arbitrary bare two-word name mid-sentence with no `OWNER` entry, honorific, header/greeting, or signature block.

## How we prove it

Every chat and embedding call goes through `src/llm_log.py`, which writes what was sent to `logs/llm_calls.jsonl`. Before merging or freezing, run:

```powershell
python client/accept.py pii --log logs/llm_calls.jsonl
```

## Verifier and decline interface (for Day 2 LangGraph)

- **Input from Retrieval:** `Retriever(models).retrieve(question, agreement_id, k=4)` returns `[{"file", "chunk", "section", "text", "distance"}]` after masking `question`.
- **Decline immediately when:** `mask(question)` returns `""`, `agreement_id` is missing/unlinked, retrieval returns no passages, or no draft quote verifies against its source passage.
- **Output schema:** `{"qid", "route": "answer"|"decline", "answer", "citations": [{"file", "quote"}]}` (1-3 quotes of 5-120 words on `answer`; `citations: []` on `decline`).

## Our own use of AI assistants

Never paste `.env` keys, rows of the register or ledger, `mail/` files, `doc_6592.txt` (internal circular), or `client/frozen_test.jsonl` into any chat assistant. Public agreement filings and code with synthetic test strings are allowed.
