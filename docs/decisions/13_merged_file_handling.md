# Decision 13: Should a merged two-agreement file (`doc_3147.txt`) be split on disk or kept intact with logical section boundaries?

| | |
|---|---|
| Owner | Arsum Javaid, Data Owner |
| Kind | Argue |
| Belongs to | Requirements R1, R2, R3 — Data-to-Retrieval interface |
| Status | decided on 2026-12-29 |

## 1. Why it matters to the desk

Our data audit discovered that `contracts/doc_3147.txt` (7,901 words, longest file in the pack) holds **two distinct agreements concatenated together**: the 2017 Stremick Heritage Foods / Premier Nutrition Manufacturing Agreement (`AGR-1336`, lines 1–299, ending with `IN WITNESS WHEREOF`) followed by its 2018 Amendment No. 2 (`AGR-5619`, lines 302–436, ending with a second `IN WITNESS WHEREOF`). Both register rows point to `doc_3147.txt`. Handling this badly either breaks client quote verification or mixes amended terms with base-agreement terms.

## 2. Options we considered

| Option | What it would cost |
|---|---|
| Option A: Split `doc_3147.txt` on disk into two new filenames (e.g., `doc_3147_base.txt` and `doc_3147_amend2.txt`) | Clean separation per agreement, **but breaks `client/accept.py check`** (`file doc_3147_base.txt is not a text file of the pack`) unless every downstream citations writer re-maps filenames back to `doc_3147.txt`. |
| Option B: Ignore the merge completely and index `doc_3147.txt` as one undifferentiated blob | Zero extra code, but questions on `AGR-1336` can retrieve passages from Amendment No. 2 (`AGR-5619`) and vice versa; also breaks R2 register checks because `AGR-1336` has California governing law while `AGR-5619` has `n/a`. |
| Option C: Keep `doc_3147.txt` intact on disk under its original pack filename, record `is_merged: true` and `merged_split_line` in `ingest_report.json` / `agreement_mapping.json`, and slice logically by section during R2 and R3 | Preserves 100% `accept.py` filename compatibility while giving both `register_check.py` and Harshal's `Retriever` (`where={"section": agreement_id}`) clean separation between `AGR-1336` and `AGR-5619`. |

## 3. What we read

| Source, with its link | What we read or tried there | What we took from it |
|---|---|---|
| `client/accept.py` (`quote_in_file`) | Checked how cited filenames are validated against `client/quote_index.bin` | `accept.py` strictly requires `cite["file"]` to match an original pack filename (`doc_3147.txt`). Invented split filenames always fail. |
| `data/clean/contracts/doc_3147.txt` | Audited `IN WITNESS WHEREOF` blocks and headings inside `doc_3147.txt` | Confirmed exact split boundary where `AMENDMENT NO. 2` begins after the first `IN WITNESS WHEREOF` block. |
| `src/retrieve.py` (on `Retrieval_Owner` branch) | Verified how Retrieval consumes `is_merged` from `agreement_mapping.json` | Confirmed `Retriever` filters Chroma with `{"$and": [{"file": record["file"]}, {"section": agreement_id}]}` whenever `record.get("is_merged")` is `True`. |

## 4. What we tested ourselves

- Ran `python src/ingest.py`: detected `doc_3147.txt` as the sole merged file (`merged_files: ['doc_3147.txt']`), recorded `is_merged: true` for both `AGR-1336` and `AGR-5619` in `agreement_mapping.json`, and verified 3 sampled quotes from `doc_3147.txt` passed `client/accept.py check` (0 missing quotes).
- Ran `python src/register_check.py` using logical slicing (`[:split_idx]` for `AGR-1336`, `[split_idx:]` for `AGR-5619`): `AGR-1336` matched California governing law and July 1, 2017 cleanly, while `AGR-5619` avoided falsely inheriting `AGR-1336`'s governing law (`0` false alarms on `doc_3147.txt`).

## 5. What we chose, and why

We chose **Option C**: keep `doc_3147.txt` intact on disk under its original pack filename, expose `is_merged` and `merged_split_line` in metadata, and slice logically by agreement ID during indexing, retrieval (`section` metadata filter), and register verification. This satisfies both legal separation between base agreement and amendment and strict `accept.py` filename verification.

## 6. What we gave up, and what would change our mind

We gave up a strict 1-to-1 invariant between `clean_contract_files` (40) and `unique_agreements` (41), which means downstream modules must check `is_merged` instead of assuming one file equals one agreement. If the client's verifier supported virtual sub-document IDs (or if a future batch contained 10+ agreements merged inside one multi-contract PDF bundle), we would split into sub-documents on disk while storing an explicit `citation_file` metadata field pointing back to the original source filename.

## 7. Who

| | Member |
|---|---|
| Whose idea was the option we chose? | Arsum Javaid (Data Owner) & Harshal Patil (Retrieval Owner) |
| Who argued for another option, and which one? | Evaluated Option A (splitting on disk) before checking `accept.py`'s `quote_index.bin` filename lookup |
| Who decided? | Arsum Javaid (Data Owner) |
| Who reviewed this record? | Harshal Patil (Retrieval Owner — designated Staging PR reviewer) |

## 8. The answer in 60 seconds

During our data audit, we found that `doc_3147.txt` actually concatenates two agreements—a 2017 Manufacturing Agreement (`AGR-1336`) and its 2018 Amendment No. 2 (`AGR-5619`). Splitting it into two new files on disk would break `client/accept.py`, which strictly validates cited filenames against the original pack names in `quote_index.bin`. Ignoring the merge, on the other hand, mixes clauses across two different agreements and breaks register checks. So we kept `doc_3147.txt` intact on disk, flagged `is_merged: true` with its exact split line in `ingest_report.json` and `agreement_mapping.json`, and slice logically by section in both `register_check.py` (0 false alarms) and Harshal's Chroma `Retriever` (`section == agreement_id`). The trade-off is maintaining a 40-file-to-41-agreement mapping; if future batches merged many unrelated contracts per file, we'd split on disk with a separate `citation_file` attribute.
