# R3 retrieval and onboarding

Harshal Patil | Codex (GPT-6.2) | Tuesday, 29 December 2026

## Request

Explain the supplied handover and Arsum's clean data, onboard the two other
owners, build src/index.py, src/retrieve.py and src/run.py, log the work, give
Chroma setup instructions and switch between OpenAI and OpenRouter via .env.
Explain the next PR and integration steps.

## Assistant response and implementation

The assistant inspected R1's audit, file manifest, mapping and the starter
interfaces. It added persistent local Chroma, passage metadata, scoped retrieval,
a JSONL extractive answer runner, the LLM_PROVIDER switch, setup documentation
and local log exclusions. Each hosted call uses the supplied logger. Hosted
questions depend on the Flow owner's masking contract. The code uses the
audit's base/amendment assignment, which needs confirmation in R2.

The proposed starting point uses 220 words with 40 overlap and four passages.
The local keyword path makes it possible to test handoffs before the data
rules, masking and provider credentials are ready. Its declines are for
integration checks only. The hosted thin baseline still needs measurement.

## Verification

Local Chroma indexed 40 clean files. Six sample IDs returned passages.
Both sections of the merged file were filtered separately. The missing link
returned no passages. Six test extracts passed the client's file check.
Mocked calls checked both provider routes, question masking, answer and decline.
No live provider, golden score or frozen run was used. See src/README.md.

Before merging, add your actual selection, rejected alternatives and reasons
after personally reviewing the code and measuring the golden baseline.
