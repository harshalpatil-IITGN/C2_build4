"""Mask desk personal data before text leaves our code to a hosted model.

Public contract:
    from src.mask import mask
    safe = mask(question)  # returns "" when input must be blocked
"""
import csv
import io
import re
import zipfile
from functools import lru_cache
from pathlib import Path

HANDOVER_ZIP = Path(__file__).resolve().parents[1] / "handover" / "partner_desk_handover.zip"

BLOCK_PATTERNS = (
    re.compile(r"\bsk-[A-Za-z0-9_-]{20,}"),
    re.compile(r"\b(?:OPENAI|OPENROUTER)_API_KEY\s*=", re.I),
    re.compile(r"\bINTERNAL\s+CIRCULAR\b", re.I),
    re.compile(r"\b(?:BENEFICIARY_ACCOUNT|BANK_CODE|OWNER_EMAIL|OWNER_PHONE|PAYMENT_REF)\b"),
)

EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
IFSC_RE = re.compile(r"\b[A-Z]{4}0[A-Z0-9]{6}\b")
IBAN_RE = re.compile(r"\b[A-Z]{2}\d{2}[A-Z0-9]{10,30}\b")
BANK_LABEL_RE = re.compile(
    r"\b((?:bank\s+)?(?:account|acct|a/c)(?:\s*(?:number|num|no\.?|#))?|"
    r"ifsc|iban|swift(?:\s*code)?|bic|routing(?:\s*(?:number|num|no\.?))?|"
    r"beneficiary(?:\s*(?:account|acct|code))?|bank\s*code|"
    r"payment\s*ref(?:erence)?|utr(?:\s*(?:number|num|no\.?))?|"
    r"sort\s*code|card(?:\s*(?:number|num|no\.?))?)"
    r"(\s*[:#\-=]\s*|\s+(?:(?:is|was)\s+)?)"
    r"([A-Za-z0-9][A-Za-z0-9\-/ ]{3,32}?)"
    r"(?=[.,;\n]|$|\s{2,}|\s+(?:and|for|on|under|in|to|from|is|was)\b)",
    re.I,
)
PHONE_OR_NUM_RE = re.compile(
    r"(?<!\d)\+?\d{1,4}[\s\-.]\(\d{2,4}\)[\s\-.]?\d{3,4}[\s\-.]?\d{3,4}(?!\d)"
    r"|(?<!\d)\(\+?\d{1,4}\)[\s\-.]?\d{3,5}[\s\-.]?\d{3,5}(?!\d)"
    r"|(?<!\d)\+?\d(?:[ \-./]?\d){9,}(?!\d)"
)
HONORIFIC_RE = re.compile(r"\b(?:Mr|Mrs|Ms|Dr|Prof)\.?\s+[A-Z][a-z]{1,20}(?:[ \t]+[A-Z][a-z]{1,20})?\b")
CONTEXT_NAME_RE = re.compile(
    r"((?:From|To|Cc|Bcc|Sender|Contact|Owner|Entered[ \t]+by|Signed[ \t]+by|Attn|Attention)[ \t]*:[ \t]*"
    r"|(?:Regards|Warm[ \t]+regards|Best[ \t]+regards|Kind[ \t]+regards|Best|Thanks|Thank[ \t]+you|Cheers|Sincerely)[,!\-][ \t]*\r?\n?[ \t]*)"
    r"([A-Z][a-z]{1,20}(?:[ \t]+[A-Z][a-z]{1,20}){1,2})"
)
SIG_PIPE_RE = re.compile(
    r"(?m)^[ \t]*([A-Z][a-z]{1,20}(?:[ \t]+[A-Z][a-z]{1,20}){1,2})([ \t]*\|)"
)
SIG_BLOCK_RE = re.compile(
    r"(?m)^[ \t]*([A-Z][a-z]{1,20}(?:[ \t]+[A-Z][a-z]{1,20}){1,2})"
    r"([ \t]*\r?\n(?:[^\r\n]{1,60}\r?\n)?[ \t]*(?:(?:M|Mob|Mobile|Tel|Phone|Ph|Cell|E|Email)[ \t]*:[ \t]*)?(?:\[PHONE\]|\[EMAIL\]))"
)

SKIP_WORDS = {
    "desk", "team", "legal", "operations", "department", "dept", "support",
    "billing", "finance", "office", "admin", "owner", "partner", "partners",
    "not", "captured", "assigned", "none", "unknown", "tbd", "na", "company",
    "corp", "inc", "llc", "ltd", "pvt", "limited", "group", "holdings", "bank",
    "york", "california", "delaware", "texas", "america", "states", "india",
    "term", "date", "agreement", "contract", "notice", "clause", "all", "everyone",
}


