# Contributions (D5)

Fill in the commit IDs and video timestamps from your real repository and recording. Do not invent them:
the evaluator will compare this table with the commit history and the video. Full split and video plan: docs/TEAM_SPLIT.md.

| Member | Reg. No. | Technical responsibility | Source files / functions | Commit IDs | Video timestamp | One technical challenge resolved |
|---|---|---|---|---|---|---|
| 1 (coordinator) | 2025AA05798 | NLU + dialogue flow + UI: intent classifier, slots, decision logic, response templates, Streamlit app, wiring | src/nlu/intent_classifier.py, preprocess.py, slots.py; src/dialogue/dialogue_manager.py (`reply`, `_answer`, intent handlers), responses.py; app.py, src/team.py, src/factory.py, data/intents.csv, scripts/evaluate_intents.py, tests/test_nlu.py, tests/test_app.py | [ ] | [mm:ss-mm:ss] | Few training sentences, so months/categories/numbers are replaced by placeholders (`mask_entities`) before classification; held-out accuracy 92.31% |
| 2 | 2025AA05622 | L4 tools: pandas functions, validators, allowlisted router | src/tools/budget_tools.py, validators.py, router.py; tests/test_tools.py | [ ] | [mm:ss-mm:ss] | `True` passes an int check in Python, so `check_amount` rejects bool explicitly; also bad/future months and over-large amounts |
| 3 | 2025AB05046 | L5 memory + context handling: SQLite store, context keys, follow-ups, pending questions | src/memory/store.py; src/dialogue/context.py (`_remember`, `_ask`, `_month`, `_category`, `_resume_pending`, `_followup`, `_set_budget`, `_check_budget`, `_show_budgets`); tests/test_memory.py, tests/test_context.py | [ ] | [mm:ss-mm:ss] | A remembered category must not leak into a pending "set a budget" (`_ask` clears it, `_set_budget` reuses it only when `_resume_pending` set `resuming`) |
| 4 | 2025AA05012 | Data + safety + evidence: data generator, safety checks, entities, vocab, tests, scripts, docs | data/generate_transactions.py, transactions.csv; src/config.py, src/dates.py; src/nlu/safety.py, entities.py, vocab.py; tests/test_safety.py, conftest.py, test_chatbot.py; scripts/run_scenarios.py; docs/; evidence/transcripts/ | [ ] | [mm:ss-mm:ss] | "may" the verb vs May the month (`_may_is_a_month`); blocking "delete all my transactions" and "show me my credit card number" without blocking "spent by credit card" |

Each member also needs: one cross-module review (plan: 1 reviews 2, 2 reviews 3, 3 reviews 4, 4 reviews 1; see docs/TEAM_SPLIT.md),
one experimental artifact (member 1: evidence/intent_accuracy.txt; member 2: evidence/test_tools_results.txt;
member 3: evidence/test_memory_results.txt; member 4: evidence/transcripts/), and an individual AI-use declaration.

## Individual contribution declaration
| Member | Reg. No. | Owned files / tasks | Commit IDs / evidence | Signature / date |
|---|---|---|---|---|
| 1 | 2025AA05798 | | | |
| 2 | 2025AA05622 | | | |
| 3 | 2025AB05046 | | | |
| 4 | 2025AA05012 | | | |
