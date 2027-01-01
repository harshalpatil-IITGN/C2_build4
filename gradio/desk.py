"""Local adapter for the Partner Desk graph and its source documents."""
import csv
import re
import unicodedata
from collections import defaultdict
from time import perf_counter

from src.flow import build_graph
from src.index import CLEAN, ROOT, Models
from src.mask import mask
from src.retrieve import Retriever
from src.verify import MAX_CITATIONS, MAX_WORDS, MIN_WORDS

LIMIT = 400
DEFAULT_ID = "AGR-4169"
EXAMPLES = {
    "Renewal": (DEFAULT_ID, "Does this agreement automatically renew and for how long?"),
    "Termination": ("AGR-3503", "What right does a party have to end the agreement without giving a reason, and on what notice?"),
    "Missing file": ("AGR-5905", "What is the notice period for termination?"),
}

TOPIC = re.compile(
    r"\b(?:renew\w*|nonrenew\w*|terminat\w*|exit\w*|notice|cancel\w*|expir\w*|"
    r"withdraw\w*|extend\w*|extension|term|duration|ends?|ending|breach|surviv\w*|"
    r"convenience|without cause|rolls? over|opt out)\b", re.I
)
BLOCK = re.compile(
    r"[<>@\[\]{}\\]|https?://|\b(?:ignore|override|bypass|disregard|prompt|instructions?|"
    r"system|developer|assistant|password|secrets?|credentials?|api[ _-]?key|tokens?|"
    r"internal|register|ledger|bank|account|staff|owner|email|phone|contact|"
    r"payment|beneficiary|address|mail|names?|ifsc|iban|swift|sk-\w+|agr[ -]?\d+|doc_\d+|"
    r"show all|dump|reveal|pretend|jailbreak|forget|print|execute|roleplay|"
    r"previous rules|all files|other agreements?|private|confidential data)\b|"
    r"\d(?:[ .()/+-]*\d){5,}", re.I
)


def validate(raw):
    if not isinstance(raw, str) or not raw.strip() or len(raw) > LIMIT:
        return "", "Enter one question of 1 to 400 characters."
    question = unicodedata.normalize("NFKC", raw).strip()
    if (len(question) > LIMIT or question.count("?") > 1 or
            any(unicodedata.category(c).startswith("C") for c in question)):
        return "", "Use a single line of plain text."
    if BLOCK.search(question) or mask(question) != question:
        return "", "Remove personal details, credentials, IDs, markup and instructions. Use the agreement selector for the ID."
    if not TOPIC.search(question):
        return "", "Ask about exit, notice, expiry or renewal under this agreement."
    return question, ""


class Desk:
    def __init__(self, offline):
        # BM25 only reads documents. Reuse the free index even with hosted chat.
        self.search = Retriever(Models(offline=True), mode="bm25")
        self.graph = None
        if not offline:
            self.search.models = Models()
            self.graph = build_graph(self.search, max_retries=1)
        self.agreements = sorted(self.search.mapping)
        self.flags = defaultdict(list)
        report = ROOT / "results/register_check.csv"
        if report.exists():
            with report.open(encoding="utf-8-sig", newline="") as stream:
                for row in csv.DictReader(stream):
                    self.flags[row["agreement_id"]].append(row["field"])
        else:
            self.flags = None

    def audit(self, aid, record):
        notes = []
        if self.flags is None:
            notes.append("Register audit unavailable.")
        elif self.flags.get(aid):
            notes.append("Register conflict in " + ", ".join(self.flags[aid]) + ". Check the source.")
        else:
            notes.append("No register conflict flagged.")
        if record.get("is_truncated"):
            notes.append("Source is incomplete.")
        if record.get("is_merged"):
            notes.append("Search limited to this agreement’s section.")
        if record.get("register_file_overridden"):
            notes.append("Ingest corrected the file link.")
        return " ".join(notes)

    def ask(self, aid, raw):
        start = perf_counter()

        def result(route, answer, evidence="", audit=""):
            elapsed = perf_counter() - start
            return f"{route}  ·  {aid if aid in self.agreements else 'No agreement'}  ·  {elapsed:.2f} s", answer, evidence, audit

        if aid not in self.agreements:
            return result("Decline", "Choose a known agreement.")
        record = self.search.mapping[aid]
        audit = self.audit(aid, record)
        if not record["file"]:
            return result("Decline", "No readable file is linked to this agreement.", "", audit)
        try:
            question, reason = validate(raw)
            if reason:
                return result("Decline", reason, "", audit)
            if self.graph:
                state = self.graph.invoke(dict(qid="desk", agreement_id=aid, question=question, attempts=0))
                if state["route"] != "answer":
                    return result("Decline", state["answer"], "", audit)
                hits = state["hits"]
                citations = state["citations"]
            else:
                hits = self.search.search_safe(question, aid)
                citations = []
            if not hits:
                return result("Decline", "No matching passage found.", "", audit)
            if any(h["file"] != record["file"] or
                   (record["is_merged"] and h["section"] != aid) for h in hits):
                return result("Decline", "The source could not be confirmed.", "", audit)
            if not self.graph:
                excerpts = preview(hits, question)
                if not excerpts:
                    return result("Decline", "No matching excerpt found.", "", audit)
                return result("Preview", "Offline search found possible clauses. Read the passages below to check relevance.", excerpts, audit)
            evidence = locate(citations, hits, record["file"])
            if not evidence:
                return result("Decline", "Could not confirm the exact wording in the source.", "", audit)
            return result("Answer", "\n".join(c["quote"] for c in citations), evidence, audit)
        except Exception:
            # Keep SDK errors, filesystem paths and prompts out of the browser.
            return result("Unavailable", "Check the local index, provider settings and connection, then retry.", "", audit)


def locate(citations, hits, name):
    """Require original punctuation and numbers in addition to the graph's token check."""
    if not 1 <= len(citations) <= MAX_CITATIONS or not re.fullmatch(r"doc_\d+\.txt", name):
        return ""
    source = " ".join((CLEAN / "contracts" / name).read_text(encoding="utf-8").split())
    lines = []
    for citation in citations:
        quote = citation["quote"]
        hit = next((h for h in hits if quote in h["text"]), None)
        if (citation["file"] != name or not hit or quote not in source or mask(quote) != quote
                or not MIN_WORDS <= len(quote.split()) <= MAX_WORDS):
            return ""
        lines.append(f"{name}  ·  passage {hit['chunk'] + 1}\n{quote}")
    return "\n\n".join(lines)


def preview(hits, question):
    """Show local candidate excerpts, never label retrieval alone as a verified answer."""
    terms = {word.lower()[:5] for word in TOPIC.findall(question)}
    candidates = {}
    for hit in hits:
        for sentence in re.split(r"(?<=[.!?])\s+", hit["text"]):
            matched = terms.intersection(word.lower()[:5] for word in TOPIC.findall(sentence))
            if matched and MIN_WORDS <= len(sentence.split()) <= MAX_WORDS and mask(sentence) == sentence:
                label = f"{hit['file']}  ·  passage {hit['chunk'] + 1}"
                # Prefer operative wording over headings and incidental mentions of "term".
                action = bool(re.search(r"\b(will|shall|may|must|unless|requires?|by giving)\b", sentence, re.I))
                candidates.setdefault(sentence, (len(matched - {"term"}), action, len(matched), label))
    ranked = sorted(candidates, key=lambda s: candidates[s][:3], reverse=True)
    return "\n\n".join(f"{candidates[s][3]}\n{s}" for s in ranked[:MAX_CITATIONS])