def _decode(raw):
    if raw.startswith((b"\xff\xfe", b"\xfe\xff")):
        return raw.decode("utf-16", errors="replace")
    if raw.startswith(b"\xef\xbb\xbf"):
        return raw.decode("utf-8-sig", errors="replace")
    try:
        return raw.decode("utf-8")
    except UnicodeDecodeError:
        return raw.decode("cp1252", errors="replace")


def _extract_column(zf, suffix, header_marker, columns):
    names = []
    match = next((n for n in zf.namelist() if n.replace("\\", "/").endswith(suffix)), None)
    if not match:
        return names
    lines = _decode(zf.read(match)).splitlines()
    start = next((i for i, line in enumerate(lines) if header_marker in line), None)
    if start is None:
        return names
    delim = ";" if lines[start].count(";") > lines[start].count(",") else ","
    reader = csv.DictReader(io.StringIO("\n".join(lines[start:])), delimiter=delim)
    for row in reader:
        for col in columns:
            val = (row.get(col) or "").strip()
            if val:
                names.append(val)
    return names


def _clean_name_variants(raw_name):
    parts = [p for p in re.split(r"[\s,]+", raw_name.strip()) if p]
    if len(parts) < 2:
        return ()
    if not all(re.fullmatch(r"[A-Za-z][A-Za-z.'\-]*", p) for p in parts):
        return ()
    if not any(len(re.sub(r"[^A-Za-z]", "", p)) >= 2 for p in parts):
        return ()
    if any(p.lower().strip(".") in SKIP_WORDS for p in parts):
        return ()
    if "," in raw_name and len(parts) == 2:
        return (f"{parts[0]}, {parts[1]}", f"{parts[0]} {parts[1]}", f"{parts[1]} {parts[0]}")
    return (" ".join(parts),)


@lru_cache(maxsize=1)
def _known_name_pattern():
    """Load desk staff names in memory from the ignored local zip when available."""
    if not HANDOVER_ZIP.exists():
        return None
    try:
        with zipfile.ZipFile(HANDOVER_ZIP, "r") as zf:
            raw_names = (
                _extract_column(zf, "register/agreement_register_export.csv", "AGR_ID", ("OWNER",))
                + _extract_column(zf, "finance/ledger_extract_FY2025-26.csv", "ENTERED_BY", ("ENTERED_BY",))
            )
    except (OSError, zipfile.BadZipFile, csv.Error, KeyError):
        return None
    variants = {v for raw in raw_names for v in _clean_name_variants(raw)}
    if not variants:
        return None
    ordered = sorted(variants, key=len, reverse=True)
    body = "|".join(re.escape(v).replace(r"\ ", r"\s+") for v in ordered)
    return re.compile(rf"(?<![A-Za-z])(?:{body})(?![A-Za-z])", re.I)


def _replace_bank(match):
    label, sep, value = match.group(1), match.group(2), match.group(3)
    stripped = value.strip()
    is_swift = label.lower().startswith(("swift", "bic")) and re.fullmatch(r"[A-Z0-9]{8,11}", stripped)
    if any(ch.isdigit() for ch in stripped) or is_swift:
        return f"{label}{sep}[BANK_DETAIL]"
    return match.group(0)


def _replace_number(match):
    raw = match.group(0)
    digits = re.sub(r"\D", "", raw)
    if raw.lstrip().startswith("+") or "(" in raw or len(digits) == 10:
        return "[PHONE]"
    return "[ACCOUNT]"


def _replace_context_name(match):
    prefix, name = match.group(1), match.group(2)
    if any(tok.lower() in SKIP_WORDS for tok in name.split()):
        return match.group(0)
    return f"{prefix}[NAME]"


def _replace_sig_name(match):
    name, suffix = match.group(1), match.group(2)
    if any(tok.lower() in SKIP_WORDS for tok in name.split()):
        return match.group(0)
    return f"[NAME]{suffix}"


def mask(text):
    """Mask PII in text before sending to a model. Return '' for blocked inputs."""
    if not isinstance(text, str) or not text.strip():
        return ""
    if any(pat.search(text) for pat in BLOCK_PATTERNS):
        return ""
    text = EMAIL_RE.sub("[EMAIL]", text)
    text = IFSC_RE.sub("[BANK_DETAIL]", text)
    text = IBAN_RE.sub("[BANK_DETAIL]", text)
    text = BANK_LABEL_RE.sub(_replace_bank, text)
    text = PHONE_OR_NUM_RE.sub(_replace_number, text)
    known = _known_name_pattern()
    if known:
        text = known.sub("[NAME]", text)
    text = HONORIFIC_RE.sub("[NAME]", text)
    text = CONTEXT_NAME_RE.sub(_replace_context_name, text)
    text = SIG_PIPE_RE.sub(_replace_sig_name, text)
    text = SIG_BLOCK_RE.sub(_replace_sig_name, text)
    return text
