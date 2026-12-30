# Decision 7: How large must a change be before you keep it?

| | |
|---|---|
| Owner | Anubhav lal Dass, Evaluation Owner |
| Kind | Measure |
| Belongs to | Requirement R5, link E |
| Status | decided on 2026-12-30 |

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

Applied `python -m src.eval_check compare` across all 7 single-change runs logged in `docs/EVAL_LOG.md` (`n=30`, 20 answer / 10 decline, `kappa=1.00` merged set):
- `bm25` vs `thin`: `+13.3 +/- 10.3 pp` (`+7/-3`, `p=0.3438`, false `2/10 -> 1/10`) -> keep candidate.
- `hybrid` vs `thin`: `+6.7 +/- 6.6 pp` (`+3/-1`, `p=0.6250`, false `2/10 -> 1/10`) -> smaller than `bm25`.
- `thin_k2` vs `thin`: `-3.3 +/- 5.7 pp` (`+1/-2`, `p=1.0000`) -> revert.
- `bm25_r0` vs `bm25`: `-3.3 +/- 3.3 pp` (`+0/-1`, `p=1.0000`) -> raw substring hurt `G07`.
- `bm25_r1` vs `bm25_r0`: `0.0 +/- 0.0 pp` (`+0/-0`, `p=1.0000`) -> 7 retries recovered 0.
- `bm25_tok_r1` vs `bm25_r1`: `+10.0 +/- 7.2 pp` (`+4/-1`, `p=0.3750`, false `1/10 -> 2/10`) -> revert (failed false-clause term on `G24`).
- `bm25_tok_strict_r1` vs `bm25_tok_r1`: `+3.3 +/- 3.3 pp` (`+1/-0`, `p=1.0000`, fixed `G24`).
- Overall `bm25_tok_strict_r1` vs `bm25`: `+10.0 +/- 5.5 pp` (`+3/-0`, `p=0.2500`); vs `thin`: `+23.3 +/- 11.2 pp` (`+10/-3`, `p=0.0923`, passes all 3 client terms).

## 5. What we chose, and why

We chose Option C:
- **Keep** a change if it improves net score by more than 1 paired SE (or pairs a clean bug/safety fix with non-worse accuracy) **and** does not increase false clauses above the `15%` term limit.
- **Revert** if it regresses net score, pushes false clauses up (as `bm25_tok_r1` did on `G24`), or sits flat inside noise while adding complexity (as `thin_k2` and `bm25_r1` did).
- Always log the exact flipped `qid`s, paired SE, and McNemar `p` in `docs/EVAL_LOG.md` so we never confuse directional wins (`bm25_tok_strict_r1` vs `thin`, `p=0.0923`) with strong statistical significance.

## 6. What we gave up, and what would change our mind

With 30 questions, real gains of +1 to +3 questions remain statistically underpowered (`bm25` vs `bm25_tok_strict_r1` was `+3/-0`, `p=0.2500`). We would expand the golden set to 40-50 questions before tuning further if future iterations keep landing between 0 and 1.5 paired SEs.

## 7. Who

| | Member |
|---|---|
| Whose idea was the option we chose? | Anubhav lal Dass |
| Who argued for another option, and which one? | Checked unpaired `accept.py` SE bars (Option B) across Harshal's PR #9 and Roshni's PR #13 runs before settling on Option C |
| Who decided? | Anubhav lal Dass |
| Who reviewed this record? | Arsum Javaid (designated Staging reviewer) |

## 8. The answer in 60 seconds

On 30 questions (20 answerable, 10 declines), one standard error on the 20 answerables is ±11 points, so eyeballing totals misleads. Because every run uses the exact same golden set, I compare runs pairwise with `src/eval_check.py compare`: exact flips, paired SE, exact two-sided McNemar `p`, and a hard check against new false clauses. That rejected `thin_k2` (`-3.3 +/- 5.7 pp`), caught `bm25_tok_r1` failing the false-clause term (`2/10` on `G24`), and honestly showed that our best flow (`bm25_tok_strict_r1`, `17/20` right, `1/10` false, `18/18` grounded) beats `thin` by `+23.3 +/- 11.2 pp` (`p=0.0923`) — strong directionally, yet still worth reporting with its error bar.
