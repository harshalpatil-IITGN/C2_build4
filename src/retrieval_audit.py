"""Local passage coverage checks, using the evaluation set only after retrieval."""
import json

from client import accept
from src.index import CLEAN, ROOT, Models, passages, sections
from src.retrieve import Retriever


def measure():
    rows = [row for row in map(json.loads, (ROOT / "golden/golden_set.jsonl")
                               .read_text(encoding="utf-8-sig").splitlines()) if row["expect"] == "answer"]
    report = json.loads((CLEAN / "ingest_report.json").read_text(encoding="utf8"))
    parts = [(row["file"], aid, part) for row in report["files"]
             for aid, part in sections(row, (CLEAN / "contracts" / row["file"]).read_text(encoding="utf8"))]
    windows = []
    for size, overlap in [(220, 40), (220, 0), (120, 20), (320, 40)]:
        chunks = [(file, aid, " ".join(accept.toks(chunk))) for file, aid, section in parts
                  for chunk in passages(section, size, overlap)]
        found = sum(any(name == row["file"] and aid in ("", row["agreement_id"])
                        and " ".join(accept.toks(quote)) in text
                        for name, aid, text in chunks for quote in row["evidence"]) for row in rows)
        windows.append(dict(words=size, overlap=overlap, passages=len(chunks), complete_quote=found))
    search = Retriever(Models(True), "bm25")
    ranks = []
    for row in rows:
        hits = search.retrieve(row["question"], row["agreement_id"], k=10)
        for rank, hit in enumerate(hits, 1):
            if hit["file"] == row["file"] and any(
                    " ".join(accept.toks(e)) in " ".join(accept.toks(hit["text"])) for e in row["evidence"]):
                ranks.append(rank)
                break
    return {"answerable": len(rows), "windows": windows,
            "bm25_complete_quote_by_k": {k: sum(r <= k for r in ranks) for k in [1, 2, 4, 6, 10]}}


if __name__ == "__main__":
    result = json.dumps(measure(), indent=2)
    folder = ROOT / "results/golden"
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "retrieval_audit.json").write_text(result + "\n", encoding="utf8")
    print(result)
