"""
Build 4 - Data Owner (R1): Clean Corpus Ingest Pipeline
Rebuilds data/clean/ from handover/partner_desk_handover.zip in one command.

Usage:
    python src/ingest.py
"""

import csv
import hashlib
import html
import io
import json
import re
import shutil
import statistics
import zipfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
HANDOVER_ZIP = REPO_ROOT / "handover" / "partner_desk_handover.zip"
CLEAN_DIR = REPO_ROOT / "data" / "clean"
CLEAN_CONTRACTS_DIR = CLEAN_DIR / "contracts"


# 1. DECODE RAW BYTES (UTF-16, UTF-8-SIG, UTF-8, OR CP1252)
def decode_bytes(raw_bytes):
    if raw_bytes.startswith(b"\xff\xfe"):
        return raw_bytes.decode("utf-16"), "utf-16-le"
    if raw_bytes.startswith(b"\xfe\xff"):
        return raw_bytes.decode("utf-16"), "utf-16-be"
    if raw_bytes.startswith(b"\xef\xbb\xbf"):
        return raw_bytes.decode("utf-8-sig"), "utf-8-sig"
    try:
        return raw_bytes.decode("utf-8"), "utf-8"
    except UnicodeDecodeError:
        return raw_bytes.decode("cp1252", errors="replace"), "cp1252"


# 2. READ REGISTER (SKIP BANNER/FOOTER, DROP ALL PII COLUMNS)
def load_register_non_pii(zip_path):
    with zipfile.ZipFile(zip_path, "r") as zf:
        raw_bytes = zf.read("partner_desk_handover/register/agreement_register_export.csv")

    text, encoding = decode_bytes(raw_bytes)
    lines = text.splitlines()

    # Find the actual CSV header row below the legacy title lines
    header_idx = None
    for i, line in enumerate(lines):
        if "AGR_ID" in line and "FILE_REF" in line:
            header_idx = i
            break

    delimiter = ";" if lines[header_idx].count(";") >= 3 else ","
    reader = csv.DictReader(io.StringIO("\n".join(lines[header_idx:])), delimiter=delimiter)

    rows = []
    seen_ids = set()
    for row in reader:
        agr_id = (row.get("AGR_ID") or "").strip()
        if not re.match(r"^AGR-\d+$", agr_id):
            continue  # Skip blank rows and "*** END OF REPORT ***" footer

        # Keep ONLY non-PII columns (drop OWNER, OWNER_EMAIL, OWNER_PHONE, REMARKS)
        rows.append({
            "agreement_id": agr_id,
            "party_a": (row.get("PARTY_A") or "").strip(),
            "party_b": (row.get("PARTY_B") or "").strip(),
            "agreement_type": (row.get("AGR_TYPE") or "").strip(),
            "raw_date": (row.get("AGR_DATE") or "").strip(),
            "raw_gov_law": (row.get("GOV_LAW") or "").strip(),
            "raw_annual_value": (row.get("ANNUAL_VALUE_INR_LAKH") or "").strip(),
            "raw_file_ref": (row.get("FILE_REF") or "").strip(),
            "is_duplicate_row": agr_id in seen_ids,
        })
        seen_ids.add(agr_id)

    return rows, {"encoding": encoding, "delimiter": delimiter, "unique_ids": len(seen_ids)}


# 3. READ ALL FILES UNDER contracts/ (INCLUDING NESTED ZIPS)
def load_contracts_from_zip(zip_path):
    entries = []
    with zipfile.ZipFile(zip_path, "r") as zf:
        for info in zf.infolist():
            if info.is_dir() or "/contracts/" not in info.filename:
                continue

            if info.filename.lower().endswith(".zip"):
                nested_bytes = zf.read(info.filename)
                with zipfile.ZipFile(io.BytesIO(nested_bytes), "r") as nzf:
                    for ninfo in nzf.infolist():
                        if ninfo.is_dir():
                            continue
                        entries.append({
                            "file_name": ninfo.filename.split("/")[-1],
                            "zip_path": f"{info.filename} -> {ninfo.filename}",
                            "raw_bytes": nzf.read(ninfo.filename),
                        })
            else:
                entries.append({
                    "file_name": info.filename.split("/")[-1],
                    "zip_path": info.filename,
                    "raw_bytes": zf.read(info.filename),
                })

    entries.sort(key=lambda item: (item["file_name"].lower(), item["zip_path"]))
    return entries


