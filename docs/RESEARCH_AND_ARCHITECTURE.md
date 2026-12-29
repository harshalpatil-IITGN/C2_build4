# Research, User Journey, and System Architecture (HLD)

This document captures our comparison of existing contract-review solutions, the Partner Desk user journey with decision points, and the end-to-end High-Level Design (HLD) with its privacy trust boundary.

---

## 1. Research: Existing Solutions & Pros/Cons Comparison

Before designing our Build 4 assistant, we compared four real-world approaches used for commercial contract review against the Partner Desk's strict legal and privacy terms (verbatim quote verification, explicit decline when silent, PII trust boundary, and measurable accuracy on 100 acceptance questions).

| Solution / Approach | How It Works | Pros | Cons / Why It Fails the Partner Desk's Terms |
|---|---|---|---|
| **1. Ctrl+F / Keyword Search (PDF/Text Reader)** | Exact substring matching across files | Zero hallucination; 100% deterministic; zero API cost; no PII leaves the desk | Fails completely when desk phrasing differs from legal wording (e.g. *"walk away without a reason"* vs. *"terminate without cause"*); fails on hyphen-broken words (`exclu-\nsive`) and internal `AGR-XXXX` IDs not present in the contract text. |
| **2. Gemini Notebook / NotebookLM** | Managed consumer RAG notebook over uploaded documents with inline citations | Plain-English Q&A; fast zero-code setup; cites source passages | Citations must be verified manually by a human; cannot enforce a code-level quote-in-file gate before returning an answer; no programmatic PII masking/audit log (`accept.py pii`) before upload; cannot run a repeatable 100-question acceptance benchmark or register cross-check. |
| **3. Commercial Legal AI (e.g., JPMorgan COIN, Kira Systems, Harvey)** | Enterprise contract intelligence platforms with legal clause extractors and workflows | Proven at industrial scale (JPMorgan COIN automated ~360,000 lawyer-hours/year); strong domain templates and enterprise SLAs | High licensing cost and long procurement/onboarding cycles; black-box vendor accuracy numbers (like the desk's prior vendor claiming "94%" that failed counsel's absence test); overkill for a 41-agreement proof of concept before the method is proven. |
| **4. Vanilla Unverified RAG (Chunk -> Embed -> LLM)** | Standard vector retrieval feeding top-k chunks directly into an LLM prompt | Easy to build; handles semantic paraphrases well | Hallucinates confident answers when a contract is silent (red "false clause" failure — e.g. *Moffatt v. Air Canada*, *Mata v. Avianca*); quotes paraphrased text that fails verbatim verification; breaks on dirty files (HTML, page headers, prompt injections, swapped register pointers). |
| **Our Build 4 Contract Assistant** | Deterministic zip-only ingest + R2 register audit + trust-but-verify file routing + Chroma/BM25 retrieval + PII masking (`llm_log.py`) + LangGraph decline flow + code quote verifier | Rebuilds clean corpus from raw zip in one command; auto-recovers swapped register pointers (`AGR-9075` <-> `AGR-8142`); verifies every quote word-for-word in code before output; treats "decline" as a first-class graph path; logs and proves 0 PII leaks; measured against a two-labeller golden set with standard errors. | Requires upfront deterministic cleaning rules tailored to handover damage patterns; relies on external hosted LLM/embedding APIs (mitigated by masking + call log) rather than an on-prem model; scoped to single-agreement exit/renewal Q&A in v1. |

---

## 2. Business Relevance & User Journey (With Decision Points)

**Who benefits:**
- **Head of Partner Desk:** Checks exit/renewal windows before partner calls to prevent missed notice deadlines and unwanted auto-renewals.
- **Desk Analyst:** Answers incoming manager queries (often sent by email, in shorthand, or with only an `AGR-XXXX` ID) in seconds instead of manually reading 41 contracts.
- **Legal Counsel:** Gets word-for-word quoted clauses with exact filenames she can verify immediately, and an honest decline whenever an agreement has no clause on the point.
- **Finance Controller:** Keeps staff names, emails, phones, and bank/payment details strictly inside the desk's trust boundary.

```mermaid
flowchart TD
    U["1. Desk Analyst submits question (e.g. AGR-8171 renewal notice)"] --> M["2. PII Masking Gate (src/mask.py)"]
    M --> D1{"Contains desk PII?"}
    D1 -- "Yes" --> M2["Mask names, emails, phones, bank/payment refs before any API call"]
    D1 -- "No" --> R1
    M2 --> R1["3. Trust-but-Verify Register Lookup (data/clean/agreement_mapping.json)"]
    R1 --> D2{"Valid file mapped?"}
    D2 -- "No (e.g. AGR-5905 missing)" --> DEC1["DECLINE: Agreement file not in pack (no hallucination)"]
    D2 -- "Swapped (AGR-9075 / AGR-8142)" --> REC["Auto-recover verified file via R2 party-name match"]
    D2 -- "Yes (verified)" --> RET["4. Scoped Retrieval (Chroma + section filter for merged doc_3147.txt)"]
    REC --> RET
    RET --> D3{"Relevant clause passage found?"}
    D3 -- "No / below threshold" --> DEC2["DECLINE: Agreement has no clause on this point"]
    D3 -- "Yes" --> LLM["5. Answer Draft via logged_call() -> logs/llm_calls.jsonl"]
    LLM --> VER["6. Code Quote Verifier (src/verify.py): 5-120 words present in cited file?"]
    VER --> D4{"All quotes verified in file?"}
    D4 -- "No & retries left" --> LLM
    D4 -- "No & retry cap hit" --> DEC3["DECLINE: Cannot verify verbatim clause in file"]
    D4 -- "Yes" --> ANS["7. ANSWER: Concise summary + 1-3 verbatim quotes + exact filename"]
```

