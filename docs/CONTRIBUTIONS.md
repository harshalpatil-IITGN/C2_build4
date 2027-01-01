# Who did what

Marks are individual. Each member's marks rest on that member's own commits, reviews, answers and chapter in the video. This file is the map that points to that evidence; the evidence itself is the git history.

## Rules every member follows

1. Commit under your own GitHub account, with the name and email of that account.
2. Every change lands through a pull request reviewed by a named teammate. Nobody merges their own pull request.
3. Work done in a pair carries a `Co-authored-by:` line in the commit message for the second person.
4. Every member has a chapter in the video and explains their own part in it.
5. Any member may be asked about any part of the project, so read every pull request your team merges and every decision record in `docs/decisions/`.

## Roles

| Role | Member | Owns in code | Requirements | Decisions in `docs/DECISIONS.md` |
|---|---|---|---|---|
| Data Owner | Arsum Javaid ([@arsumjavaid-cs](https://github.com/arsumjavaid-cs)) | Ingest, the data audit, the register check | R1, R2 | 1, 5 and 9: which files and register rows can be trusted |
| Retrieval Owner | Harshal Patil ([@harshalpatil-IITGN](https://github.com/harshalpatil-IITGN)) | Chunking, the index, retrieval, the thin pipeline | R3 | 2, 6 and 10: what the retriever returns, and how much of it |
| Evaluation Owner | Anubhav lal Dass ([@AnubhavLD](https://github.com/AnubhavLD)) | The golden set, the evaluation log, the frozen-test runs | R4, R5 | 3, 7 and 11: whether a change is real or noise |
| Flow and Safety Owner | Roshni Patel ([@RoshniPatel24](https://github.com/RoshniPatel24)) | The LangGraph flow, the citation check, masking and the call log | R6, R7, R8 | 4, 8 and 12: when the assistant declines, and what may leave your code |

Team of three: the Retrieval Owner also takes R6, and the third member takes R7 and R8 with the evaluation work. A decision goes with its requirement.

## Branches, reviews and integration

This four-member team uses `main` for reviewed releases and `Staging` for integration. The long-lived owner branches are `Data_Owner` (Arsum), `Retrieval_Owner` (Harshal), `Evaluation_Owner` (Anubhav) and `Flow_and_Safety_Owner` (Roshni). Each owner pushes their work to their own branch, then opens a pull request (PR) **into `Staging`**. Do not push feature work directly to `Staging` or `main`. Each PR names its requirement or decision, changed result, test evidence and reviewer.

| PR source | Author | Designated reviewer and merger into `Staging` |
|---|---|---|
| `Data_Owner` | Arsum | Harshal (Retrieval Owner) |
| `Retrieval_Owner` | Harshal | Roshni (Flow and Safety Owner) |
| `Evaluation_Owner` | Anubhav | Arsum (Data Owner) |
| `Flow_and_Safety_Owner` | Roshni | Anubhav (Evaluation Owner) |

The designated reviewer reads the changed lines, runs the relevant local check, checks the GitHub Actions result, and merges only after the PR is ready. Request a second reviewer when an interface or data rule affects another role. The author never merges their own PR. Harshal coordinates an integration check on `Staging` after each merge; the role owner still owns any fix.

Before starting work and before opening or updating a PR, refresh your owner branch from `Staging`. Run these commands from a clean worktree, replacing `<Owner_Branch>` with your exact branch name:

```bash
git fetch origin
git switch <Owner_Branch>
git merge origin/Staging
# resolve conflicts locally, run the relevant checks, then:
git push origin <Owner_Branch>
```

After the designated reviewer merges your PR, run the same fetch/merge/push sequence so your branch includes everyone's accepted work. Use a regular merge; do not force-push or rewrite a teammate's commits. If your worktree is not clean, commit your work to your branch first or stash it before syncing. Review changes pulled from other roles so you can explain the integrated system.

GitHub Actions runs the safe `CI` check on PRs to `Staging` or `main`, and on pushes to either branch. It checks Python syntax, the client's supplied sample answers, and that the Git-ignored handover is absent from tracked files. CI uses no model key, private handover archive or frozen-test run. Owners run the data-dependent and model-dependent checks locally and put non-sensitive results in their PR. Once the integrated build and evidence are ready, Harshal opens a `Staging` -> `main` release PR; Roshni reviews and merges it after the team checks the demo and results. The release is the reviewed `main` commit tagged `v1-freeze`; there is no deployed service in this brief. After that merge, fast-forward `Staging` from `main` and sync every owner branch from `Staging` using the commands above.

The same `CI` workflow can also be started manually on `Staging` or `main` when the team needs an immediate check.

## Members

Each member fills the remaining evidence fields in their own block and commits those changes under their own account.

### Arsum Javaid ([@arsumjavaid-cs](https://github.com/arsumjavaid-cs))

| Field | Entry |
|---|---|
| Role | Data Owner (R1, R2) |
| Pull requests I wrote | #1 (R1 zip-only ingest pipeline, data audit with 14 damage types, Decision 1), #3 (R2 register contradiction checker `12/14, 0 FA`, Decision 5), #4 (Decision 9 closed-loop swapped-file recovery in `ingest.py`, bonus Decision 13, `docs/RESEARCH_AND_ARCHITECTURE.md` with pros/cons + User Journey & HLD diagrams, Day 1 & Day 2 AI logs), #20 (updated Data Owner contributions log), #28 (completed `README.md` architecture/runbook/decisions/limitations and Build 3->4 `docs/FEEDBACK_LOG.md`) |
| Pull requests I reviewed | #5 (Anubhav's 30-question golden set draft, blind sheet, `src/eval_check.py`, Decisions 3 & 7 drafts), #15 (Anubhav's merged Roshni blind labels, `accept.py agree` kappa 1.00, Day 2 cross-checks), #17 (Anubhav's Day 3 flow evaluation runs, finalized Decisions 3, 7, 11), #21 (Anubhav's Day 3 AI log and updated `docs/CONTRIBUTIONS.md`) |
| Decision records I own, in `docs/decisions/` | 1, 5, 9, and bonus Decision 13 |
| One decision I took, and the number behind it | Decision 5: canonical normalization + swapped-file short-circuit moved `accept.py register` from 11/14 (3 false alarms) to 12/14 (0 false alarms); Decision 9 closed-loop recovery auto-healed swapped `AGR-9075` <-> `AGR-8142` in `agreement_mapping.json` |
| One thing I got wrong, and what it taught me | Initial loose 50% party-token match let the generic word "performance" match "Phoenix Performance LLC", hiding a swapped file (`AGR-8142`) and causing 3 cascading false alarms; requiring the primary distinctive token fixed all 3 |
| My chapter in the video | Data Owner chapter |

### Harshal Patil ([@harshalpatil-IITGN](https://github.com/harshalpatil-IITGN))

| Field | Entry |
|---|---|
| Role | Retrieval Owner (R3) |
| Pull requests I wrote | [#2](https://github.com/harshalpatil-IITGN/C2_build4/pull/2) (R3 Chroma indexing, agreement-scoped retrieval & thin runner), #9 (BM25/hybrid evaluation, `thin_k2` ablation, passage coverage audit & Decisions 2/6/10 drafts), #27 (local Gradio Partner Desk UI & manual review guide), #30 (finalized Decisions 2, 6, 10 & `docs/FREEZE_READINESS.md`) |
| Pull requests I reviewed | #1, #3, #4, #20, #28 (Arsum's Data Owner PRs into `Staging`) |
| Decision records I own, in `docs/decisions/` | 2, 6, 10 |
| One decision I took, and the number behind it | Decision 6 & Decision 2: moving from dense baseline `thin` (11/20 right, 2/10 false) to pure local BM25 (14/20 right, 1/10 false) with 220-word / 40-word overlap passages (20/20 quote coverage vs 17/20 at zero overlap) beat hybrid fusion (12/20) with zero query-embedding API cost |
| One thing I got wrong, and what it taught me | Testing `k=2` (`thin_k2`) to cut prompt tokens dropped right clauses from 11/20 to 9/20 (-3.3 +/- 5.7 pp, reverted) because legal exceptions often rank 3rd or 4th, and zero-overlap `220/0` windows split 3 of 20 golden quotes; keeping `k=4` and 40-word overlap restored 20/20 passage coverage |
| My chapter in the video | Retrieval Owner chapter |

### Anubhav lal Dass ([@AnubhavLD](https://github.com/AnubhavLD))

| Field | Entry |
|---|---|
| Role | Evaluation Owner (R4, R5) |
| Pull requests I wrote | #5 (golden set draft, blind sheet, `src/eval_check.py`, `docs/EVAL_LOG.md`, Decisions 3 & 7 drafts), #15 (merged Roshni blind labels, Day 2 cross-checks), #17 (flow runs in `EVAL_LOG.md`, `kappa=1.00`, Decisions 3/7/11 finalized) |
| Pull requests I reviewed | #7 (`src/mask.py`, `docs/DATA_RULES.md`, Decision 4 draft), #13 (`src/flow.py`, `src/verify.py`, `docs/graph.png`, blind labels, Decisions 4/8/12) |
| Decision records I own, in `docs/decisions/` | 3, 7, 11 |
| One decision I took, and the number behind it | Decision 7: paired flips + exact McNemar test rejected `thin_k2` (`-3.3 +/- 5.7 pp`, `p=1.0000`) and `bm25_tok_r1` (`2/10` false clauses on `G24`), while tracking `bm25_tok_strict_r1` at `17/20` right, `1/10` false (`+23.3 +/- 11.2 pp` vs `thin`, `p=0.0923`); Decision 3 hit 100% raw / kappa `1.00` on blind labels |
| One thing I got wrong, and what it taught me | Early draft had straight apostrophes in `G23` (`doc_3322.txt` cp1252 uses curly `’`) and placeholder IDs; checking directly against Arsum's `data/clean/contracts/` and `agreement_mapping.json` fixed both (`0` exact substring misses) |
| My chapter in the video | Evaluation Owner chapter |

### Roshni Patel ([@RoshniPatel24](https://github.com/RoshniPatel24))

| Field | Entry |
|---|---|
| Role | Flow and Safety Owner (R6, R7, R8) |
| Pull requests I wrote | #7 (R8 masking module, data rules, Decision 4 draft), #13 (`src/flow.py`, `src/verify.py`, `docs/graph.png`, blind labels, Decisions 4/8/12), #25 (signature-line name masking in `src/mask.py`, updated `docs/DATA_RULES.md` and Decision 4) |
| Pull requests I reviewed | #2 (R3 Chroma indexing, agreement retrieval, and thin answer runner), #9 (R3 BM25/hybrid retrieval comparisons, Decisions 2/6/10 evidence drafts), #27 (Gradio Partner Desk UI and manual review checklist), #30 (finalized retrieval Decisions 2/6/10 and `docs/FREEZE_READINESS.md`) |
| Decision records I own, in `docs/decisions/` | 4, 8, 12 |
| One decision I took, and the number behind it | Decision 8: exact contiguous word-token verification + strict decline prompt moved `src/flow.py` (`bm25`) from 13/20 right / 1/10 false (`bm25_r1`, 7 wasted retries) to 17/20 right / 1/10 false (`bm25_tok_strict_r1`, 18/18 grounded, 2 retries) |
| One thing I got wrong, and what it taught me | Strict raw substring matching failed curly-apostrophe clauses (7 retries recovered 0), and fixing it exposed `G24` as a prompt-level clause substitution (breach vs convenience); matching word tokens and explicitly forbidding substitution fixed both without loosening grounding |
| My chapter in the video | Flow and Safety Owner chapter |
