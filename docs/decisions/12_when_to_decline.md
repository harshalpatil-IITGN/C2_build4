# Decision 12: When does the assistant decline? A wrong decline costs time, a false clause costs trust.

| | |
|---|---|
| Owner | Roshni Patel, Flow and Safety Owner |
| Kind | Argue |
| Belongs to | Requirements R6 and R7, links C and D of the pipeline drawing |
| Status | decided on 2026-12-30 (provisional golden set; revisit only if team changes `UNLINKED` routing or BM25 score cutoff) |

## 1. Why it matters to the desk

A wrong decline forces an analyst to open the contract and read it by hand (lost minutes). A false clause puts an unrelated clause in front of legal counsel as if it settled the question (lost trust in the whole tool, and real legal risk). The client's limits reflect that asymmetry: `at least 60%` right clause, but `at most 15%` false clause.

## 2. Options we considered

| Option | What it would cost |
|---|---|
| Option A: Lenient - retry even on `{"quotes": []}` and accept loose clause matches | Might recover a couple of right clauses, but pressures the model to invent or substitute clauses when none exist, pushing false clauses above 15%. |
| Option B: Fail-closed deterministic gates + strict exact-question prompt | Declines immediately on blocked input, missing/unlinked ID, empty hits, `{"quotes": []}`, or unverified quotes; explicitly forbids substituting related clauses. Costs a few extra manual checks (`G15`, `G17`, `G22`), protects trust. |
| Option C: Add an uncalibrated BM25 score cutoff on top of Option B | Without enough negative questions (only `n=10`), a hand-picked cutoff risks cutting real clauses or overfitting the golden set. |

## 3. What we read

| Source, with its link | What we read or tried there | What we took from it |
|---|---|---|
| `client/README.md` and `docs/EVAL_LOG.md` | Outcome definitions and critique of prior vendor's 0 decline questions | A decline is the right answer when the clause is absent; never judge a system without absent-clause tests. |
| `docs/decisions/10_passage_selection.md` | Harshal noted positive BM25 scores still admitted a false clause and no cutoff is calibrated | Do not invent a score threshold on `n=10` declines; use explicit graph gates and prompt rules instead. |
| `results/golden/flow/bm25_tok_r1.json` and `bm25_tok_strict_r1.json` | Inspected `G02` and `G24` false clauses directly | Both were real verbatim clauses (non-renewal on `G02`, breach termination on `G24`) misapplied to "without cause" questions. |

## 4. What we tested ourselves

- On `bm25_tok_r1` (word-token verifier, original prompt), fixing curly-apostrophe verification lifted right clauses to `17/20 (85.0%)` but exposed `G24`, pushing false clauses to `2/10 (20.0%, FAIL)`.
- Adding one general exact-question rule to `PROMPT` in `src/flow.py` (`bm25_tok_strict_r1`) moved `G24` back to `correct decline` (`1/10 = 10.0% +/- 9.5 pp, PASS`) while keeping `17/20 (85.0% +/- 8.0 pp, PASS)` right clauses, `18/18 (100%)` grounded quotes, and `0` wrong clauses.
- Three real gaps remain visible (not patched around):
  - `G02` (`AGR-4604`, false clause): model still quoted the renewal/non-renewal clause for a termination-without-cause question.
  - `G17` (`UNLINKED`, wrongly declined): `src/retrieve.py` declines unlinked files because no register row exists.
  - `G15` and `G22` (wrongly declined): missed by BM25 top-4 (`G22`) or verifier copy mismatch (`G15`).

## 5. What we chose, and why

We chose **Option B**: fail closed at every stage of `src/flow.py` (`guard`, `retrieve`, `draft`, `verify`), decline immediately on `{"quotes": []}` without retrying, and instruct the writer never to substitute a related clause for a missing one. Because a false clause breaks counsel's trust more than a manual lookup costs the desk, declining clearly when unsure is the smaller loss.

## 6. What we gave up, and what would change our mind

We accept 3 wrongly declined questions (`G15`, `G17`, `G22`) and do not yet add a BM25 score cutoff or fuzzy routing for `UNLINKED` files. We would revisit Option C only if a larger adjudicated set shows a score cutoff lowers false clauses without dropping right clauses by more than one SE, or change `UNLINKED` routing if the team agrees to search by party name when no `AGR-*` ID is present.

## 7. Who

| | Member |
|---|---|
| Whose idea was the option we chose? | Roshni Patel |
| Who argued for another option, and which one? | Shared discussion flagged in `docs/EVAL_LOG.md` (Harshal noted missing calibrated BM25 cutoff; Option C deferred on `n=10`) |
| Who decided? | Roshni Patel (pending PR review) |
| Who reviewed this record? | Pending PR review: Anubhav lal Dass (Staging reviewer); Harshal Patil (retrieval handoff) |

## 8. The answer in 60 seconds

Our client's terms are asymmetric: at least 60% right clause, at most 15% false clause. A wrong decline costs an analyst a quick lookup; a false clause costs legal counsel's trust. So `src/flow.py` fails closed at every node - blocked input, missing or unlinked ID, empty retrieval, `{"quotes": []}`, or unverified quotes all go straight to `decline`, and retries never run on `{"quotes": []}`. When our word-token verifier fix exposed `G24` (the model quoting a breach-termination clause for a convenience question), one general rule in the prompt forbidding related-clause substitution brought false clauses back from `2/10` to `1/10` (`PASS`) while keeping `17/20` right clauses and `100%` grounded quotes. We still honestly report `G02` (false clause), `G17` (unlinked), and `G15`/`G22` (misses), and we skipped an arbitrary BM25 cutoff because `n=10` negatives is too small to calibrate it without overfitting.