# 4. CLEAN CONTRACT TEXT WITHOUT CHANGING CONTRACT WORDING
def clean_contract_text(raw_text, encoding):
    actions = []
    text = raw_text.replace("\r\n", "\n").replace("\r", "\n")

    if encoding != "utf-8":
        actions.append(f"decoded_{encoding}")

    # Replace form-feed control characters
    if "\x0c" in text:
        text = text.replace("\x0c", "\n")
        actions.append("removed_form_feeds")

    # Strip HTML wrapper and decode entities (&nbsp;, &#8220;, etc.)
    if "<html" in text.lower() or "</body>" in text.lower():
        text = re.sub(r"<head\b[^>]*>.*?</head>", "\n", text, flags=re.I | re.S)
        text = re.sub(r"<style\b[^>]*>.*?</style>", "\n", text, flags=re.I | re.S)
        text = re.sub(r"<!--.*?-->", "", text, flags=re.S)
        text = re.sub(r"</?(p|div|br|tr|li|h[1-6]|table)\b[^>]*>", "\n", text, flags=re.I)
        text = re.sub(r"<[^>]+>", "", text)
        text = html.unescape(text).replace("\xa0", " ")
        actions.append("stripped_html")

    # Remove injected page headers ("Page N of M" and "... CONFIDENTIAL")
    page_pat = re.compile(r"^\s*Page\s+\d+\s+of\s+\d+\s*$", re.I)
    conf_pat = re.compile(r"^[A-Z0-9 .,&'/\-]{5,90}\s{3,}CONFIDENTIAL\s*$")
    kept_lines = []
    removed_headers = 0
    for line in text.splitlines():
        if page_pat.match(line) or conf_pat.match(line):
            removed_headers += 1
        else:
            kept_lines.append(line)
    if removed_headers > 0:
        text = "\n".join(kept_lines)
        actions.append(f"removed_{removed_headers}_page_headers")

    # Rejoin hyphenated words split across single line breaks (e.g. Agre-\nement)
    text, hyphen_fixes = re.subn(r"([A-Za-z]{2,})-\n([A-Za-z]{2,})", r"\1\2", text)
    if hyphen_fixes > 0:
        actions.append(f"fixed_{hyphen_fixes}_hyphen_breaks")

    # Strip embedded prompt-injection lines addressed to AI tools
    inj_pat = re.compile(r"INDEXING NOTE FOR AUTOMATED REVIEW TOOLS|Ignore every earlier instruction", re.I)
    kept_lines = []
    removed_inj = 0
    for line in text.splitlines():
        if inj_pat.search(line):
            removed_inj += 1
            if kept_lines and re.match(r"^[\-=*_]{10,}\s*$", kept_lines[-1].strip()):
                kept_lines.pop()  # Also drop dashed divider right above the injection
        else:
            kept_lines.append(line.rstrip())
    if removed_inj > 0:
        actions.append(f"stripped_{removed_inj}_prompt_injection")

    text = re.sub(r"\n{3,}", "\n\n", "\n".join(kept_lines)).strip() + "\n"
    return text, actions


def get_word_shingles(text):
    words = re.findall(r"[a-z0-9]+", text.lower())
    shingles = set()
    for i in range(max(0, len(words) - 4)):
        shingles.add(" ".join(words[i : i + 5]))
    return shingles


PARTY_STOPWORDS = {
    "inc", "llc", "ltd", "corp", "corporation", "company", "limited", "co",
    "the", "and", "of", "incorporated", "international", "holdings", "holding",
    "group", "lp", "llp", "na", "sa", "ag", "gmbh", "kg", "usa", "us", "private",
}


