# Harshal Patil | Day 2 retrieval baseline | Codex GPT-6 | 29-30 December 2026

## Prompt summary

Sync the merged role PRs, finish the retrieval baseline, explain how offline
retrieval works without a key and expose TOP_K, TOP_P and TEMPERATURE in .env.

## Response and work used

Fast-forwarded Staging and Retrieval_Owner. Rebuilt clean inputs for the corrected
file references, applied the Flow owner's mask to outbound embedding text and
chat evidence and built the provider-specific persistent Chroma index.
Used the existing 220-word windows and 40-word overlap to preserve the baseline.
Kept retrieval depth separate from generation sampling. Added a local coverage
audit to measure where evidence is cut. The .env file stays private.

## Checks and limits

The hosted index contained 773 passages from 40 files. The development thin
run used four dense hits and verified 14/14 answered citations. Its right clause
and false clause counts are in results/golden/development/thin.json. The second
labeller is pending. Offline declines cannot measure answer correctness.
The team should confirm the mapping and labels before recording final choices.
The project requires a personal decision record for decision 2.
