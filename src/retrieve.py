"""Agreement-scoped passage search for the thin pipeline and LangGraph."""
import argparse
import json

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


class Retriever:
    def __init__(self, models):
        self.models = models
        self.mapping = json.loads((CLEAN / "agreement_mapping.json").read_text(encoding="utf-8"))
        self.collection = database().get_collection(models.collection, embedding_function=None)
        if not (self.collection.metadata or {}).get("ready"):
            raise RuntimeError("Incomplete index. Rebuild with python -m src.index")

    def retrieve(self, question, agreement_id, k=4):
        """Accept a safe question. Return ranked passages with source and cosine distance."""
        return self.search_safe(safe_question(question, self.models), agreement_id, k)

    def search_safe(self, question, agreement_id, k=4):
        """Internal path for an already masked question shared with the writer."""
        agreement_id = agreement_id.strip().upper()
        record = self.mapping.get(agreement_id)
        if not record or not record["file"] or not question.strip():
            return []
        where = {"file": record["file"]}
        if record.get("is_merged"):
            where = {"$and": [where, {"section": agreement_id}]}
        result = self.collection.query(
            query_embeddings=self.models.embed([question]), where=where,
            n_results=k, include=["documents", "metadatas", "distances"])
        return [
            {**meta, "text": passage, "distance": distance}
            for meta, passage, distance in zip(
                result["metadatas"][0], result["documents"][0], result["distances"][0])
        ]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("agreement_id")
    parser.add_argument("question")
    parser.add_argument("--offline", action="store_true")
    parser.add_argument("--k", type=int, default=4)
    args = parser.parse_args()
    search = Retriever(Models(args.offline))
    print(json.dumps(search.retrieve(args.question, args.agreement_id, args.k), indent=2))
