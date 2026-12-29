# Decision 5: What tells a real contradiction in the register from one fact written two ways?

| | |
|---|---|
| Owner | Arsum Javaid, Data Owner |
| Kind | Measure |
| Belongs to | Requirement R2 |
| Status | decided on 2026-12-29 |

## 1. Why it matters to the desk

The legacy register was keyed by hand across years: California is written four ways (`CA`, `Calif.`, `California`, `State of California`), dates appear in nine formats (including Excel serial numbers like `43524`), filenames drop `.txt` or use uppercase, and contracts contain OCR glitches like `20t h` and `JANAURY`. If our checker compares raw strings, almost every row fires a false alarm and counsel stops trusting the audit; if it is too loose, real errors (like `Malaysia` vs. `England` or swapped files) slip through and misroute partner exit calls.

## 2. Options we considered

| Option | What it would cost |
|---|---|
| Option A: Raw string matching without canonical normalization (or loose single-token party matching) | Fast to code, but fails on formatting variants and creates cascading false alarms when two `FILE_REF`s are swapped (e.g. `AGR-8142` firing 3 false alarms on `party`, `law`, `date` instead of 1 `file` contradiction). |
| Option B: Deterministic canonical normalization before comparison (`LAW_ALIASES`, 9-format + Excel-serial date parser, OCR ordinal cleanup, suffix-stripped primary-token party matching, and swapped-file short-circuiting) | ~240 lines of pure Python standard-library rules in `src/register_check.py`; zero LLM cost, 100% reproducible, trades a tiny amount of recall on subtle parent/subsidiary names for zero false alarms. |
| Option C: Send every register row + full agreement to a hosted LLM to judge contradictions | Costs 41 long-context LLM calls per run, introduces non-determinism, and risks sending register data across the trust boundary (R8). |

## 3. What we read

| Source, with its link | What we read or tried there | What we took from it |
|---|---|---|
| `Build4_Project_Brief.pdf` (pp. 7, 11–12, R2 & Term 4) | Rules for register check: find at least 10 of 14 contradictions with at most 5 false alarms | Format variations (`State of New York` vs `NY`, Excel date `37642` vs `18/12/1998`) must be normalized before comparing, or every row looks like an error. |
| `client/accept.py` (`cmd_register`) | Checked required CSV schema (`agreement_id,field,register_value,contract_value,evidence`) and valid fields (`date`, `law`, `party`, `file`) | Confirmed exact scoring terms and that a false alarm is specifically a row where register and agreement state the same fact in different words. |
| `data/clean/register_non_pii.csv` & `data/clean/contracts/*.txt` | Audited all 41 unique rows against the 40 cleaned agreements | Discovered OCR glitches (`20t h`, `JANAURY`), swapped files (`AGR-9075` <-> `AGR-8142`), and generic English token collision (`performance` inside `Phoenix Performance LLC`). |

## 4. What we tested ourselves

We ran two measured iterations of `src/register_check.py` against `python client/accept.py register --file results/register_check.csv`:
- **Iteration 1 (normalized laws/dates, loose >=50% party token match):** `14 rows flagged -> 11 of 14 contradictions found, 3 false alarms (PASS)`. Inspection showed all 3 false alarms came from `AGR-8142` (`doc_9159.txt`): the generic word `performance` in `Phoenix Performance LLC` falsely matched body text, hiding the swapped `file` error and triggering 3 cascading `party`/`law`/`date` alarms.
- **Iteration 2 (added primary distinctive-token requirement + >=60% token match + multi-line governing-law regex):** `12 rows flagged -> 12 of 14 contradictions found, 0 false alarms (PASS)` (3 `file`, 4 `law`, 4 `date`, 1 `party`).

## 5. What we chose, and why

We chose **Option B (Iteration 2)**: canonicalize every field into a standard representation before comparing, require the primary distinctive token for party matching, and short-circuit downstream `party`/`law`/`date` checks once a `file` is proven missing or swapped. This achieved **12 of 14 contradictions found with 0 false alarms** (beating the client's `>= 10` and `<= 5` limits) with zero LLM calls and zero PII risk.

## 6. What we gave up, and what would change our mind

We gave up catching the last 2 of 14 subtle contradictions (such as parent-vs-subsidiary entity differences that share the same primary brand name, or secondary signature-vs-effective date subtleties) in exchange for 100% precision (`0` false alarms). We would add an explicit legal-entity suffix / parent-subsidiary comparator or a targeted effective-date extractor if the desk wanted higher recall on entity structure and was willing to tolerate 1–2 false alarms for manual review.

## 7. Who

| | Member |
|---|---|
| Whose idea was the option we chose? | Arsum Javaid (Data Owner) |
| Who argued for another option, and which one? | Considered stricter exact party matching (Option A) and LLM-based register verification (Option C); rejected Option C to keep register data inside the trust boundary |
| Who decided? | Arsum Javaid (Data Owner) |
| Who reviewed this record? | Harshal Patil (Retrieval Owner — designated Staging PR reviewer) |

## 8. The answer in 60 seconds

To separate real register contradictions from one fact written two ways, we normalize each of the four fields before comparing in `src/register_check.py`: 27 governing-law spellings map to canonical jurisdictions, 9 date formats plus Excel serial numbers parse to `YYYY-MM-DD` while tolerating contract OCR glitches like `20t h` and `JANAURY`, filename case and missing `.txt` extensions normalize before lookup, and party matching strips corporate suffixes while requiring the primary distinctive token. We also short-circuit downstream checks when a `FILE_REF` is missing or swapped (as with `AGR-9075` and `AGR-8142`), because our first iteration proved that missing a swapped file caused all 3 of our initial false alarms (`11/14`, 3 false alarms). After tightening party matching and multi-line law extraction, `accept.py register` jumped to **12 of 14 contradictions found and 0 false alarms** with zero LLM calls. The trade-off is leaving 2 subtle edge cases unflagged to keep precision at 100%, which we would revisit only if counsel preferred higher recall with manual review.
