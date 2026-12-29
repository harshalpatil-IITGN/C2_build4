# Decision 1: Which files of the pack never reach the index, and by what rule?

| | |
|---|---|
| Owner | Arsum Javaid, Data Owner |
| Kind | Settle |
| Belongs to | Requirement R1, link A of the pipeline drawing |
| Status | decided on 2026-12-28 |

## 1. Why it matters to the desk

If junk files, duplicates, unexecuted drafts, or internal circulars reach the vector/BM25 index, the assistant can cite an unexecuted draft instead of the signed agreement, leak internal Partner Desk personal data from `doc_6592.txt` to a hosted model (violating Counsel's trust boundary), or waste top-k retrieval slots on duplicate copies. Conversely, dropping valid agreements that are merely dirty (bad encoding, HTML markup, nested zip, truncated ending, or merged amendment) would cause false declines on real partner questions.

## 2. Options we considered

| Option | What it would cost |
|---|---|
| Option A: Index every `.txt` file under `contracts/` as-is (only skipping non-`.txt` files) | Zero filtering code, but indexes 0-byte `doc_3984.txt`, internal circular `doc_6592.txt` (PII leak risk), exact duplicate `doc_1633.txt`, and unexecuted draft `doc_6887.txt` — hurting precision and risking PII failure. |
| Option B: Rule-based exclusion of junk, empty, non-agreement, exact duplicate, and near-duplicate draft files — while keeping and repairing dirty, nested, truncated, and merged agreements | Small deterministic filter in `src/ingest.py`, reproducible from the zip with zero manual file edits; keeps 40 clean files (all 41 agreements) and logs all 7 exclusions in `data/clean/ingest_report.json`. |
| Option C: Exclude every anomalous file — including truncated (`doc_4857.txt`), merged (`doc_3147.txt`), and unlinked (`doc_1697.txt`) contracts | Too aggressive: removes 3 real agreements (~7% of corpus) whose intact clauses are still answerable and needed by the desk. |

## 3. What we read

| Source, with its link | What we read or tried there | What we took from it |
|---|---|---|
| `Build4_Project_Brief.pdf` (pp. 7–11, R1 & Pipeline Link A) | Requirements for clean corpus rebuild, trust boundary, and quote verification | Only real agreements may be quoted; `doc_6592.txt` and OS junk must never enter the index; no file may be edited by hand. |
| `client/README.md` & `client/accept.py` (`quote_in_file`) | Checked how `accept.py` validates cited filenames and 5-word runs against `quote_index.bin` | Cited filenames must match original pack basenames (`doc_xxxx.txt`), so merged `doc_3147.txt` must keep its original filename rather than being split into invented names. |
| `handover/partner_desk_handover.zip -> SOURCE_AND_LICENCE.md` | Confirmed what synthetic damage was introduced to the 41 CUAD contracts | Confirmed that duplicates, drafts, non-contract text, encoding/layout issues, cut files, and merged files are intentional test conditions to handle in code. |

## 4. What we tested ourselves

Ran `python src/ingest.py` on `handover/partner_desk_handover.zip` (47 entries scanned including `scan_batch_2019.zip`). The rules excluded exactly **7 entries** (`Thumbs.db` x2, `~$doc_5288.txt`, `doc_3984.txt`, `doc_6592.txt`, `doc_1633.txt`, `doc_6887.txt`) and kept **40 clean contract files** (1,184 to 7,901 words; median 3,142 words). Running `python client/accept.py check` on 120 sampled quotes (start, middle, end of all 40 kept files) passed **120 / 120 (0 missing quotes)**, and 3 damaged passages (HTML in `doc_5156.txt`, page header in `doc_1707.txt`, hyphen break in `doc_7140.txt`) moved from **3/3 FAIL** (42%, 57%, 73%) raw to **3/3 PASS** after ingest.

## 5. What we chose, and why

We chose **Option B**: deterministic rule-based exclusion in `src/ingest.py` applied in five explicit checks: (1) OS/editor junk (`Thumbs.db`, `~$*`, non-`.txt`), (2) 0-byte empty files, (3) non-agreement internal circulars (`INTERNAL CIRCULAR` header), (4) exact SHA-256 duplicates (keeping the register-referenced copy, `doc_7080.txt` over `doc_1633.txt`), and (5) near-duplicate drafts (5-word Jaccard >= 0.90 with `DRAFT ... NOT FOR EXECUTION`, keeping `doc_3142.txt` over `doc_6887.txt`). Dirty but real contracts — including nested-zip files, truncated `doc_4857.txt`, merged `doc_3147.txt`, and unlinked `doc_1697.txt` — are repaired, flagged in `ingest_report.json`, and indexed.

## 6. What we gave up, and what would change our mind

We gave up pure zero-assumption simplicity and rely on heuristic header patterns for detecting non-agreement circulars and drafts (a new internal memo with a different heading format could slip through). We would switch to a stricter classifier or allowlist check if a future handover batch introduced non-agreement documents without circular/draft headings, or if duplicate tie-breaking ever faced two conflicting register references.

## 7. Who

| | Member |
|---|---|
| Whose idea was the option we chose? | Arsum Javaid (Data Owner) |
| Who argued for another option, and which one? | Team reviewed whether to split `doc_3147.txt` into two files vs. keep one filename with merge metadata; kept one filename to satisfy `accept.py` filename checks |
| Who decided? | Arsum Javaid (Data Owner) |
| Who reviewed this record? | Harshal Patil (Retrieval Owner — designated Staging PR reviewer) |

## 8. The answer in 60 seconds

In `src/ingest.py`, we scan all 47 entries in the handover zip—including the nested `scan_batch_2019.zip`—and exclude exactly 7 entries using five deterministic rules: OS/Office junk (`Thumbs.db` x2, `~$doc_5288.txt`), zero-byte empty files (`doc_3984.txt`), non-agreement internal circulars (`doc_6592.txt`, which also poses a PII risk), exact SHA-256 duplicates (dropping `doc_1633.txt` because the register points to `doc_7080.txt`), and near-duplicate drafts with Jaccard >= 0.90 (dropping `doc_6887.txt` in favor of executed `doc_3142.txt`). We keep and clean all 40 remaining files—covering all 41 agreements, since `doc_3147.txt` merges an agreement and Amendment No. 2—and flag truncated (`doc_4857.txt`) and merged files in metadata rather than dropping them. Checking 120 quotes across all 40 cleaned files via `accept.py check` passed 120 out of 120, and repaired HTML, page-header, and hyphen-break passages moved from 42–73% raw match to 100% pass. The trade-off is that circular/draft detection relies on header rules, which we would tighten with a document-type classifier if unseen memo formats arrived.
