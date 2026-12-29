"""Helper checks for the golden set and paired eval runs (R4, R5).

Run from repo root:
  python -m src.eval_check check golden/golden_set.jsonl
  python -m src.eval_check blind golden/golden_set.jsonl golden/roshni_blind_sheet.jsonl
  python -m src.eval_check merge golden/golden_set.jsonl golden/roshni_blind_sheet.jsonl
  python -m src.eval_check compare golden/golden_set.jsonl results/golden/a.jsonl results/golden/b.jsonl
"""
import argparse
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "client"))
import accept  # noqa: E402


def norm(text):
    return " ".join(accept.toks(text))


def save_jsonl(path, rows):
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + "\n", encoding="utf-8")


def cmd_check(args):
    rows = accept.read_jsonl(args.golden)
    key, index = accept.load_key()
    frozen = {norm(json.loads(ln)["question"])
              for ln in accept.FROZEN.read_text(encoding="utf-8").splitlines() if ln.strip()}
    samples = {norm(json.loads(ln)["question"])
               for ln in (ROOT / "client/sample_questions.jsonl").read_text(encoding="utf-8").splitlines() if ln.strip()}

    qids, files, agrs = set(), set(), set()
    declines = l1 = l2 = disagree = bad_quotes = 0
    clashes, sample_hits = [], []

    for r in rows:
        q = r["qid"]
        if q in qids:
            sys.exit(f"duplicate qid: {q}")
        qids.add(q)
        if norm(r["question"]) in frozen:
            clashes.append(q)
        if norm(r["question"]) in samples:
            sample_hits.append(q)
        if r.get("agreement_id") and r["agreement_id"] != "UNLINKED":
            agrs.add(r["agreement_id"])
        if r.get("labeller_1") in ("answer", "decline"):
            l1 += 1
        if r.get("labeller_2") in ("answer", "decline"):
            l2 += 1
        if r.get("labeller_1") in ("answer", "decline") and r.get("labeller_2") in ("answer", "decline"):
            if r["labeller_1"] != r["labeller_2"]:
                disagree += 1
        if r["expect"] == "decline":
            declines += 1
        else:
            files.add(accept.base(r["file"]))
            for qt in r["evidence"]:
                ok, why = accept.quote_in_file(key["salt"], index, {"file": r["file"], "quote": qt})
                if not ok:
                    bad_quotes += 1
                    print(f"bad quote {q}: {why}")

    print(f"Questions: {len(rows)} ({len(rows) - declines} answer, {declines} decline)")
    print(f"Linked AGR IDs: {len(agrs)} | Answer files: {len(files)}")
    print(f"Labeller 1: {l1}/{len(rows)} | Labeller 2: {l2}/{len(rows)} | Disagreements: {disagree}")
    print(f"Bad quotes: {bad_quotes} | Frozen clashes: {len(clashes)} | Sample overlaps: {len(sample_hits)}")
    if clashes:
        sys.exit(f"STOP: frozen_test clash on {', '.join(clashes)}")
    if bad_quotes or len(rows) < 24 or len(agrs) < 10 or declines < 8:
        sys.exit("STOP: R4 check failed.")


def cmd_blind(args):
    rows = accept.read_jsonl(args.golden)
    # Strip labeller_1, expect, file, and evidence so blank file fields cannot leak declines.
    out = [{"qid": r["qid"], "agreement_id": r["agreement_id"],
            "question": r["question"], "labeller_2": "", "notes": ""} for r in rows]
    save_jsonl(args.out, out)
    print(f"Wrote {len(out)} blind rows to {args.out}")


def cmd_merge(args):
    rows = accept.read_jsonl(args.golden)
    labels = {r["qid"]: r["labeller_2"].strip().lower() for r in accept.read_jsonl(args.labels)}
    diffs = []
    for r in rows:
        val = labels.get(r["qid"], "")
        if val not in ("answer", "decline"):
            sys.exit(f"STOP: {r['qid']} needs labeller_2 = 'answer' or 'decline' (got '{val}')")
        r["labeller_2"] = val
        if r["labeller_1"] != val:
            diffs.append((r["qid"], r["labeller_1"], val))
    save_jsonl(args.golden, rows)
    print(f"Merged {len(rows)} labels. Disagreements ({len(diffs)}): {diffs}")


def mcnemar_p(b, c):
    n = b + c
    if n == 0:
        return 1.0
    return min(1.0, 2.0 * sum(math.comb(n, i) for i in range(min(b, c) + 1)) * (0.5 ** n))


def run_outcomes(key, index, rows, pred):
    out = {}
    for r in rows:
        ev = [accept.toks(e) for e in r.get("evidence", [])]
        def hit(t, ev=ev):
            for e in ev:
                k = min(8, len(e))
                want = {" ".join(g) for g in accept.runs(e, k)} if len(e) >= 8 else {" ".join(e)}
                if any(" ".join(g) in want for g in accept.runs(t, k)):
                    return True
            return False
        o, g = accept.judge(key["salt"], index, pred[r["qid"]], r["expect"],
                            lambda f, r=r: f == accept.base(r.get("file", "")), hit)
        out[r["qid"]] = (o, g, pred[r["qid"]]["route"])
    return out


def cmd_compare(args):
    key, index = accept.load_key()
    rows = accept.golden_rows(args.golden)
    qids = [r["qid"] for r in rows]
    o_a = run_outcomes(key, index, rows, accept.load_pred(args.base, qids))
    o_b = run_outcomes(key, index, rows, accept.load_pred(args.cand, qids))
    ma, mb = accept.tally(list(o_a.values())), accept.tally(list(o_b.values()))
    good = {"right clause", "correct decline"}
    up = [q for q in qids if o_a[q][0] not in good and o_b[q][0] in good]
    down = [q for q in qids if o_a[q][0] in good and o_b[q][0] not in good]
    b, c, n = len(up), len(down), len(qids)
    se_diff = math.sqrt(max(0.0, ((b + c) - ((b - c) ** 2) / n) / (n ** 2)))
    print(f"Right clause: {ma['right_clause']}/{ma['with_clause']} -> {mb['right_clause']}/{mb['with_clause']}")
    print(f"False clause: {ma['false_clause']}/{ma['without_clause']} -> {mb['false_clause']}/{mb['without_clause']}")
    print(f"Flips: +{b} {up} | -{c} {down}")
    print(f"Paired diff: {(b - c) / n * 100:+.1f} pp +/- {se_diff * 100:.1f} pp | McNemar p={mcnemar_p(b, c):.4f}")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("check"); s.add_argument("golden"); s.set_defaults(fn=cmd_check)
    s = sub.add_parser("blind"); s.add_argument("golden"); s.add_argument("out"); s.set_defaults(fn=cmd_blind)
    s = sub.add_parser("merge"); s.add_argument("golden"); s.add_argument("labels"); s.set_defaults(fn=cmd_merge)
    s = sub.add_parser("compare"); s.add_argument("golden"); s.add_argument("base"); s.add_argument("cand"); s.set_defaults(fn=cmd_compare)
    args = p.parse_args()
    args.fn(args)


if __name__ == "__main__":
    main()
