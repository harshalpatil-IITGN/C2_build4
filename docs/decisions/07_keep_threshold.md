# Decision 7: How large must a change be before you keep it?

| | |
|---|---|
| Owner | Anubhav lal Dass, Evaluation Owner |
| Kind | Measure |
| Belongs to | Requirement R5, link E |
| Status | open (drafted 2026-12-29; finalize after baseline and first single-change runs) |

## 1. Why it matters to the desk

Our golden set has 30 questions (20 with a clause, 10 without). On a set that small, random luck can easily move a score by 1 or 2 questions. Keeping a "winner" that only moved inside noise wastes effort and can actually hurt the 100-question frozen test.

## 2. Options we considered

| Option | What it would cost |
|---|---|
| A. Keep any positive change (`> 0` questions gained) | Reacts quickly, but overfits to noise on 20/10 questions (just like the previous vendor's 11 tuning runs). |
| B. Require at least `2 × SE` using independent error bars | Simple rule, but overly strict on a small set because both systems are tested on the exact same questions (so independent SE double-counts question difficulty). |
| C. Paired comparison (`src/eval_check.py compare`): flips (`+gained / -lost`), paired SE, exact McNemar p-value, plus a hard guard against new false clauses | Slightly more work than eyeballing totals, but uses the real paired structure of our test and respects Counsel's asymmetry (false clauses cost more than wrong declines). |

## 3. What we read

| Source, with its link | What we read or tried there | What we took from it |
|---|---|---|
| Build 4 Brief (p. 12) and `client/accept.py` (`se`) | Checked how `accept.py` computes 1 SE: $\sqrt{p(1-p)/n}$ | On `n=20` answerables at 60%, 1 SE is ±11.0 pp; on `n=10` declines at 15%, 1 SE is ±11.3 pp. |
| Dietterich (1998), "Approximate Statistical Tests for Comparing Supervised Classification Learning Algorithms", *Neural Computation*, 10(7), 1895-1923 ([DOI](https://doi.org/10.1162/089976698300017197)) | Paired comparison of two systems on the same test set | McNemar's test looks only at discordant pairs (questions where A and B disagree), which gives better power than unpaired checks. |

## 4. What we tested ourselves

`src/eval_check.py compare` is implemented and smoke-tested on dummy predictions (not recorded as real results). Actual baseline and single-change numbers will be filled in here and in `docs/EVAL_LOG.md` once `results/golden/thin.jsonl` and follow-up single-change runs exist.

## 5. What we chose, and why

*(Provisional until baseline runs are scored.)* We plan to use Option C:
- **Keep** a change if it improves net score by more than 1 paired SE (or McNemar `p < 0.10` if paired with lower latency/tokens or a clear bug fix) **and** does not increase false clauses (unless explicitly justified in Decision 12).
- **Revert** if it regresses net score, adds false clauses without strong gain, or stays flat inside noise while adding complexity.
- Always list the exact flipped `qid`s in `docs/EVAL_LOG.md` and note when a move is smaller than noise.

## 6. What we gave up, and what would change our mind

With only 30 questions, real small improvements (+1 or +2 questions) can look inconclusive under McNemar's test. We would expand the golden set to 40-50 questions if multiple promising changes keep landing in the inconclusive zone.

## 7. Who

| | Member |
|---|---|
| Whose idea was the option we chose? | Anubhav lal Dass |
| Who argued for another option, and which one? | Pending team review after Row 1 baseline |
| Who decided? | Pending |
| Who reviewed this record? | Arsum Javaid (designated Staging reviewer) |

## 8. The answer in 60 seconds

At 30 questions, one question is 3.3 percentage points overall (5 points on the 20 answerables, 10 points on the 10 declines), and one standard error on 20 answerables is ±11 points. So I do not treat a tiny uptick as a win. Because every experiment runs on the exact same golden set, I compare runs pairwise—counting which questions flipped from wrong to right versus right to wrong, checking the paired SE and exact McNemar p-value via `src/eval_check.py compare`, and never keeping a change that adds false clauses without a strong reason.
