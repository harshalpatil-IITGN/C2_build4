"""
Build 4 - Data Owner (R2): Register vs. Agreement Contradiction Checker
Reads data/clean/register_non_pii.csv and data/clean/contracts/*.txt,
normalizes format variations (dates, governing-law aliases, party suffixes,
filename casing), and writes real contradictions to results/register_check.csv.

Usage:
    python src/register_check.py
    python client/accept.py register --file results/register_check.csv
"""

import csv
import re
from datetime import datetime, timedelta
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
CLEAN_DIR = REPO_ROOT / "data" / "clean"
CLEAN_CONTRACTS = CLEAN_DIR / "contracts"
REGISTER_CSV = CLEAN_DIR / "register_non_pii.csv"
OUTPUT_CSV = REPO_ROOT / "results" / "register_check.csv"

# 1. CANONICAL MAPS FOR GOVERNING LAW AND PARTY SUFFIXES (DECISION 5)
LAW_ALIASES = {
    "ca": "california", "calif.": "california", "calif": "california",
    "california": "california", "state of california": "california",
    "ny": "new york", "new york": "new york", "new york (us)": "new york",
    "state of new york": "new york",
    "tx": "texas", "texas": "texas", "state of texas": "texas",
    "de": "delaware", "delaware": "delaware", "state of delaware": "delaware",
    "fl": "florida", "florida": "florida", "state of florida": "florida",
    "il": "illinois", "illinois": "illinois", "state of illinois": "illinois",
    "in": "indiana", "indiana": "indiana", "state of indiana": "indiana",
    "oh": "ohio", "ohio": "ohio", "state of ohio": "ohio",
    "tn": "tennessee", "tennessee": "tennessee", "state of tennessee": "tennessee",
    "ar": "arkansas", "arkansas": "arkansas", "state of arkansas": "arkansas",
    "co": "colorado", "colorado": "colorado", "state of colorado": "colorado",
    "va": "virginia", "virginia": "virginia", "commonwealth of virginia": "virginia",
    "ma": "massachusetts", "massachusetts": "massachusetts",
    "nv": "nevada", "nevada": "nevada",
    "nj": "new jersey", "new jersey": "new jersey",
    "pa": "pennsylvania", "pennsylvania": "pennsylvania",
    "ga": "georgia", "georgia": "georgia",
    "mn": "minnesota", "minnesota": "minnesota",
    "mi": "michigan", "michigan": "michigan",
    "wa": "washington", "washington": "washington",
    "nc": "north carolina", "north carolina": "north carolina",
    "israel": "israel", "state of israel": "israel",
    "malaysia": "malaysia",
    "germany": "germany", "federal republic of germany": "germany", "german": "germany",
    "quebec": "quebec", "ontario": "ontario", "england": "england",
    "english": "england", "united kingdom": "united kingdom",
    "india": "india", "india (mumbai)": "india",
    "n/a": "none", "": "none",
}

JURISDICTIONS = [
    "california", "new york", "texas", "delaware", "florida", "illinois",
    "indiana", "ohio", "tennessee", "arkansas", "colorado", "virginia",
    "massachusetts", "nevada", "new jersey", "pennsylvania", "georgia",
    "minnesota", "michigan", "washington", "north carolina", "oregon",
    "arizona", "connecticut", "maryland", "utah", "wisconsin", "missouri",
    "israel", "malaysia", "germany", "german", "quebec", "ontario",
    "england", "english", "united kingdom", "india", "singapore", "hong kong",
]

PARTY_STOPWORDS = {
    "inc", "llc", "ltd", "corp", "corporation", "company", "limited", "co",
    "the", "and", "of", "incorporated", "international", "holdings", "holding",
    "group", "lp", "llp", "na", "sa", "ag", "gmbh", "kg", "usa", "us", "private",
    "partners", "partnership", "enterprise", "enterprises",
}


# 2. DATE PARSING AND NORMALIZATION
def parse_register_date(raw_date):
    """Convert any of the register's date formats (including Excel serials) to YYYY-MM-DD."""
    text = raw_date.strip()
    if not text or text.lower() in ("not captured", "n/a", "none"):
        return None

    # Handle Excel serial dates (e.g. 43524 -> 2019-03-01)
    if re.fullmatch(r"\d{5}", text):
        dt = datetime(1899, 12, 30) + timedelta(days=int(text))
        return dt.strftime("%Y-%m-%d")

    # Strip ordinal suffixes like 20th -> 20
    clean = re.sub(r"\b(\d{1,2})(st|nd|rd|th)\b", r"\1", text, flags=re.I)

    formats = [
        "%Y-%m-%d", "%d/%m/%Y", "%m/%d/%Y", "%d-%b-%y", "%d-%b-%Y",
        "%d %B %Y", "%d %b %Y", "%B %d, %Y", "%b %d, %Y", "%B %d %Y",
    ]
    for fmt in formats:
        try:
            dt = datetime.strptime(clean, fmt)
            if dt.year > 2030:
                dt = dt.replace(year=dt.year - 100)
            return dt.strftime("%Y-%m-%d")
        except ValueError:
            continue

    return None