---

## 3. High-Level Design (HLD) & Trust Boundary

```mermaid
flowchart LR
    subgraph RAW["Client Handover (Local, Git-Ignored)"]
        ZIP["handover/partner_desk_handover.zip<br/>44 contract texts + nested zip + register + ledger + mails"]
    end

    subgraph DATA["Data Layer (Data Owner — R1 & R2)"]
        ING["src/ingest.py<br/>1. Open nested zips & decode encodings<br/>2. Exclude 7 junk/empty/circular/dup/draft files<br/>3. Strip HTML, page headers, hyphens, prompt injection<br/>4. Auto-recover swapped FILE_REFs (Decision 9)"]
        CLEAN["data/clean/ (PII-Free)<br/>40 clean UTF-8 contracts<br/>agreement_mapping.json<br/>ingest_report.json<br/>register_non_pii.csv"]
        REGCHK["src/register_check.py<br/>Canonical law/date/party/file audit<br/>-> results/register_check.csv (12/14, 0 FA)"]
    end

    subgraph RET["Retrieval Layer (Retrieval Owner — R3)"]
        IDX["src/index.py<br/>Chunking + Chroma index<br/>(section-tagged for merged doc_3147.txt)"]
        RTV["src/retrieve.py<br/>Scoped retrieval by verified file"]
    end

    subgraph FLOW["Flow & Safety Layer (Flow & Safety Owner — R6, R7, R8)"]
        MASK["src/mask.py<br/>PII redaction before model boundary"]
        GRAPH["src/flow.py (LangGraph)<br/>State + conditional edges + retry cap + decline path"]
        VRF["src/verify.py<br/>Code-level quote-in-file verification"]
        LOG["src/llm_log.py<br/>-> logs/llm_calls.jsonl"]
    end

    subgraph EXT["OUTSIDE TRUST BOUNDARY (External API)"]
        API["Hosted LLM & Embedding API (OpenRouter)<br/>Receives ONLY public contract text + masked queries"]
    end

    subgraph EVAL["Evaluation Layer (Evaluation Owner — R4 & R5)"]
        GOLD["golden/golden_set.jsonl<br/>24+ Qs, 2 independent labellers (kappa)"]
        SCORER["client/accept.py<br/>check | agree | score | register | pii | test"]
        ELOG["docs/EVAL_LOG.md + results/"]
    end

    ZIP --> ING --> CLEAN
    CLEAN --> REGCHK
    CLEAN --> IDX --> RTV
    RTV --> GRAPH
    MASK --> GRAPH
    GRAPH --> LOG --> API
    API --> GRAPH --> VRF
    GOLD --> GRAPH
    VRF --> SCORER --> ELOG
    REGCHK --> SCORER
    LOG --> SCORER
```

---

## 4. Key Trade-Offs & Known Limitations (Stated Upfront)

### Key Data-Layer Architectural Trade-Offs
1. **Rule-based exclusion & deterministic cleaning (Decision 1) vs. indexing raw files:** Deterministic cleaning adds ~400 lines of auditable code, but moved quote verification on damaged HTML, page-header, and hyphen-break passages from **42%–73% FAIL** to **100% PASS** (`120/120` corpus sweep) and stopped internal circular PII (`doc_6592.txt`) and prompt injection (`doc_9042.txt`) from ever reaching the index.
2. **100% precision canonical register checking (Decision 5) vs. aggressive recall:** Tightening party matching to require the primary distinctive token cut false alarms from **3 to 0** while raising true detections from **11/14 to 12/14** (`PASS`), consciously accepting 2 subtle misses rather than flooding counsel with false alarms.
3. **Trust-but-verify file recovery (Decision 9) vs. blind register lookup:** Auto-recovering swapped files (`AGR-9075` <-> `AGR-8142`) in `agreement_mapping.json` protects retrieval from quoting the wrong company's contract while preserving raw register values in `register_non_pii.csv` for R2 auditing.

### Known Limitations (What We Would Not Ship to Production Yet)
1. **Truncated source file (`doc_4857.txt` / `AGR-5927`):** Ends mid-sentence in Section 15; any clause that appeared later in the original contract cannot be recovered from the handover zip and must be declined until the desk supplies a complete scan.
2. **Header-based non-agreement & draft detection:** `src/ingest.py` detects circulars and drafts from opening banners (`INTERNAL CIRCULAR`, `DRAFT ... NOT FOR EXECUTION`); a future handover batch with unlabeled memos would require a lightweight document classifier.
3. **Subtle entity & secondary-date register differences (2 of 14 unflagged in R2):** Parent-vs-subsidiary variations sharing a primary brand name (e.g. `Fonterra Co-operative Group` vs. `Fonterra (USA)`) and signature-vs-effective date edge cases are intentionally left unflagged to guarantee `0` false alarms.
