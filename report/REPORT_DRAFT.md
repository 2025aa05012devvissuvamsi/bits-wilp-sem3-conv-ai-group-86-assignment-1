# Group_86_A1_PhaseI_Report - draft skeleton
Write the final report yourselves from this outline (in your own words), export it as
`Group_86_A1_PhaseI_Report.pdf`, and keep the sections in this order.

1. **Cover page** - Conversational AI (S1-26_AIMLCZG521), Assignment 1 Phase I, Group 86, four names and registration numbers (2025AA05798, 2025AA05622, 2025AB05046, 2025AA05012). Confirm the group ID.
2. **Abstract and objective** - NLP-based (no LLM) budgeting coach with tools (L4) and memory (L5).
3. **Problem, scope, mapping, requirements, five use cases** - copy from docs/use_cases.md. Include the project calculation:
   5798 + 5622 + 5046 + 5012 = 21,478; 21,478 mod 50 = 28; 28 + 1 = **P29** (Personal Budgeting Conversation Coach).
4. **Architecture** - the two diagrams and tables from docs/architecture.md (export the Mermaid diagrams as PNG), goal/action loop, state, latency/cost.
5. **Implementation** - L1-L3 (dialogue_manager.py, slots.py, classifier), L4 (router, validators, budget_tools), L5 (store.py) with short code excerpts and runtime evidence.
6. **Five executed scenarios** - paste from evidence/transcripts (S1-S5), including the trace lines.
7. **Tests and limitations** - docs/test_results.md, plus screenshots.
8. **Contribution matrix** - from CONTRIBUTIONS.md with real commit IDs and video timestamps.
9. **Reproduction** - README commands, GitHub URL, Microsoft Stream URL, references (scikit-learn, pandas, Streamlit, SQLite docs).
10. **AI-tool disclosure** - Claude (Anthropic) via Claude Code: generated the initial scaffold of the repository, code, tests and documentation drafts from the group's design decisions (NLP instead of LLM, L4 + L5, P29). State what the group changed, ran, tested and verified, and give a representative prompt. Each member adds an individual declaration.
