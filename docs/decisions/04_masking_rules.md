# Decision 4: What does masking look for, in what order, and what would it miss?

| | |
|---|---|
| Owner | Roshni Patel, Flow and Safety Owner |
| Kind | Settle |
| Belongs to | Requirement R8, links C and D of the pipeline drawing |
| Status | decided on 2026-12-30 |

## 1. Why it matters to the desk

Counsel forbids sending names, phone numbers, and bank details of desk staff or partners to outside models. Weak masking fails `accept.py pii`; greedy masking strips agreement IDs, dates, amounts, or party names and hurts retrieval and quotes.

## 2. Options we considered

| Option | What it would cost |
|---|---|
| Option A: Regex-only masking for emails, digits, and contextual name cues | Fast and stdlib-only with zero PII in Git, but misses bare register-owner names. |
| Option B: Ordered block + regex rules plus in-memory local names from the ignored handover zip (`OWNER`, `ENTERED_BY`) | Still stdlib-only with zero PII in Git; catches exact register owners locally and falls back cleanly to Option A in CI. |
| Option C: Generic NER model (e.g., spaCy) | Extra model download and slower startup; risks masking public party names in agreements as `PERSON`/`ORG`. |

## 3. What we read

| Source, with its link | What we read or tried there | What we took from it |
|---|---|---|
| `docs/DATA_RULES.md` and `docs/DATA_AUDIT.md` | Checked PII columns in the register and ledger | Block raw PII column headers and `INTERNAL CIRCULAR`; never commit staff names. |
| `client/accept.py` (`cmd_pii`) | Checked scanned canary classes (`e:` email, `p:` 10-18 digits, `n:` 2-word names) | Run bank/account patterns before shorter phone patterns; cover 10+ digit runs. |
| `src/retrieve.py` and `src/run.py` | Checked masking contract | Expose `src.mask.mask(text) -> str` returning `""` on blocked inputs. |
| Python `re` docs ([docs.python.org](https://docs.python.org/3/library/re.html)) | Lookarounds and horizontal whitespace | Use `(?<!\d)...(?!\d)` for digit runs and `[ \t]+` so name patterns never cross lines. |

## 4. What we tested ourselves

- **Synthetic check:** hard blocks (empty, API keys, `INTERNAL CIRCULAR`, raw PII headers), 23 redaction/preservation cases (`AGR-4169`, `2026-12-29`, `1,000,000`, `$5,000,000.00`), temp zip loader, and synthetic `accept.py pii` all passed.
- **Real handover zip check (local, zero PII printed):** verified zip SHA-256 (`AB01270E...B4ED0`). Masked cleanly: `OWNER` multi-word names `4/4` (`ENTERED_BY` holds 3 single-word entries, skipped), register emails `4/4`, register phones `14/14`, ledger accounts `42/42`, bank codes `42/42`, payment refs `300/300`. `doc_6592.txt` was hard-blocked (`True`). All 40 clean contracts passed `mask()` (0 blocked) and `accept.py pii` (`0` emails, `0` numbers, `0` names - **PASS**).
- **Raw `mail/` stress test (8 files):** `mask()` + `accept.py pii` left `0` emails and `0` digit runs, but missed **3 bare signature-line staff names** not present in `OWNER` (`FAIL` if raw mail is passed directly).
- **Hosted dev logs (`docs/EVAL_LOG.md`):** Harshal ran `src/mask.py` across outbound embedding and chat calls and `accept.py pii` **passed across 267 logged entries**.

## 5. What we chose, and why

We chose **Option B**: hard-block secrets and internal dumps (`""`), then mask emails -> IFSC/IBAN/labeled bank fields -> 10+ digit runs -> local in-memory `OWNER`/`ENTERED_BY` multi-word names -> honorific and header/sign-off names. Specific rules run first so long numbers are never partially masked, while agreement IDs, dates, amounts, and company names stay intact.

## 6. What we gave up, and what would change our mind

The raw `mail/` check proves bare two-word names outside `OWNER` without a greeting, header, or honorific can slip through (3 found across 8 raw emails). That is acceptable today only because `mail/` is never indexed and analysts normally ask short contract questions; if a real logged run fails `accept.py pii` on a pasted email name, we will add a targeted second pass and re-check false positives on the golden set.

## 7. Who

| | Member |
|---|---|
| Whose idea was the option we chose? | Roshni Patel |
| Who argued for another option, and which one? | Evaluated Option C (spaCy NER); deferred due to party-name false positives |
| Who decided? | Roshni Patel (pending PR review) |
| Who reviewed this record? | Pending PR review: Anubhav lal Dass (Staging reviewer); Harshal Patil (interface check) |

## 8. The answer in 60 seconds

Every outbound question and passage goes through `src/mask.py` before reaching any model or log. I picked ordered block-and-regex rules plus an in-memory `OWNER`/`ENTERED_BY` loader over spaCy so there is zero PII in Git and no false masking on company names, dates, sums, or `AGR-*` IDs. On the real handover zip, it caught 4/4 register owners, 4/4 emails, 14/14 phones, 42/42 accounts and bank codes, and 300/300 payment refs, hard-blocked `doc_6592.txt`, and passed `accept.py pii` on all 40 clean contracts plus Harshal's 267 logged calls. Its measured limit is bare signature-line names not in `OWNER` (3 missed if raw `mail/` files are fed directly), which we document honestly and would tighten if real logs ever hit it.
