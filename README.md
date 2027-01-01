# ClauseGuard: exit and renewal answers for the Partner Desk

ClauseGuard answers exit, renewal, notice, and clause questions for the Partner Desk (North America) across 41 partner agreements, returning a concise answer backed by 1–3 verbatim quotes and exact source filenames verified in code. When an agreement is silent or truncated on the point, it declines plainly with a reason instead of guessing, and it masks all desk personal data before any external model call.

Build 4, Cohort 2, IIT Gandhinagar PG Diploma in AI-ML and Agentic AI Engineering. Amul is named to make the scenario concrete; Amul did not supply this project or its data. The situation and every business figure are invented for teaching. The agreement texts come from CUAD v1 (The Atticus Project, CC BY 4.0).

## Where we stand against the client's terms

Frozen-test run at tag `v1-freeze`, commit `f261a9d`, written by `client/accept.py test` on 2027-01-02 (`results/test_runs.log`). Numbers copied verbatim from `results/final/thin.json` and `results/final/flow.json`.

| System | Quotes found in the cited file, at least 98% | Right clause (of 60), at least 60% | False clause (of 40), at most 15% | Register contradictions found (of 14), at least 10 | Personal data in model calls, none |
|---|---|---|---|---|---|
| Thin pipeline (`thin`) | **48/48 (100% — PASS)** | 31/60 (51.7% ± 6.5 pp — FAIL) | 11/40 (27.5% ± 7.1 pp — FAIL) | **12 of 14, 0 false alarms (PASS)** | **0 leaks across 302 calls (PASS)** |
| Final flow (`flow`, `bm25` + LangGraph + word-token check, max 1 retry) | **42/42 (100% — PASS)** | 31/60 (51.7% ± 6.5 pp — FAIL) | 7/40 (17.5% ± 6.0 pp — FAIL) | **12 of 14, 0 false alarms (PASS)** | **0 leaks across 302 calls (PASS)** |

*Full 100-question breakdown: `thin` scored `31` right, `6` wrong clause, `23` wrongly declined, `29` correct decline, `11` false clause (`98` embed + `98` chat calls); `flow` scored `31` right, `4` wrong clause, `25` wrongly declined, `33` correct decline, `7` false clause (`0` embed + `106` chat calls) — cutting false clauses by **10.0 pp (`11/40 -> 7/40`)** and wrong clauses (`6 -> 4`) while holding **100% grounded quotes** and **0 PII leaks**.*

*Development benchmark on our 30-question double-labelled golden set (`kappa = 1.00`, `docs/EVAL_LOG.md` Row 8): `bm25_tok_strict_r1` achieved **18/18 (100%)** grounded quotes, **17/20 (85% ± 8.0 pp)** right clause, **1/10 (10% ± 9.5 pp)** false clause, and **0** PII leaks across logged calls — up from **11/20 (55%)** right and **2/10 (20%)** false on `thin`.*

**Recommendation:** Do **not** ship ClauseGuard for autonomous partner replies yet — use it only in analyst-assisted mode for `v1` and prioritize bringing false clauses down from **7/40 (17.5% ± 6.0 pp)** to at or below Counsel's **6/40 (15%)** limit (and lifting right-clause recall from **31/60, 51.7%** above **36/60, 60%**) in `v2-improved`.

## How to run it

Place the private handover archive at `handover/partner_desk_handover.zip` (SHA-256 `AB01270ECAD2BDAC0FC986D46013552126B891328846CE92C8DACB85CC8B4ED0`), copy `.env.example` to `.env`, and set `LLM_PROVIDER` (`openai` or `openrouter`) with the matching API key (or pass `--offline` for local zero-API checks). See [src/README.md](src/README.md) for provider flags.

```bash
pip install -r requirements.txt
python src/ingest.py                                                        # rebuild clean corpus & verified mapping from zip
python src/register_check.py                                                # audit legacy register vs. agreements (R2)
python client/accept.py register --file results/register_check.csv          # verify register score (12/14, 0 false alarms)
python -m src.index                                                         # build local Chroma index (use --offline for zero API)
RETRIEVAL_MODE=bm25 python -m src.flow --agreement-id AGR-4169 --question "What renewal term follows the initial term?"
RETRIEVAL_MODE=bm25 python -m src.flow --questions golden/golden_set.jsonl --out results/golden/flow/check.jsonl
python client/accept.py score --key golden/golden_set.jsonl --pred results/golden/flow/check.jsonl
python client/accept.py pii --log logs/llm_calls.jsonl                      # verify 0 personal-data leaks
```

**Runtime & token budget:** Measured locally on a standard laptop (`ingest.py` **~2.7 s**, `register_check.py` **~1.5 s**, `src.index --offline` **~47 s**; hosted `src.index` **~15–30 s**; single question **~2–4 s**). Hosted Q&A averages **~1,294–1,310 tokens/question** (`docs/EVAL_LOG.md`, `gpt-4o-mini` at `temperature=0, top_p=1`, `k=4`).

## Context

