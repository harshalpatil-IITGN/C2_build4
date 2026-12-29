# Retrieval baseline (R3)

Run from the repo root in PowerShell. Chroma uses a local PersistentClient at
`data/index/`. There is no database server or Chroma account to configure.
The clean corpus, index, development logs and local results are ignored.

## First checkout

Use your own account. Pick your branch in place of Evaluation_Owner.
Keep the long-lived branches after merging.

```powershell
git clone https://github.com/harshalpatil-IITGN/C2_build4.git
cd C2_build4
git switch Evaluation_Owner
git fetch origin
git merge origin/Staging
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Copy the private kit's original zip to `handover/partner_desk_handover.zip`.
Keep your own API keys in .env. Rebuild the derived data locally.
If PowerShell blocks activation, run .\.venv\Scripts\python.exe in place of python.

## Local checks

```powershell
python src/ingest.py
python -m src.index --offline
python -m src.retrieve --offline AGR-4169 "What is the renewal term?"
python -m src.run --offline --questions client/sample_questions.jsonl --out results/local/smoke.jsonl
python client/accept.py check --pred results/local/smoke.jsonl
```

Offline mode uses hashed word counts with cosine distance. Inspect the retrieved
text with src.retrieve. Offline src.run deliberately declines every question.
Use it to check wiring only. Keep the frozen test sealed until the freeze.

## Hosted baseline

Before any model call agree docs/DATA_RULES.md. Roshni provides
`src.mask.mask(question) -> str` for hosted questions, returning an empty
string for blocked inputs. Verify that integration locally first. The hosted
index sends only the cleaned public contract passages to the embedding API.
It costs tokens on every rebuild. Reuse the index between runs.

Set LLM_PROVIDER=openai with OPENAI_API_KEY, or LLM_PROVIDER=openrouter with
OPENROUTER_API_KEY. Existing shell variables take priority over .env. Both
routes use text-embedding-3-small and gpt-4o-mini (openai/ prefix on OpenRouter).
Build once per provider and rebuild after changes to data or passage settings.

```powershell
python -m src.index
python -m src.run --question "What is the renewal term?" --agreement-id AGR-4169
python -m src.run --questions client/sample_questions.jsonl --out results/local/sample.jsonl
python client/accept.py check --pred results/local/sample.jsonl
python client/accept.py pii --log logs/llm_calls.jsonl
```

Once the golden set is agreed, have Evaluation run the baseline first.

```powershell
python -m src.run --questions golden/golden_set.jsonl --out results/golden/thin.jsonl
python client/accept.py check --pred results/golden/thin.jsonl
python client/accept.py score --key golden/golden_set.jsonl --pred results/golden/thin.jsonl --out results/golden/thin.json
```

## Module handoff

- Data supplies data/clean/contracts, ingest_report.json and agreement_mapping.json.
  The index reads the file list from the report. It splits doc_3147.txt at the
  reported amendment heading using the ID assignment in docs/DATA_AUDIT.md.
  Confirm that assignment during R2. Missing IDs decline. The current baseline
  trusts matched file references, including any remaining register errors.
- Flow can reuse `Retriever(Models()).retrieve(question, agreement_id, k=4)`.
  Results carry file, chunk, section, text and cosine distance (lower is closer).
  The hosted path masks the question before embedding. Flow must also mask its
  own outbound calls and enforce the final citation, privacy and decline rules.
- The initial settings are 220 words with 40 words of overlap, four passages,
  and a single extractive answer attempt. The runner uses only qid, agreement_id
  and question. A valid answer consists of one to three verified source quotes.
  Record decisions 2, 6 and 10 in your own words using the team's measurements.
- All hosted requests use src.llm_log.logged_call. The log includes prompts and
  errors. Keep development logs local. Collect the required final log in a clean
  release workspace, inspect it and run the PII scorer before explicitly staging
  the reviewed file with git add -f logs/llm_calls.jsonl in the private repo.
