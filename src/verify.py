"""Quote-in-passage verifier for draft answers (R7)."""
import json
import re

MIN_WORDS = 5
MAX_WORDS = 120
MAX_CITATIONS = 3


def _tokens(text):
    return re.findall(r"[a-z0-9]+", text.lower())


def verify_citations(raw, hits):
    """Return (citations, reason, retryable) for a model JSON reply.

    Empty quotes list means the model declined and should not be retried.
    Format, length, or verbatim mismatches return retryable=True.
    Word-token matching ignores case, punctuation, smart quotes, and spacing
    while still requiring the exact contiguous sequence of words and numbers.
    """
    sources = {h["chunk"]: f" {' '.join(_tokens(h['text']))} " for h in hits}
    files = {h["chunk"]: h["file"] for h in hits}
    try:
        data = json.loads(raw)
        quotes = data["quotes"]
    except (ValueError, KeyError, TypeError):
        return [], "Reply must be valid JSON with a 'quotes' list.", True

    if not isinstance(quotes, list):
        return [], "'quotes' must be a list.", True
    if not quotes:
        return [], "No supporting clause found.", False
    if len(quotes) > MAX_CITATIONS:
        return [], f"Return at most {MAX_CITATIONS} quotes.", True

    citations = []
    for item in quotes:
        if not isinstance(item, dict) or "chunk" not in item or "quote" not in item:
            return [], "Each quote needs 'chunk' and 'quote'.", True
        chunk = item["chunk"]
        if isinstance(chunk, bool) or chunk not in sources:
            return [], "Each 'chunk' must match a supplied passage number.", True
        if not isinstance(item["quote"], str):
            return [], "Each 'quote' must be a string.", True
        quote = " ".join(item["quote"].split())
        q_tokens = _tokens(quote)
        if not MIN_WORDS <= len(q_tokens) <= MAX_WORDS:
            return [], f"Each quote must be {MIN_WORDS} to {MAX_WORDS} words (got {len(q_tokens)}).", True
        if f" {' '.join(q_tokens)} " not in sources[chunk]:
            return [], "Copy each quote verbatim from the cited passage.", True
        citations.append({"file": files[chunk], "quote": quote})

    return citations, "", False