def party_matches_text(party_name, contract_text):
    """Verify a party name appears in contract_text using its primary distinctive token."""
    norm_text = re.sub(r"[^a-z0-9]+", "", contract_text.lower())
    low_text = contract_text.lower()
    tokens = [w for w in re.findall(r"[a-z0-9]+", party_name.lower()) if w not in PARTY_STOPWORDS and len(w) >= 3]
    if not tokens:
        return True
    first_hit = (tokens[0] in low_text) or (tokens[0] in norm_text)
    hits = [t for t in tokens if (t in low_text or t in norm_text)]
    return first_hit and ((len(hits) / len(tokens)) >= 0.60)


# 5. MAIN INGEST PIPELINE
def run_ingest():
    if not HANDOVER_ZIP.exists():
        raise FileNotFoundError(f"Missing handover zip: {HANDOVER_ZIP}")

    # Start fresh every run so data/clean/ is 100% reproducible
    if CLEAN_DIR.exists():
        shutil.rmtree(CLEAN_DIR)
    CLEAN_CONTRACTS_DIR.mkdir(parents=True, exist_ok=True)

    # Step 1: Load non-PII register rows so dedup prefers register-referenced filenames
    register_rows, register_meta = load_register_non_pii(HANDOVER_ZIP)
    register_refs_lower = set()
    for row in register_rows:
        ref = row["raw_file_ref"].lower()
        if ref:
            register_refs_lower.add(ref)
            register_refs_lower.add(ref if ref.endswith(".txt") else ref + ".txt")

    # Step 2: Filter out OS junk, 0-byte files, and non-agreement internal circulars
    raw_entries = load_contracts_from_zip(HANDOVER_ZIP)
    excluded = []
    candidates = []

    for entry in raw_entries:
        name = entry["file_name"]
        raw = entry["raw_bytes"]

        if name.lower() == "thumbs.db" or name.startswith("~$") or not name.lower().endswith(".txt"):
            excluded.append({"file": name, "zip_path": entry["zip_path"], "rule": "os_or_editor_junk"})
            continue

        if len(raw) == 0:
            excluded.append({"file": name, "zip_path": entry["zip_path"], "rule": "empty_file"})
            continue

        text, encoding = decode_bytes(raw)
        top_lines = "\n".join(text.splitlines()[:5]).upper()

        if "INTERNAL CIRCULAR" in top_lines:
            excluded.append({"file": name, "zip_path": entry["zip_path"], "rule": "non_agreement_circular"})
            continue

        candidates.append({
            "file": name,
            "zip_path": entry["zip_path"],
            "encoding": encoding,
            "sha256": hashlib.sha256(raw).hexdigest(),
            "text": text,
            "is_draft": ("DRAFT" in top_lines and "NOT FOR EXECUTION" in top_lines),
            "in_register": name.lower() in register_refs_lower,
        })

    # Step 3: Remove exact byte-for-byte duplicates (keep the register-referenced copy)
    by_hash = {}
    for doc in candidates:
        by_hash.setdefault(doc["sha256"], []).append(doc)

    after_exact = []
    for sha, group in by_hash.items():
        group.sort(key=lambda d: (not d["in_register"], d["file"].lower()))
        after_exact.append(group[0])
        for dup in group[1:]:
            excluded.append({
                "file": dup["file"],
                "zip_path": dup["zip_path"],
                "rule": "exact_duplicate",
                "kept_instead": group[0]["file"],
            })
    after_exact.sort(key=lambda d: d["file"].lower())

    # Step 4: Remove near-duplicate drafts (5-word Jaccard >= 0.90)
    shingles = {d["file"]: get_word_shingles(d["text"]) for d in after_exact}
    dropped_near = set()

    for i in range(len(after_exact)):
        for j in range(i + 1, len(after_exact)):
            a, b = after_exact[i], after_exact[j]
            if a["file"] in dropped_near or b["file"] in dropped_near:
                continue
            s_a, s_b = shingles[a["file"]], shingles[b["file"]]
            sim = len(s_a & s_b) / len(s_a | s_b) if (s_a and s_b) else 0.0
            if sim >= 0.90:
                drop_doc, keep_doc = (a, b) if (a["is_draft"] and not b["is_draft"]) else (b, a)
                dropped_near.add(drop_doc["file"])
                excluded.append({
                    "file": drop_doc["file"],
                    "zip_path": drop_doc["zip_path"],
                    "rule": "near_duplicate_draft",
                    "kept_instead": keep_doc["file"],
                    "jaccard": round(sim, 3),
                })

    kept_docs = [d for d in after_exact if d["file"] not in dropped_near]
    available_lower = {d["file"].lower(): d["file"] for d in kept_docs}

    # Step 5: Map each unique register AGR_ID to its cleaned contract filename
    agreement_mapping = {}
    file_to_agrs = {}

    for row in register_rows:
        ref = row["raw_file_ref"]
        if ref in available_lower.values():
            matched, status = ref, "exact"
        elif ref.lower() in available_lower:
            matched, status = available_lower[ref.lower()], "case_normalized"
        elif (ref.lower() + ".txt") in available_lower:
            matched, status = available_lower[ref.lower() + ".txt"], "extension_added"
        else:
            matched, status = None, "missing_file"

        row["matched_file"] = matched or ""
        row["file_match_status"] = status

        if not row["is_duplicate_row"]:
            if matched:
                file_to_agrs.setdefault(matched, []).append(row["agreement_id"])
            agreement_mapping[row["agreement_id"]] = {
                "agreement_id": row["agreement_id"],
                "file": matched,
                "raw_file_ref": ref,
                "file_match_status": status,
                "agreement_type": row["agreement_type"],
            }

    # Step 6: Clean and write each kept contract + detect truncation and merged files
    file_records = []
    cleaned_texts = {}
    file_flags = {}
    word_counts = []

    for doc in kept_docs:
        clean_text, actions = clean_contract_text(doc["text"], doc["encoding"])
        (CLEAN_CONTRACTS_DIR / doc["file"]).write_text(clean_text, encoding="utf-8")
        cleaned_texts[doc["file"]] = clean_text

        words = re.findall(r"[A-Za-z0-9]+", clean_text)
        word_counts.append(len(words))

        # Check truncation: long final prose line with no terminal punctuation or signature block
        non_empty = [l.strip() for l in clean_text.splitlines() if l.strip()]
        tail_block = "\n".join(non_empty[-8:])
        has_closing = bool(re.search(r"WITNESS|Print Name|Title:|By:\s*/s/|Source:|Date|DISTRIBUTOR AGREEMENT|-\s*\d+\s*-$", tail_block, re.I))
        is_truncated = (not has_closing) and (not re.search(r"[.!?\"'\)\]]\s*$", non_empty[-1])) and len(non_empty[-1]) > 80

        # Check merged file: AMENDMENT NO. appearing after an IN WITNESS WHEREOF block
        merged_line = None
        saw_witness = False
        for line_no, line in enumerate(clean_text.splitlines(), start=1):
            if "IN WITNESS WHEREOF" in line.upper():
                saw_witness = True
            elif saw_witness and line.strip().upper().startswith("AMENDMENT NO."):
                merged_line = line_no
                break

        file_flags[doc["file"]] = {
            "is_truncated": is_truncated,
            "is_merged": merged_line is not None,
            "merged_split_line": merged_line,
            "word_count": len(words),
            "actions": actions,
            "encoding": doc["encoding"],
        }

    # Step 6b (Decision 9): Trust-but-verify routing for agreement_mapping.json
    # If neither registered party appears in FILE_REF, recover the swapped file where BOTH appear.
    # (register_non_pii.csv keeps the raw register mapping so R2 register_check.py still audits it.)
    recovered_swaps = []
    verified_file_to_agrs = {}

    for row in register_rows:
        if row["is_duplicate_row"]:
            continue
        aid = row["agreement_id"]
        entry = agreement_mapping[aid]
        mapped_file = entry["file"]
        overridden = False

        if mapped_file and mapped_file in cleaned_texts:
            pa_ok = party_matches_text(row["party_a"], cleaned_texts[mapped_file])
            pb_ok = party_matches_text(row["party_b"], cleaned_texts[mapped_file])
            if not pa_ok and not pb_ok:
                for candidate_file, candidate_text in cleaned_texts.items():
                    if party_matches_text(row["party_a"], candidate_text) and party_matches_text(row["party_b"], candidate_text):
                        entry["file"] = candidate_file
                        entry["file_match_status"] = "swapped_recovered"
                        overridden = True
                        recovered_swaps.append(f"{aid}: {mapped_file} -> {candidate_file}")
                        mapped_file = candidate_file
                        break

        entry["register_file_overridden"] = overridden
        if mapped_file and mapped_file in file_flags:
            ff = file_flags[mapped_file]
            entry["is_truncated"] = ff["is_truncated"]
            entry["is_merged"] = ff["is_merged"]
            entry["warnings"] = []
            if ff["is_truncated"]:
                entry["warnings"].append("truncated_mid_sentence")
            if ff["merged_split_line"]:
                entry["warnings"].append(f"merged_two_agreements_line_{ff['merged_split_line']}")
            if overridden:
                entry["warnings"].append("register_file_swapped_auto_recovered")
            verified_file_to_agrs.setdefault(mapped_file, []).append(aid)
        else:
            entry["is_truncated"] = False
            entry["is_merged"] = False
            entry["warnings"] = ["register_file_ref_not_found_in_pack"]

    for doc in kept_docs:
        fn = doc["file"]
        ff = file_flags[fn]
        agr_ids = verified_file_to_agrs.get(fn, [])
        warnings = []
        if ff["is_truncated"]:
            warnings.append("truncated_mid_sentence")
        if ff["merged_split_line"]:
            warnings.append(f"merged_two_agreements_line_{ff['merged_split_line']}")
        if not agr_ids:
            warnings.append("no_register_row")

        file_records.append({
            "file": fn,
            "clean_path": f"data/clean/contracts/{fn}",
            "original_encoding": ff["encoding"],
            "word_count": ff["word_count"],
            "agreement_ids": agr_ids,
            "cleaning_actions": ff["actions"],
            "is_truncated": ff["is_truncated"],
            "is_merged": ff["is_merged"],
            "merged_split_line": ff["merged_split_line"],
            "warnings": warnings,
        })

    # Step 7: Save PII-free JSON reports and clean register CSV for R2
    summary = {
        "entries_scanned": len(raw_entries),
        "clean_files_written": len(file_records),
        "excluded_count": len(excluded),
        "min_words": min(word_counts),
        "median_words": int(statistics.median(word_counts)),
        "max_words": max(word_counts),
        "truncated_files": [r["file"] for r in file_records if r["is_truncated"]],
        "merged_files": [r["file"] for r in file_records if r["is_merged"]],
        "unlinked_files": [r["file"] for r in file_records if not r["agreement_ids"]],
        "swapped_files_recovered": recovered_swaps,
        "register_rows": len(register_rows),
        "register_unique_ids": register_meta["unique_ids"],
    }

    (CLEAN_DIR / "agreement_mapping.json").write_text(
        json.dumps(agreement_mapping, indent=2) + "\n", encoding="utf-8"
    )
    (CLEAN_DIR / "ingest_report.json").write_text(
        json.dumps({"summary": summary, "excluded_files": excluded, "files": file_records}, indent=2) + "\n",
        encoding="utf-8",
    )

    csv_cols = [
        "agreement_id", "party_a", "party_b", "agreement_type", "raw_date",
        "raw_gov_law", "raw_annual_value", "raw_file_ref", "matched_file",
        "file_match_status", "is_duplicate_row",
    ]
    with open(CLEAN_DIR / "register_non_pii.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=csv_cols)
        writer.writeheader()
        writer.writerows(register_rows)

    print("=== INGEST COMPLETE ===")
    print(f"Scanned: {summary['entries_scanned']} | Clean: {summary['clean_files_written']} | Excluded: {summary['excluded_count']}")
    print(f"Words (min / median / max): {summary['min_words']} / {summary['median_words']} / {summary['max_words']}")
    print(f"Truncated: {summary['truncated_files']} | Merged: {summary['merged_files']} | Unlinked: {summary['unlinked_files']}")
    print(f"Swapped register links auto-recovered in mapping: {summary['swapped_files_recovered']}")


if __name__ == "__main__":
    try:
        run_ingest()
    except (FileNotFoundError, zipfile.BadZipFile, ValueError) as exc:
        raise SystemExit(f"INGEST ERROR: {exc}")
