# Feedback log

The rubric's fifth criterion reads how we used earlier feedback. Below are the Build 3 feedback themes we carried into Build 4 (mapped to the exact commits that address them), followed by placeholders to log our Build 4 presentation feedback within an hour of presenting for `v2-improved`.

| # | Feedback (Build 3 themes carried forward; update exact verbatim text if needed from LMS notes) | Source and day | What we did about it in Build 4 | Commit hashes | Owner |
|---|---|---|---|---|---|
| B3-F1 | User journey was not shown clearly enough — needed an explicit visual user flow with decision points rather than only describing it verbally. | Build 3 presentation feedback | Added a dedicated Mermaid **User Journey diagram with explicit decision points** (Ask -> PII Mask -> Verified Register Routing -> Scoped Retrieval -> Code Quote Verifier -> Answer vs. Decline) in `docs/RESEARCH_AND_ARCHITECTURE.md` and embedded the Context + LangGraph flow (`docs/graph.png`) directly in `README.md`. | `266450f`, `fc96c0b` | Arsum Javaid, Roshni Patel |
| B3-F2 | Business impact and stakeholder value were not connected concretely enough to the technical implementation. | Build 3 presentation feedback | Tied every technical decision and audit finding directly to Partner Desk business risk: preventing missed auto-renewal deadlines, eliminating legal liability from hallucinated clauses (100% code-verified quotes + decline path cutting false clauses from 20% to 10%), catching 12/14 legacy register contradictions (`0` false alarms) + auto-healing swapped files (`AGR-9075` <-> `AGR-8142`), and proving `0` PII leaks across the trust boundary (`docs/DATA_AUDIT.md`, `docs/RESEARCH_AND_ARCHITECTURE.md`, `docs/EVAL_LOG.md`). | `1277324`, `bdd8071`, `266450f`, `68b6015` | Arsum Javaid, Anubhav lal Dass |
| B3-F3 | Strengthen technical justification with explicit comparisons against existing alternatives and measurable before/after evidence. | Build 3 presentation feedback | Added a 4-system existing-solutions pros/cons comparison (Ctrl+F, Gemini Notebook, Commercial Legal AI, Vanilla RAG vs. ClauseGuard) in `docs/RESEARCH_AND_ARCHITECTURE.md`, documented 13 architecture decision records (`docs/DECISIONS.md`), and ran controlled single-change golden-set experiments with paired McNemar stats (`docs/EVAL_LOG.md` Rows 1–8). | `266450f`, `986d60f`, `68b6015` | Whole team |
| B4-F1 | *(To be filled within 1 hour of Build 4 presentation)* | Build 4 presentation | | | |
| B4-F2 | *(To be filled within 1 hour of Build 4 presentation)* | Build 4 presentation | | | |
| B4-F3 | *(To be filled within 1 hour of Build 4 presentation)* | Build 4 presentation | | | |

An item counts when a commit shows it. The owner of each entry should be able to explain it without notes.