def date_appears_in_contract(iso_date, contract_text):
    """Return True if iso_date (YYYY-MM-DD) appears in the contract in any standard format."""
    # Fix common OCR glitches in contracts (e.g., "20t h" -> "20th", "JANAURY" -> "JANUARY")
    fixed = re.sub(r"\b(\d{1,2})t\s+h\b", r"\1th", contract_text, flags=re.I)
    fixed = re.sub(r"\bJANAURY\b", "JANUARY", fixed, flags=re.I)
    low = fixed.lower()

    dt = datetime.strptime(iso_date, "%Y-%m-%d")
    y = dt.strftime("%Y")
    y2 = dt.strftime("%y")
    m_num = str(dt.month)
    d_num = str(dt.day)
    m_full = dt.strftime("%B").lower()
    m_abbr = dt.strftime("%b").lower()

    patterns = [
        rf"\b{m_full}\.?\s+0?{d_num}(?:st|nd|rd|th)?,?\s*{y}\b",
        rf"\b{m_abbr}\.?\s+0?{d_num}(?:st|nd|rd|th)?,?\s*{y}\b",
        rf"\b0?{d_num}(?:st|nd|rd|th)?\s+(?:day\s+of\s+)?{m_full},?\s*{y}\b",
        rf"\b0?{d_num}(?:st|nd|rd|th)?\s+(?:day\s+of\s+)?{m_abbr},?\s*{y}\b",
        rf"\b0?{m_num}[/\-\.]0?{d_num}[/\-\.](?:{y}|{y2})\b",
        rf"\b0?{d_num}[/\-\.]0?{m_num}[/\-\.](?:{y}|{y2})\b",
        rf"\b{y}[/\-\.]0?{m_num}[/\-\.]0?{d_num}\b",
    ]
    ordinal_words = {
        "1": "first", "2": "second", "3": "third", "4": "fourth", "5": "fifth",
        "10": "tenth", "15": "fifteenth", "20": "twentieth", "30": "thirtieth",
    }
    if d_num in ordinal_words:
        patterns.append(rf"\b{ordinal_words[d_num]}\s+day\s+of\s+{m_full},?\s*{y}\b")

    for pat in patterns:
        if re.search(pat, low):
            return True
    return False


def find_contract_effective_date(contract_text):
    """Extract the first explicit date from the opening/closing of the contract as evidence."""
    fixed = re.sub(r"\b(\d{1,2})t\s+h\b", r"\1th", contract_text, flags=re.I)
    window = fixed[:2500]
    date_pat = re.compile(
        r"(?:(?:January|February|March|April|May|June|July|August|September|October|November|December)"
        r"\s+\d{1,2}(?:st|nd|rd|th)?,?\s*\d{4}"
        r"|\d{1,2}(?:st|nd|rd|th)?\s+day\s+of\s+"
        r"(?:January|February|March|April|May|June|July|August|September|October|November|December),?\s*\d{4}"
        r"|\b\d{1,2}/\d{1,2}/\d{2,4}\b)",
        re.I,
    )
    match = date_pat.search(window)
    if match:
        start = max(0, match.start() - 35)
        end = min(len(window), match.end() + 45)
        snippet = " ".join(window[start:end].split())
        return match.group(0), snippet
    return "", ""


# 3. GOVERNING LAW AND PARTY CHECKS
def extract_contract_law(contract_text):
    """
    Search specifically for governing-law clauses (ignoring generic 'applicable laws' compliance text).
    Returns (list_of_canonical_jurisdictions, evidence_snippet).
    """
    law_patterns = [
        r"(?:governed\s+by|governed\s+and\s+construed|construed\s+in\s+accordance\s+with|interpreted\s+(?:and\s+governed\s+)?by)[^.]{0,260}",
        r"laws?\s+of\s+(?:the\s+)?(?:State|Commonwealth|Province|Federal\s+Republic)\s+of\s+[A-Za-z \n]{3,40}",
    ]

    found_jurisdictions = []
    best_snippet = ""

    for pat in law_patterns:
        for match in re.finditer(pat, contract_text, flags=re.I):
            snippet = " ".join(match.group(0).split())
            for j in JURISDICTIONS:
                if re.search(rf"\b{re.escape(j)}\b", snippet, flags=re.I):
                    canon = LAW_ALIASES.get(j, j)
                    if canon not in found_jurisdictions:
                        found_jurisdictions.append(canon)
                    if not best_snippet:
                        best_snippet = snippet[:180]

    return found_jurisdictions, best_snippet


def party_present_in_text(party_name, contract_text):
    """
    Check if the distinctive tokens of party_name appear in contract_text.
    Requires the primary (first) distinctive token AND at least 60% of all
    distinctive tokens, so generic English words like 'performance' alone
    cannot falsely match 'Phoenix Performance LLC'.
    """
    norm_text = re.sub(r"[^a-z0-9]+", "", contract_text.lower())
    low_text = contract_text.lower()
    tokens = [
        w for w in re.findall(r"[a-z0-9]+", party_name.lower())
        if w not in PARTY_STOPWORDS and len(w) >= 3
    ]
    if not tokens:
        return True
    first_hit = (tokens[0] in low_text) or (tokens[0] in norm_text)
    hits = [t for t in tokens if (t in low_text or t in norm_text)]
    return first_hit and ((len(hits) / len(tokens)) >= 0.60)


