"""Build the R3 passage index from R1's clean corpus."""
import argparse
import json
import math
import os
import re
import zlib
from pathlib import Path

os.environ.setdefault("ANONYMIZED_TELEMETRY", "False")
import chromadb
from dotenv import load_dotenv
from openai import OpenAI

from src.llm_log import logged_call

ROOT = Path(__file__).resolve().parents[1]
CLEAN = ROOT / "data/clean"
DB = ROOT / "data/index"
load_dotenv(ROOT / ".env")


def setting(name, default, low, high, integer=False):
    raw = os.getenv(name, str(default))
    value = int(raw) if integer else float(raw)
    if not math.isfinite(value) or not low <= value <= high:
        raise ValueError(f"{name} must be between {low} and {high}")
    return value


class Models:
    """One provider per run. Offline mode uses only local word counts."""

    def __init__(self, offline=False):
        self.tokens = 0
        self.client = None
        self.k = setting("TOP_K", 4, 1, 100, integer=True)
        self.top_p = setting("TOP_P", 1, 0, 1)
        self.temperature = setting("TEMPERATURE", 0, 0, 2)
        self.collection = "thin_lexical"
        if offline:
            return
        provider = os.getenv("LLM_PROVIDER", "openai").strip().lower()
        if provider not in ("openai", "openrouter"):
            raise ValueError("LLM_PROVIDER must be openai or openrouter")
        key_name = provider.upper() + "_API_KEY"
        key = os.getenv(key_name, "").strip()
        if not key:
            raise ValueError(f"Set {key_name} in .env or use --offline")
        rules = (ROOT / "docs/DATA_RULES.md").read_text(encoding="utf-8-sig")
        if rules.lstrip().startswith("TEMPLATE"):
            raise RuntimeError("Agree and complete docs/DATA_RULES.md before hosted calls")
        router = provider == "openrouter"
        base = "https://openrouter.ai/api/v1" if router else "https://api.openai.com/v1"
        self.client = OpenAI(api_key=key, base_url=base, max_retries=0, timeout=60)
        prefix = "openai/" if router else ""
        self.embedding = prefix + "text-embedding-3-small"
        self.chat = prefix + "gpt-4o-mini"
        self.collection = "thin_" + provider

    def embed(self, texts):
        if self.client:
            from src.mask import mask
            texts = [mask(t) for t in texts]
            if not all(texts):
                raise ValueError("Blocked input before embedding")
            result = logged_call("embed", self.client.embeddings.create,
                                 model=self.embedding, input=texts)
            self.tokens += result.usage.total_tokens
            return [row.embedding for row in sorted(result.data, key=lambda r: r.index)]
        # Deterministic keyword vectors for local integration without API calls.
        vectors = []
        for text in texts:
            counts = [0.0] * 4096
            for word in re.findall(r"[a-z0-9]+", text.lower()):
                if word not in {"the", "and", "of", "to", "a", "in", "or", "is", "for"}:
                    counts[zlib.crc32(word.encode()) % len(counts)] += 1
            vectors.append(counts)
        return vectors


def passages(text, size=220, overlap=40):
    words = text.split()
    for start in range(0, len(words), size - overlap):
        yield " ".join(words[start:start + size])
        if start + size >= len(words):
            break


def sections(row, content):
    """Use the audit's explicit base/amendment assignment, never the register row order."""
    split = row.get("merged_split_line")
    if not split:
        yield "", content
        return
    if row["file"] != "doc_3147.txt" or set(row["agreement_ids"]) != {"AGR-1336", "AGR-5619"}:
        raise ValueError("Review merged agreement in docs/DATA_AUDIT.md before indexing")
    lines = content.splitlines()
    yield "AGR-1336", "\n".join(lines[:split - 1])
    yield "AGR-5619", "\n".join(lines[split - 1:])


def database():
    return chromadb.PersistentClient(path=str(DB))


def build(models):
    report = json.loads((CLEAN / "ingest_report.json").read_text(encoding="utf-8"))
    files = [row["file"] for row in report["files"]]
    if not files or any(not re.fullmatch(r"doc_\d+\.txt", f) for f in files):
        raise ValueError("Invalid ingest report. Rebuild with python src/ingest.py")
    db = database()
    # Replace only this mode's index. Incomplete builds are never queried.
    if models.collection in [c.name for c in db.list_collections()]:
        db.delete_collection(models.collection)
    collection = db.create_collection(models.collection, embedding_function=None,
                                      configuration={"hnsw": {"space": "cosine"}})
    for row in report["files"]:
        name = row["file"]
        content = (CLEAN / "contracts" / name).read_text(encoding="utf-8")
        chunks = [(aid, chunk) for aid, section in sections(row, content)
                  for chunk in passages(section)]
        for start in range(0, len(chunks), 16):
            batch = [chunk for _, chunk in chunks[start:start + 16]]
            numbers = range(start, start + len(batch))
            collection.add(ids=[f"{name}:{i}" for i in numbers], documents=batch,
                           metadatas=[{"file": name, "chunk": i, "section": chunks[i][0]}
                                      for i in numbers],
                           embeddings=models.embed(batch))
    collection.modify(metadata={"ready": True})
    print(f"{models.collection}: {len(files)} files, {collection.count()} passages in {DB}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--offline", action="store_true", help="Use local keyword vectors")
    build(Models(parser.parse_args().offline))
