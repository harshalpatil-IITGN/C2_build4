# Decision 4: What does masking look for, in what order, and what would it miss?

| | |
|---|---|
| Owner | Roshni Patel, Flow and Safety Owner |
| Kind | Settle |
| Belongs to | Requirement R8, links C and D of the pipeline drawing |
| Status | decided on 2026-12-30 (updated after PR #7 review caught 4 bare signature names) |

## 1. Why it matters to the desk

Counsel forbids sending names, phone numbers, and bank details of desk staff or partners to outside models. Weak masking fails `accept.py pii`; greedy masking strips agreement IDs, dates, amounts, or party names and hurts retrieval and quotes.

## 2. Options we considered

| Option | What it would cost |
|---|---|
| Option A: Regex-only masking for emails, digits, and contextual cues | Fast and stdlib-only with zero PII in Git, but misses bare register-owner names. |
| Option B: Ordered block + regex rules (including email signature lines) plus in-memory local `OWNER`/`ENTERED_BY` names from the ignored handover zip | Still stdlib-only with zero PII in Git; catches register owners and standard email signature blocks, and degrades cleanly in CI where the zip is absent. |
| Option C: Generic NER model (e.g., spaCy) | Extra model download and slower startup; risks masking public party names in agreements as `PERSON`/`ORG`. |

## 3. What we read

| Source, with its link | What we read or tried there | What we took from it |
|---|---|---|
| `docs/DATA_RULES.md` and `docs/DATA_AUDIT.md` | Checked PII columns in the register and ledger | Block raw PII column headers and `INTERNAL CIRCULAR`; never commit staff names. |
| `client/accept.py` (`cmd_pii`) | Checked scanned canary classes (`e:` email, `p:` 10-18 digits, `n:` 2-word names) | Run bank/account patterns before shorter phone patterns; cover 10+ digit runs. |
| `src/retrieve.py` and `src/run.py` | Checked masking contract | Expose `src.mask.mask(text) -> str` returning `""` on blocked inputs. |
| Python `re` docs ([docs.python.org](https://docs.python.org/3/library/re.html)) | Multiline anchors, lookarounds, and horizontal whitespace | Use `(?<!\d)...(?!\d)` for digit runs, `[ \t]+` so names never cross lines, and `(?m)^` for signature lines. |

## 4. What we tested ourselves

- **Before signature-line fix (PR #7 review):** `0/30` golden questions altered, `doc_6592.txt` hard-blocked, register/ledger CSV PASS, 40 clean contracts PASS, **FAIL** on raw `mail/` (`3` bare names missed) and `HANDOVER_NOTE.txt` (`1` bare name missed).
- **After adding `SIG_PIPE_RE` and `SIG_BLOCK_RE` (counts/booleans only, temp files deleted):**
  - `golden/golden_set.jsonl`: `0/30` altered.
  - 40 clean contracts: `0` blocked, `0` triggered by signature rules, `accept.py pii` **PASS** (`0/0/0`).
  - `doc_6592.txt`: hard-blocked (`True`).
  - `mail/` (8 files): `0` emails, `0` numbers, `0` names (**PASS**).
  - `HANDOVER_NOTE.txt` (1 file): `0` emails, `0` numbers, `0` names (**PASS**).
  - Register CSV (raw and 42 rows): `0/0/0` (**PASS**).
  - Ledger CSV (raw and 309 rows): `0/0/0` (**PASS**).
  - Combined scan (all 360 sensitive items): `0/0/0` (**PASS**).
  - CI no-zip fallback synthetic tests: **PASS**.
- **Hosted dev logs (`docs/EVAL_LOG.md`):** Harshal's 267 logged entries and Roshni's 192 logged entries both passed `accept.py pii`.

## 5. What we chose, and why

We chose **Option B**: hard-block secrets and internal dumps (`""`), then mask emails -> IFSC/IBAN/labeled bank fields -> 10+ digit runs -> local in-memory `OWNER`/`ENTERED_BY` multi-word names -> honorific and header/sign-off names -> pipe-delimited (`Name | ...`) and contact-block (`Name` above `[PHONE]`/`[EMAIL]`) signature lines. Running signature rules after phone/email masking keeps 0 false positives across all 40 contracts and 30 golden questions while closing all 4 misses from PR #7 review.

## 6. What we gave up, and what would change our mind

An arbitrary bare two-word name mid-sentence with no `OWNER` entry, honorific, header/greeting, or signature block can still slip through. We did not add `mail/` scraping or spaCy NER because both add complexity or party-name false positives. We would revisit if a real logged run fails `accept.py pii` on a mid-sentence bare name.

## 7. Who

| | Member |
|---|---|
| Whose idea was the option we chose? | Roshni Patel |
| Who argued for another option, and which one? | Anubhav's PR #7 review caught the 4 bare signature-line misses; Option C (spaCy NER) remained deferred |
| Who decided? | Roshni Patel (pending PR review) |
| Who reviewed this record? | Pending PR review: Anubhav lal Dass (Staging reviewer) |

## 8. The answer in 60 seconds

Every outbound question and passage goes through `src/mask.py` before reaching any model or log. During Anubhav's PR #7 review, raw `mail/` leaked 3 bare signature names and `HANDOVER_NOTE.txt` leaked 1. Instead of hardcoding names or adding spaCy, I added two general multiline signature rules after phone/email masking: `Name | ...` and a standalone capitalized name right above a `[PHONE]` or `[EMAIL]` contact line (with at most one title line in between). All 4 misses dropped to `0` (`PASS` across all 360 sensitive items: 8 mails, `HANDOVER_NOTE.txt`, register, and ledger), while `0/30` golden questions and `0/40` clean contracts were altered. The remaining limit is an unlabeled bare name mid-sentence outside `OWNER`.
