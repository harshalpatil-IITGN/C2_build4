# Harshal Patil | Day 3 retrieval comparisons | Codex GPT-6 | 30 December 2026

## Prompt summary

Consider BM25, semantic retrieval, typo and pattern handling, masking, and
controlled comparisons. Finish Day 3 retrieval tasks, document each file and
give run instructions and next steps.

## Assistant response and implementation

Added optional BM25, reciprocal rank fusion and a two-passage dense comparison.
All modes share exact agreement routing, logical section boundaries, source
verification and the same generation prompt. Avoided fuzzy correction of legal
identifiers because changing an ID could select a different agreement.
The thin reference remains reproducible. Hosted runs used OpenAI through the
supplied logger. No key or restricted data was included here.

## Checks and handoff

Compared 120 development predictions with the client scorer, checked paired
flips and tested invalid settings, missing IDs and base/amendment separation.
The PII scorer passed across 267 logged calls. Results are provisional pending
the second labeller. See docs/EVAL_LOG.md and results/golden/retrieval_audit.json.
BM25 at four passages is a candidate for integration. Discuss the missed clauses
and false answers with Evaluation and Flow before choosing. Harshal must write
decisions 6 and 10 personally, including reviewer feedback and trade-offs.
