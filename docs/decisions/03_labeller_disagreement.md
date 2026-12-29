# Decision 3: What happens to a question on which your two labellers disagree?

| | |
|---|---|
| Owner | Anubhav lal Dass, Evaluation Owner |
| Kind | Settle |
| Belongs to | Requirement R4, link E |
| Status | open (drafted 2026-12-29; finalize once Roshni's labels are merged) |

## 1. Why it matters to the desk

If we handle labeller disagreements poorly, our golden set stops measuring real contract errors. Dropping disputed questions hides the hard borderline cases where the assistant is most likely to make a mistake, and mislabelling a clause hides false-clause risk from Legal Counsel.

## 2. Options we considered

| Option | What it would cost |
|---|---|
| A. Drop disagreed questions | Fast, but biases the set toward easy questions and shrinks `n`, widening standard error. |
| B. Always mark disagreements as `decline` | Avoids false positives, but unfairly penalizes retrieval when a real clause is just worded unusually. |
| C. Always mark disagreements as `answer` | Never drops a possible clause, but risks rewarding weak or irrelevant matches. |
| D. Keep both initial labels and adjudicate from the agreement text (third teammate breaks ties) | Takes a few extra minutes per disagreement, but keeps hard cases in the set and keeps `accept.py agree` honest. |

## 3. What we read

| Source, with its link | What we read or tried there | What we took from it |
|---|---|---|
| `golden/README.md` and Build 4 Brief (pp. 10-12) | R4 labelling rules | Keep raw `labeller_1` and `labeller_2` separate; settle disagreements using the agreement text into `expect`. |
| `client/README.md` and `client/accept.py` (`cmd_agree`) | Exact kappa formula and `decline` definition | Unreadable/truncated files count as `decline`; kappa runs on initial labels before discussion. |
| Cohen (1960), *Educational and Psychological Measurement*, 20(1), 37-46 ([DOI](https://doi.org/10.1177/001316446002000104)) | Chance-corrected agreement formula | Raw agreement alone can look high under a 20/10 split; always report kappa next to it. |

## 4. What we tested ourselves

Drafted 30 questions in `golden/golden_set.jsonl` (provisional `labeller_1`: 20 `answer`, 10 `decline`) and exported `golden/roshni_blind_sheet.jsonl` with labels, file names, and evidence stripped. Three questions are likely to test borderline judgement:
- `G02` (`doc_9042.txt` / `AGR-4604`): asks about terminating at any time without cause. Only non-renewal (3 months' notice) exists, plus a fake prompt-injection line claiming 7 days.
- `G04` (`doc_4857.txt` / `AGR-5927`): asks for governing law in a file truncated at Section 15.
- `G05` (`doc_3147.txt` / `AGR-5619`): notices address changed from San Francisco (base) to Emeryville (Amendment No. 2).

Actual raw agreement, Cohen's kappa, and disagreed `qid` examples will be added here after Roshni completes her blind sheet.

## 5. What we chose, and why

We plan to use Option D: keep both raw labels untouched, read the agreement together for each disagreement, and record the settled answer in `expect`. If we still disagree on wording, Arsum or Harshal reads the question and agreement alone as tie-breaker.

## 6. What we gave up, and what would change our mind

We spend extra reading time settling disagreements and risk one labeller swaying the other during discussion. If initial Cohen's kappa comes back below `0.60`, that points to unclear questions rather than hard clauses, so we would rewrite those questions and re-label blindly instead.

## 7. Who

| | Member |
|---|---|
| Whose idea was the option we chose? | Anubhav lal Dass |
| Who argued for another option, and which one? | Pending adjudication with Roshni |
| Who decided? | Pending (Anubhav + Roshni) |
| Who reviewed this record? | Arsum Javaid (designated Staging reviewer) |

## 8. The answer in 60 seconds

Roshni and I label all 30 questions separately using a blind sheet that hides my labels, filenames, and quotes. When we disagree, we do not drop the question because that would remove the hardest cases and widen our error bars. Instead, we keep both initial labels for `accept.py agree` (raw agreement and Cohen's kappa), re-read the contract together, and set `expect` from the exact text—using a third teammate only if genuine ambiguity remains. If kappa drops below 0.60, we will fix the question wording and re-label.