def get_contract_slice(file_name, agreement_id, all_texts):
    """Return the contract text, slicing doc_3147.txt for AGR-1336 vs AGR-5619."""
    text = all_texts[file_name]
    if file_name == "doc_3147.txt":
        split_idx = text.upper().find("AMENDMENT NO. 2")
        if split_idx != -1:
            if agreement_id == "AGR-1336":
                return text[:split_idx]
            if agreement_id == "AGR-5619":
                return text[split_idx:]
    return text


# 4. MAIN REGISTER CHECK PIPELINE
def run_register_check():
    if not REGISTER_CSV.exists():
        raise FileNotFoundError("Run `python src/ingest.py` first to build data/clean/.")

    # Load all clean contracts into memory
    all_texts = {}
    for path in sorted(CLEAN_CONTRACTS.glob("*.txt")):
        all_texts[path.name] = path.read_text(encoding="utf-8")

    # Load unique register rows
    with open(REGISTER_CSV, encoding="utf-8") as f:
        rows = [r for r in csv.DictReader(f) if r["is_duplicate_row"] != "True"]

    contradictions = []

    for row in rows:
        aid = row["agreement_id"]
        matched_file = row["matched_file"]
        raw_ref = row["raw_file_ref"]
        party_a = row["party_a"]
        party_b = row["party_b"]

        # --- CHECK 1: FILE (missing or swapped agreement file) ---
        if not matched_file or matched_file not in all_texts:
            contradictions.append({
                "agreement_id": aid,
                "field": "file",
                "register_value": raw_ref,
                "contract_value": "NOT FOUND IN PACK",
                "evidence": f"Register FILE_REF '{raw_ref}' does not exist in contracts/ or nested zips.",
            })
            continue

        text = get_contract_slice(matched_file, aid, all_texts)
        pa_ok = party_present_in_text(party_a, text)
        pb_ok = party_present_in_text(party_b, text)

        if not pa_ok and not pb_ok:
            # Neither party appears in the linked file -> wrong/swapped file reference
            actual_file = "unknown"
            for other_name, other_text in all_texts.items():
                if party_present_in_text(party_a, other_text) and party_present_in_text(party_b, other_text):
                    actual_file = other_name
                    break
            contradictions.append({
                "agreement_id": aid,
                "field": "file",
                "register_value": raw_ref,
                "contract_value": actual_file,
                "evidence": f"Neither '{party_a}' nor '{party_b}' appears in {matched_file}; both appear in {actual_file}.",
            })
            continue

        # --- CHECK 2: PARTY (one party in register contradicts the agreement) ---
        if not pa_ok or not pb_ok:
            wrong_party = party_a if not pa_ok else party_b
            opening = " ".join(text[:280].split())
            contradictions.append({
                "agreement_id": aid,
                "field": "party",
                "register_value": wrong_party,
                "contract_value": "not named in agreement",
                "evidence": f"Register lists '{wrong_party}', which does not appear in {matched_file}. Opening: {opening}",
            })

        # --- CHECK 3: GOVERNING LAW ---
        reg_law_raw = row["raw_gov_law"].strip()
        reg_law_canon = LAW_ALIASES.get(reg_law_raw.lower(), reg_law_raw.lower())
        doc_laws, law_snippet = extract_contract_law(text)

        if reg_law_canon != "none" and doc_laws and (reg_law_canon not in doc_laws):
            contradictions.append({
                "agreement_id": aid,
                "field": "law",
                "register_value": reg_law_raw,
                "contract_value": ", ".join(doc_laws),
                "evidence": law_snippet,
            })

        # --- CHECK 4: EFFECTIVE / AGREEMENT DATE ---
        reg_iso = parse_register_date(row["raw_date"])
        if reg_iso and not date_appears_in_contract(reg_iso, text):
            doc_date, date_snippet = find_contract_effective_date(text)
            if doc_date:
                contradictions.append({
                    "agreement_id": aid,
                    "field": "date",
                    "register_value": f"{row['raw_date']} ({reg_iso})",
                    "contract_value": doc_date,
                    "evidence": date_snippet,
                })

    # Write results/register_check.csv
    OUTPUT_CSV.parent.mkdir(parents=True, exist_ok=True)
    cols = ["agreement_id", "field", "register_value", "contract_value", "evidence"]
    with open(OUTPUT_CSV, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=cols)
        writer.writeheader()
        writer.writerows(contradictions)

    print(f"=== REGISTER CHECK COMPLETE: {len(contradictions)} contradictions written to {OUTPUT_CSV} ===")
    for item in contradictions:
        print(f"  {item['agreement_id']} | {item['field']:5s} | reg={item['register_value']} | doc={item['contract_value']}")


if __name__ == "__main__":
    try:
        run_register_check()
    except (FileNotFoundError, ValueError) as exc:
        raise SystemExit(f"REGISTER CHECK ERROR: {exc}")
