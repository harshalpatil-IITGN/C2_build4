# Decision 4: What does masking look for, in what order, and what would it miss?

| | |
|---|---|
| Owner | Roshni Patel, Flow and Safety Owner |
| Kind | Settle |
| Belongs to | Requirement R8, links C and D of the pipeline drawing |
| Status | open (drafted 2026-12-29; finalize after `accept.py pii` on real logs) |

## 1. Why it matters to the desk

Counsel forbids sending names, phone numbers, and bank details of desk staff or partners to outside models. If masking is too weak, personal data reaches `logs/llm_calls.jsonl` and fails `accept.py pii`; if it is too greedy, it strips agreement IDs, dates, dollar sums, or company names and breaks retrieval and citation quality.

## 2. Options we considered

| Option | What it would cost |
|---|---|
| Option A: Regex-only masking for emails, digits, and contextual name cues | Fast, stdlib-only, no PII committed; misses bare staff names without headers/greetings. |
| Option B: Ordered block + regex rules plus an in-memory local name list loaded from the ignored handover zip (`OWNER`, `ENTERED_BY`) | Still stdlib-only and keeps zero PII in Git; catches exact register/ledger staff names locally. Slightly more code; degrades to Option A in CI where the zip is absent. |
| Option C: Add a generic NER model (e.g., spaCy) | Extra model download and slower startup; risks masking public party names in agreements as `PERSON`/`ORG`. |

## 3. What we read

| Source, with its link | What we read or tried there | What we took from it |
|---|---|---|
| `docs/DATA_RULES.md` and `docs/DATA_AUDIT.md` | Checked PII columns in the register and ledger (`OWNER`, `OWNER_EMAIL`, `OWNER_PHONE`, `REMARKS`, `BENEFICIARY_ACCOUNT`, `BANK_CODE`, `PAYMENT_REF`, `ENTERED_BY`) | Block raw PII column dumps and `INTERNAL CIRCULAR`; load only non-committed staff names locally in memory. |
| `client/accept.py` (`cmd_pii`) | Checked exact canary classes scanned (`e:` email, `p:` 10-18 digit runs, `n:` 2-word names) | Run bank/account rules before shorter phone patterns so long digit runs are never split; keep 10+ digits covered. |
| `src/retrieve.py` and `src/run.py` | Checked masking contract | Must expose `src.mask.mask(question) -> str` and return `""` when input is blocked. |
| Python `re` docs ([docs.python.org](https://docs.python.org/3/library/re.html)) | Word boundaries and lookarounds for digit/token edges | Use `(?<!\d)...(?!\d)` for digit runs and `[ \t]+` inside contextual names so lines never bleed together. |

## 4. What we tested ourselves

Ran a local synthetic smoke check against `src/mask.py`: hard blocks (empty/non-string, API keys, `INTERNAL CIRCULAR`, raw PII headers), 23 redaction/preservation cases (emails, IFSC, IBAN, labeled account/UTR/SWIFT/card refs, 10-18 digit phone/account numbers, honorifics/sign-offs, and clean contract questions with `AGR-4169`, `2026-12-29`, `1,000,000`, and `$5,000,000.00`), a temp synthetic zip name-loader test (`OWNER` and `ENTERED_BY`), and `python client/accept.py pii` on a synthetic masked log (`PASS`). All synthetic PII cases were masked or blocked, and clean questions passed unchanged.

Not tested yet: `handover/partner_desk_handover.zip` and real `logs/llm_calls.jsonl` are not present in this checkout, so exact local zip-name loading and `python client/accept.py pii --log logs/llm_calls.jsonl` will run on Day 2 with the handover archive and hosted baseline.

## 5. What we chose, and why

We chose **Option B**: hard-block secrets/internal dumps (`""`), then mask emails -> IFSC/IBAN/labeled bank fields -> 10+ digit phone/account runs -> local in-memory `OWNER`/`ENTERED_BY` names -> honorific and header/sign-off names. Ordering specific formats first avoids leaving trailing digits or partial values, while leaving company names, dates, sums, and `AGR-*` IDs untouched.

## 6. What we gave up, and what would change our mind

Without the local handover zip, or for unlisted people mentioned bare in free prose (e.g., inside `mail/`), a two-word name with no greeting, header, or honorific can slip through. If `accept.py pii` flags any missed name on Day 2 logs, we will expand the local name loader or add a narrower second pass after checking false positives on the golden set.

## 7. Who

| | Member |
|---|---|
| Whose idea was the option we chose? | Roshni Patel |
| Who argued for another option, and which one? | Evaluated Option C (spaCy NER); deferred because of party-name false positives |
| Who decided? | Roshni Patel (pending Day 2 `accept.py pii` verification) |
| Who reviewed this record? | Pending PR review: Anubhav lal Dass (Staging reviewer); Harshal Patil (interface check) |

## 8. The answer in 60 seconds

Every outbound question passes through `src/mask.py` before reaching embeddings or chat models. We chose an ordered, stdlib-only pipeline over generic NER: first block API keys, internal circulars, and raw register/ledger dumps by returning an empty string; then mask emails, IFSC/IBAN and labeled bank fields, and 10+ digit runs so long account numbers are never partially masked; then mask exact staff names loaded in memory from the ignored local handover zip plus honorific and sign-off patterns. That avoids false masking on company names, dates, dollar sums, and `AGR-*` IDs and keeps zero PII in Git. The main gap is bare unlisted names without context cues, which we will test directly with `accept.py pii` on Day 2 logs.
