"""Run controlled development comparisons. Uses only golden questions."""
import argparse
import json
import subprocess
import sys
from pathlib import Path

from src.index import Models
from src.retrieve import Retriever
from src.run import answer

GOLD = Path("golden/golden_set.jsonl")
OUT = Path("results/golden")
RUNS = {"thin": ("thin", 4), "bm25": ("bm25", 4), "hybrid": ("hybrid", 4), "thin_k2": ("thin", 2)}


def run(name, rows, folder):
    mode, k = RUNS[name]
    models = Models()
    models.k = k
    if models.temperature != 0 or models.top_p != 1:
        raise ValueError("Set TEMPERATURE=0 and TOP_P=1 for comparable runs")
    search = Retriever(models, mode)
    predictions = folder / f"{name}.jsonl"
    if name != "thin" and not (folder / "thin.jsonl").exists():
        raise ValueError("Run thin first in this result folder")
    if predictions.exists():
        raise FileExistsError(f"{predictions} exists. Choose a fresh --folder.")
    checkpoint = Path("results/local") / folder.name / f"{name}.partial"
    checkpoint.parent.mkdir(parents=True, exist_ok=True)
    with checkpoint.open("w", encoding="utf8") as stream:
        for row in rows:
            before = models.tokens
            pred = answer(row, search)
            pred["tokens"] = models.tokens - before
            print(json.dumps(pred, ensure_ascii=False), file=stream, flush=True)
    checkpoint.replace(predictions)
    print(name, sum(json.loads(line)["tokens"] for line in predictions.read_text(encoding="utf8").splitlines()))
    score(name, folder)


def score(name, folder):
    predictions = folder / f"{name}.jsonl"
    for args in (["check", "--pred", predictions],
                 ["score", "--key", GOLD, "--pred", predictions, "--out", folder / f"{name}.json"]):
        subprocess.run([sys.executable, "client/accept.py", *args], check=True)
    if name != "thin":
        subprocess.run([sys.executable, "-m", "src.eval_check", "compare", GOLD,
                        folder / "thin.jsonl", predictions], check=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("runs", nargs="+", choices=list(RUNS))
    parser.add_argument("--folder", default="development", help="New run name under results/golden")
    parser.add_argument("--rescore", action="store_true", help="Score saved outputs without API calls")
    args = parser.parse_args()
    if not args.folder.isidentifier():
        parser.error("Use a simple run name, such as confirmed")
    folder = OUT / args.folder
    folder.mkdir(parents=True, exist_ok=True)
    rows = [{key: row[key] for key in ("qid", "agreement_id", "question")}
            for row in map(json.loads, GOLD.read_text(encoding="utf-8-sig").splitlines())]
    for name in args.runs:
        if args.rescore:
            score(name, folder)
        else:
            run(name, rows, folder)
