# Freeze readiness, 1 January 2027

Reviewed the supplied Build 4 brief, pages 4, 10-12 and 14-16,
against Retrieval_Owner at baba37a plus the decision finalization changes.
The brief requires R1-R8 evidence on main at freeze. Client targets are
reported honestly even when missed. Development success does not prove
performance on the 100 unseen questions.

## Client terms and current evidence

| Term | Minimum | Thin development | Final-flow development | Official status |
|---|---|---|---|---|
| Grounded answers | 98% | 14/14, passes | 18/18, passes | Pending |
| Right clause | 36/60 on official test | 11/20, 55%, below target | 17/20, 85%, above target | Pending |
| False clause | At most 6/40 on official test | 2/10, 20%, above limit | 1/10, 10%, within limit | Pending |
| Register contradictions | At least 10/14, at most 5 false alarms | Shared audit | 12/14, zero false alarms, passes | Locally verified |
| Desk personal data sent | Zero, nonempty call log | Shared log | 342 calls checked, zero detected, passes locally | Final committed log pending |

Counts come from results/golden/development/thin.json,
results/golden/flow/bm25_tok_strict_r1.json and client scorer checks.
Small development denominators carry substantial uncertainty.

## Requirements

| Requirement | Current evidence | Remaining work |
|---|---|---|
| R1 scripted ingest and >=8 damage types | src/ingest.py and docs/DATA_AUDIT.md, 14 documented types | Rebuild in release environment from private zip |
| R2 register check | CSV and passing scorer, 12/14, zero false alarms | Include CSV in reviewed release |
| R3 thin batch pipeline before improvements | src/run.py and saved thin predictions | Official baseline predictions and score |
| R4 >=24 questions, >=10 agreements, >=8 declines, two independent labels | 30 questions, 20 answerable and 10 declines, 15 files, raw agreement 100%, kappa 1.00 | Preserve agreed labels; keep frozen questions out of tuning |
| R5 baseline plus >=3 single-change rows with SE and keep/revert | docs/EVAL_LOG.md rows 1-8 | Record final-flow token cost if claiming it; current rows show call counts |
| R6 LangGraph state, conditional edge, bounded retry, decline, README diagram | src/flow.py, max one retry, docs/graph.png | Rehearse live answer and decline |
| R7 code verification, no missing quotes in final runs | Development check found zero missing quotes among 18 answers | Run check on both official prediction files |
| R8 all calls logged and masked, limitations documented | src/mask.py, src/llm_log.py, docs/DATA_RULES.md; current PII check passes | Review and commit the actual final-run call log, then pass PII check |

These are implementation/evidence assessments. Formal freeze acceptance is
pending promotion to main and completion of final artifacts.

## Work still pending besides Roshni's manual CSV

1. Roshni reviews and merges decisions 2, 6 and 10. Harshal rehearses each
   explanation unaided. These records disclose AI assistance and do not claim
   unrecorded discussions or completed review.
2. Harshal completes his CONTRIBUTIONS block with PRs #9 and #27, actual reviews,
   his decision evidence and a personal learning. Verify all members' entries.
3. Pin the versions actually used, including the separately installed Gradio
   dependencies, and verify a fresh environment can rebuild from the zip.
4. Freeze one exact final configuration. The flow CLI follows RETRIEVAL_MODE,
   currently thin in .env.example; set bm25 for the chosen final flow, four
   hits, temperature 0, top_p 1 and max one retry. The Gradio UI fixes BM25.
5. Anubhav coordinates one official run each for thin and final flow at the
   agreed freeze. Preserve both 100-row prediction files, scorer summaries and
   append-only results/test_runs.log. Do not use frozen scores for tuning.
6. Review the final nonempty model-call log for personal data and secrets,
   run the PII check and include the required reviewed log in the submission.
   The repository is public, so never commit keys or raw private material.
7. Fill the README official table from scorer output, with the actual commit
   and limits. The existing numbers are development results.
8. Record and assemble video/main.mp4 or video/LINK.md. Only video/README.md is
   present. Each member needs an on-screen chapter with running code, PRs,
   one decision with its number and one limitation.
9. Merge the reviewed release into main and create v1-freeze identifying the
   release evidence. Rehearse all six demo steps from that tag. No freeze tag
   or official final results are present in the inspected checkout.
10. Confirm Build 3 feedback text against the original LMS feedback; current
    FEEDBACK_LOG records themes. After presentation record actual Build 4
    feedback and address it for v2-improved.

## Six required live demo steps

D1 rebuild and show a damaged source before/after. D2 answer a panel-picked
golden question and open the quote. D3 decline an absent-clause question.
D4 show baseline, changes and error bars. D5 show a register contradiction
and run the privacy checker. D6 show the official run and shipping limitations.
D6 awaits official results; the whole demo still needs rehearsal.

## Known failure cases and scope limits

The final development run still gives one false clause (G02), and wrongly
declines G15, G17 and G22. G17 is an intentionally unlinked agreement.
Investigate during development before freeze without consulting frozen labels.

The Gradio UI restricts questions to exit/renewal topics and rejects agreement
IDs embedded in question text. The brief also includes exclusivity, minimum
purchases, liability and change-of-control questions. Use the full CLI flow
for those and panel-selected golden questions. A UI-only demonstration cannot
claim full brief coverage.
