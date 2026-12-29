# Decision 9: Some register rows are wrong. How far do you trust the register to pick the file for a question?

| | |
|---|---|
| Owner | Arsum Javaid, Data Owner |
| Kind | Argue |
| Belongs to | Requirement R2, link B of the pipeline drawing |
| Status | decided on 2026-12-29 |

## 1. Why it matters to the desk

Internal agreement IDs like `AGR-4169` or `AGR-8171` do not appear anywhere inside the 40 contract text files, so the assistant needs the register to translate an `AGR_ID` into a contract filename. However, our R2 audit proved that 3 of 41 unique `FILE_REF` rows are broken: `AGR-9075` and `AGR-8142` point to each other's files (`doc_3617.txt` <-> `doc_9159.txt`), and `AGR-5905` points to a non-existent file (`doc_8983.txt`). Blindly trusting `FILE_REF` routes `AGR-9075` and `AGR-8142` into the wrong company's contract and causes wrong-file or false-clause answers, which Counsel will not sign off on.

## 2. Options we considered

| Option | What it would cost |
|---|---|
| Option A: Trust `register.FILE_REF` blindly (after case/extension normalization only) | Simplest lookup (`agreement_mapping.json`), works on 38/41 agreements (92.7%), but silently routes `AGR-9075` and `AGR-8142` into the wrong partner's contract — guaranteeing wrong-clause or false-clause errors on those two agreements. |
| Option B: Ignore the register completely and run global search across all 40 contracts on every question | Avoids swapped-file routing errors, but fails on ID-only desk questions (such as Mail 01 asking about `AGR-8171` without naming the parties) and increases cross-contract confusion when multiple contracts share similar renewal/termination wording. |
| Option C: Trust-but-verify routing — use the register as the initial hint, verified against contract party names via R2 (`src/register_check.py`) | Adds one deterministic verification step (zero LLM calls). Trusts verified links (38/41), overrides provably swapped links where both parties uniquely match another file (`AGR-9075` -> `doc_9159.txt`, `AGR-8142` -> `doc_3617.txt`), forces a clean decline when the file truly does not exist (`AGR-5905`), and never quotes register metadata as legal evidence. |

## 3. What we read

| Source, with its link | What we read or tried there | What we took from it |
|---|---|---|
| `Build4_Project_Brief.pdf` (pp. 7, 9, 10, Link B & Decision 9) | Rules on register vs. agreement priority and trust trade-offs | "Where the two differ, the agreement wins." Register is a starting pointer, never ground truth over the signed text. |
| `results/register_check.csv` & `src/register_check.py` (R2) | Audited all 41 unique register rows against the 40 cleaned contract files | Found 3 `file` contradictions (`AGR-5905` missing, `AGR-9075` <-> `AGR-8142` swapped) and 9 content contradictions (`4 law`, `4 date`, `1 party`) with 0 false alarms. |
| `src/retrieve.py` (on `Retrieval_Owner` branch) | Checked how Chroma retrieval scopes queries using `data/clean/agreement_mapping.json` | Confirmed retrieval filters directly by `record["file"]` (and `section` on merged `doc_3147.txt`), so any unverified swapped `file` in the mapping directly poisons retrieval results. |

## 4. What we tested ourselves

Tested all 41 unique register rows in both `src/ingest.py` (Step 6b) and `src/register_check.py` (`python client/accept.py register --file results/register_check.csv` -> **12 of 14 contradictions found, 0 false alarms, PASS**):
- **38 of 41 rows:** At least one registered party is verified in the linked contract (including normalized `AGR-5863` -> `doc_9563.txt` and `AGR-3309` -> `doc_9525.txt`).
- **2 of 41 rows (`AGR-9075`, `AGR-8142`):** Neither registered party appears in `FILE_REF`, while **both** registered parties appear in the swapped partner file. `src/ingest.py` now automatically recovers both links in `data/clean/agreement_mapping.json` (`AGR-9075` -> `doc_9159.txt`, `AGR-8142` -> `doc_3617.txt`, `file_match_status: "swapped_recovered"`, `register_file_overridden: true`), while keeping raw `FILE_REF` untouched in `data/clean/register_non_pii.csv` so R2 continues to audit the raw register (`12/14`, `0` false alarms).
- **1 of 41 rows (`AGR-5905` -> `doc_8983.txt`):** File does not exist, and neither party (`United Airlines` / `Snap Technologies`) appears in the sole unlinked file (`doc_1697.txt`, eGain Communications Hosting Agreement) or any other pack file — confirming `AGR-5905` maps to `file: null` so the assistant declines honestly.

## 5. What we chose, and why

We chose **Option C (Trust-but-verify routing)**: use the register as the **entry point** for `AGR_ID` lookup, but only trust a `FILE_REF` after verifying that the registered parties appear in that contract text. When a file is provably swapped (`AGR-9075`, `AGR-8142`), verified contract-text party matching overrides the broken register pointer; when no file contains the agreement (`AGR-5905`), the system declines honestly; and for every legal fact (date, governing law, clauses), the contract text always overrides the register.

## 6. What we gave up, and what would change our mind

We gave up a tiny amount of simplicity (maintaining party-verification logic between ingest/register-check and `agreement_mapping.json`), and we rely on the assumption that at least the party names in a swapped register row are accurate enough to locate the true file. If a future register export had *both* a wrong filename *and* wrong party names on the same row, party-based override could not recover the file — in that situation we would drop automatic file overrides, force a decline with a "register mismatch — manual lookup required" message, and let the desk analyst verify the contract before any answer leaves.

## 7. Who

| | Member |
|---|---|
| Whose idea was the option we chose? | Arsum Javaid (Data Owner) |
| Who argued for another option, and which one? | Compared blind `FILE_REF` lookup (Option A) and register-free global search (Option B) with Harshal Patil's `Retriever` design |
| Who decided? | Arsum Javaid (Data Owner) |
| Who reviewed this record? | Harshal Patil (Retrieval Owner — designated Staging PR reviewer) |

## 8. The answer in 60 seconds

We cannot drop the register because internal IDs like `AGR-8171` never appear inside the contract text files—without the register, ID-only desk questions fail completely. At the same time, we cannot trust `FILE_REF` blindly: our R2 audit (`12/14` found, `0` false alarms) proved `AGR-9075` and `AGR-8142` have swapped files (`doc_3617.txt` and `doc_9159.txt`) and `AGR-5905` points to a missing file (`doc_8983.txt`). Because our retriever scopes search by `file` from `agreement_mapping.json`, trusting a swapped pointer would silently quote the wrong company's contract. So we chose trust-but-verify routing: trust the register link only when the contract text confirms the parties (38 of 41 rows), override provably swapped pointers using contract-text party verification (2 rows), return `null`/decline when the agreement genuinely isn't in the pack (`AGR-5905`), and never use register fields as legal evidence. The trade-off is assuming a swapped row still has valid party names; if both filename and parties were wrong, we would decline and escalate for manual verification rather than guess.