```mermaid
flowchart LR
    subgraph DESK["INSIDE THE PARTNER DESK (Trust Boundary)"]
        U["Desk Users<br/>Head of Desk · Desk Analyst · Legal Counsel · Finance"]
        APP["ClauseGuard Assistant<br/>Ingest · Register Check · Scoped BM25/Chroma · LangGraph Flow · Code Verifier"]
        STORE["Local Records<br/>44 Raw Contract Files · Legacy Register · FY 2025-26 Ledger"]
        MASK["PII Masking & Call Log<br/>src/mask.py -> src/llm_log.py -> logs/llm_calls.jsonl"]
        U <-->|"Questions / Verbatim Quotes or Decline"| APP
        APP -->|"Reads only, never writes"| STORE
        APP --> MASK
    end

    subgraph EXT["OUTSIDE CONTROL (Hosted API)"]
        LLM["Hosted LLM & Embedding API<br/>OpenAI / OpenRouter"]
    end

    MASK -->|"ONLY public agreement text + masked questions"| LLM
    LLM -->|"Draft JSON quotes"| APP
```

**Trust boundary rule:** Only public CUAD agreement text, internal `AGR-XXXX` IDs, and PII-masked questions may cross to the hosted model API — staff names, emails, phone numbers, bank accounts, payment references, API keys, and internal circular `doc_6592.txt` never leave the desk (`docs/DATA_RULES.md`). For our full 4-system existing-solutions research comparison, User Journey diagram, and component-level HLD, see [docs/RESEARCH_AND_ARCHITECTURE.md](docs/RESEARCH_AND_ARCHITECTURE.md).

## The flow

![ClauseGuard LangGraph flow](docs/graph.png)

* **`guard`:** Masks desk PII from the incoming question via `src/mask.py` and immediately routes blocked/empty inputs to `decline`.
* **`retrieve`:** Queries Harshal's agreement-scoped retriever (`BM25` over verified `agreement_mapping.json`, slicing merged `doc_3147.txt` by section) and routes to `decline` if no readable passage exists.
* **`draft`:** Re-verifies chunk masking and calls `gpt-4o-mini` through `src/llm_log.py` with the strict no-substitution prompt (passing verifier feedback on a retry).
* **`verify`:** Runs `src/verify.py` (word-token verbatim check, 5–120 words, 1–3 quotes); routes valid citations to `answer`, retryable format/quote errors back to `draft` up to `max_retries=1`, and exhausted/absent answers to `decline`.
* **`answer`:** Emits the verified verbatim quotes with exact source filenames (`route: "answer"`).
* **`decline`:** Emits a plain decline with the explicit reason and empty citations (`route: "decline"`).

## The decisions behind it

* **Excluding junk, duplicates, drafts, and internal circular PII ([Decision 1](docs/decisions/01_excluded_files.md)):** Deterministic rules in `src/ingest.py` excluded 7 invalid entries (including PII-bearing circular `doc_6592.txt`) and repaired HTML/page-headers/109 hyphen breaks, lifting damaged-passage quote verification from 42%–73% raw to 100% (`120/120` corpus sweep).
* **Trust-but-verify routing over a flawed register ([Decision 9](docs/decisions/09_register_trust.md)):** Rather than trusting `FILE_REF` blindly, `src/ingest.py` verifies party names against contract text and auto-recovers the 2 swapped register links (`AGR-9075` <-> `AGR-8142`) inside `agreement_mapping.json` while keeping raw values in `register_non_pii.csv` for R2 (`12/14`, `0` false alarms).
* **Code-verified quotes & strict decline threshold ([Decision 8](docs/decisions/08_draft_checks_and_retries.md) & [Decision 12](docs/decisions/12_when_to_decline.md)):** Switching from raw substring matching to word-token verification + the strict no-substitution prompt with max 1 retry moved golden-set performance from `13/20` to `17/20 (85%)` right clauses while cutting false clauses back to `1/10 (10%)`.

All 13 decision records are indexed in [docs/DECISIONS.md](docs/DECISIONS.md).

## What we would not ship yet

1. **Unlinked agreements cannot be retrieved by ID (`doc_1697.txt`, golden `G17` & `G18`):** Because `src/retrieve.py` scopes strictly by `AGR_ID` via `agreement_mapping.json`, agreements missing from the register always decline (`2/3` of our remaining `wrongly declined` errors on `bm25_tok_strict_r1`).
2. **Residual clause-substitution false positive (`G02` on `doc_9042.txt`, `1/10` = 10% false clause on golden set):** Even after stripping the prompt injection and adding the strict prompt rule, the LLM still once confused a non-renewal clause with termination without cause; counsel requires tighter false-clause control before autonomous use.
3. **Truncated source files & subtle register edge cases:** `doc_4857.txt` (`AGR-5927`) arrived cut off mid-sentence at Section 15 (later clauses cannot be answered until the desk provides a complete scan), and `src/register_check.py` intentionally skips 2 of 14 subtle parent/subsidiary and secondary-date differences to keep false alarms at `0`.
