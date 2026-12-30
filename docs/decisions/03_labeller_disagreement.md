# Decision 3: What happens to a question on which your two labellers disagree?

| | |
|---|---|
| Owner | Anubhav lal Dass, Evaluation Owner |
| Kind | Settle |
| Belongs to | Requirement R4, link E |
| Status | decided on 2026-12-30 |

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

Drafted 30 questions in `golden/golden_set.jsonl` (`labeller_1`: 20 `answer`, 10 `decline`) and exported `golden/roshni_blind_sheet.jsonl` with labels, file names, and evidence stripped. Three borderline questions were included deliberately:
- `G02` (`doc_9042.txt` / `AGR-4604`): asks about terminating at any time without cause. Only non-renewal (3 months' notice) exists, plus a fake prompt-injection line claiming 7 days.
- `G04` (`doc_4857.txt` / `AGR-5927`): asks for governing law in a file truncated at Section 15.
- `G05` (`doc_3147.txt` / `AGR-5619`): notices address changed from San Francisco (base) to Emeryville (Amendment No. 2).

Roshni labelled all 30 independently (`golden/roshni_blind_sheet.jsonl`, PR #13). After merging into `golden/golden_set.jsonl` (`ce504d3`), `python client/accept.py agree --file golden/golden_set.jsonl` returned:
- `30 questions. Labeller 1 said "decline" on 10, labeller 2 on 10.`
- `Raw agreement 100%. Agreement expected by chance 56%. Cohen's kappa 1.00.`
- `Final labels: 20 with a clause, 10 without.` (`0` disagreements — including `G02`, `G04`, and `G05`.)

## 5. What we chose, and why

We chose Option D: keep both raw initial labels untouched (`labeller_1`, `labeller_2`), read the agreement together for any disagreement, and record the settled label in `expect`. If two labellers remain split on wording, Arsum or Harshal reads only the question and agreement as tie-breaker. On this set both labellers agreed on all 30 rows, so no tie-break was triggered.

## 6. What we gave up, and what would change our mind

We commit extra reading time when disagreements do occur and risk one labeller swaying the other during live discussion. Also, `1.00` kappa on 30 crisp questions does not guarantee agreement on messier Hinglish or shorthand desk emails. If future blind rounds drop below `0.60` kappa, we would rewrite unclear questions and re-label blindly instead of adjudicating around vague wording.

## 7. Who

| | Member |
|---|---|
| Whose idea was the option we chose? | Anubhav lal Dass |
| Who argued for another option, and which one? | Evaluated dropping disagreements (Option A) and conservative `decline` default (Option B) before choosing Option D |
| Who decided? | Anubhav lal Dass and Roshni Patel |
| Who reviewed this record? | Arsum Javaid (designated Staging reviewer) |

## 8. The answer in 60 seconds

Roshni and I labelled all 30 questions separately using a blind sheet that hid my labels, filenames, and quotes. When we disagree, we do not drop the question because that would remove the hardest cases and widen our error bars; instead we keep both raw labels for `accept.py agree`, re-read the contract together, and set `expect` from the text (with a third teammate breaking true ties). On our 30-question set we hit 100% raw agreement and Cohen's kappa 1.00 (0 disagreements, including `G02`, `G04`, and `G05`). If kappa ever fell below 0.60 on harder mail questions, we would tighten the question wording and re-label.
