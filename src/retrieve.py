"""Agreement-scoped passage search for the thin pipeline and LangGraph."""
import argparse
import json
import os
import re
from functools import lru_cache

from rank_bm25 import BM25Okapi

from src.index import CLEAN, Models, database


def safe_question(question, models):
    if not models.client:
        return question
    try:
        from src.mask import mask
    except ImportError as exc:
        raise RuntimeError("Hosted queries require src.mask.mask(question) -> str") from exc
    masked = mask(question)
    return masked if isinstance(masked, str) else ""


def tokens(text):
    return re.findall(r"[a-z0-9]+", text.lower())


def fuse(dense, lexical):
    """Reciprocal rank fusion within one agreement, using only positive keyword hits."""
    scores = {}
    for ranking in (dense, lexical):
        for rank, hit in enumerate(ranking, 1):
            key = (hit["file"], hit["chunk"])
            scores[key] = scores.get(key, 0) + 1 / (60 + rank)
    # Dense covers the full filtered scope for hybrid scoring.
    for hit in dense:
        hit["rrf"] = scores[(hit["file"], hit["chunk"])]
    return sorted(dense, key=lambda h: -h["rrf"])


class Retriever:
    def __init__(self, models, mode=None):
        self.mode = mode or os.getenv("RETRIEVAL_MODE", "thin").lower().strip()
        if self.mode not in {"thin", "bm25", "hybrid"}:
            raise ValueError("Use thin, bm25 or hybrid for RETRIEVAL_MODE")
        self.models = models
        self.mapping = json.loads((CLEAN / "agreement_mapping.json").read_text(encoding="utf-8"))
        self.collection = database().get_collection(models.collection, embedding_function=None)
        if not (self.collection.metadata or {}).get("ready"):
            raise RuntimeError("Incomplete index. Rebuild with python -m src.index")

    @lru_cache(maxsize=48)
    def lexical_index(self, name, section):
        data = self.collection.get(where=self.scope(name, section), include=["documents", "metadatas"])
        rows = sorted(({**meta, "text": doc} for meta, doc in zip(
            data["metadatas"], data["documents"])), key=lambda h: h["chunk"])
        if not rows:
            return [], None
        return rows, BM25Okapi([tokens(row["text"]) for row in rows])

    @staticmethod
    def scope(name, section):
        where = {"file": name}
        if section:
            where = {"$and": [where, {"section": section}]}
        return where

    def retrieve(self, question, agreement_id, k=None):
        """Accept a safe question. Return ranked passages with source and cosine distance."""
        return self.search_safe(safe_question(question, self.models), agreement_id, k)

    def search_safe(self, question, agreement_id, k=None):
        """Internal path for an already masked question shared with the writer."""
        agreement_id = agreement_id.strip().upper()
        record = self.mapping.get(agreement_id)
        if not record or not record["file"] or not question.strip():
            return []
        k = self.models.k if k is None else k
        if k < 1 or k > 100:
            raise ValueError("k must be in 1..100")
        name = record["file"]
        section = agreement_id if record.get("is_merged") else ""
        where = self.scope(name, section)
        limit = k
        if self.mode != "thin":
            rows, index = self.lexical_index(name, section)
            if not rows:
                return []
            ranked = [{**row, "bm25": float(score), "distance": None}
                      for row, score in zip(rows, index.get_scores(tokens(question))) if score > 0]
            ranked.sort(key=lambda h: -h["bm25"])
            if self.mode == "bm25":
                return ranked[:k]
            limit = len(rows)
        result = self.collection.query(
            query_embeddings=self.models.embed([question]), where=where,
            n_results=limit, include=["documents", "metadatas", "distances"])
        dense = [
            {**meta, "text": passage, "distance": distance}
            for meta, passage, distance in zip(
                result["metadatas"][0], result["documents"][0], result["distances"][0])
        ]
        return dense if self.mode == "thin" else fuse(dense, ranked)[:k]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("agreement_id")
    parser.add_argument("question")
    parser.add_argument("--offline", action="store_true")
    parser.add_argument("--k", type=int, default=None)
    args = parser.parse_args()
    search = Retriever(Models(args.offline))
    print(json.dumps(search.retrieve(args.question, args.agreement_id, args.k), indent=2))
