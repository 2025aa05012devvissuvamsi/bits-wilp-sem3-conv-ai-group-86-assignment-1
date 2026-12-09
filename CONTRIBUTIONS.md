# Contributions (D5)

Commit IDs below are taken from the actual git history (`git log`, `git shortlog -s -n -e --all`).
Video timestamps are filled in after the recording. Full split and video plan: docs/TEAM_SPLIT.md.

| Member | Reg. No. | Technical responsibility | Source files / functions | Commit IDs | Video timestamp | One technical challenge resolved |
|---|---|---|---|---|---|---|
| 1 - Sahini Murali Krishna | 2025AA05798 | NLU + dialogue flow + UI: intent classifier, slots, decision logic, response templates, Streamlit app, wiring | src/nlu/intent_classifier.py, preprocess.py, slots.py; src/dialogue/dialogue_manager.py (`reply`, `_answer`, intent handlers), responses.py; app.py, src/team.py, src/factory.py, data/intents.csv, scripts/evaluate_intents.py, tests/test_nlu.py, tests/test_app.py | 3c03f31 | [mm:ss-mm:ss] | Few training sentences, so months/categories/numbers are replaced by placeholders (`mask_entities`) before classification; held-out accuracy 92.31% |
| 2 - Kameswara Rao K. | 2025AA05622 | L4 tools: pandas functions, validators, allowlisted router | src/tools/budget_tools.py, validators.py, router.py; tests/test_tools.py | 292cce6 (tools), df37889 (tests); merged via PR #1 9d16ffc and PR #2 e4d7970 | [mm:ss-mm:ss] | `True` passes an int check in Python, so `check_amount` rejects bool explicitly; also bad/future months and over-large amounts |
| 3 - Aishwarya Singh | 2025AB05046 | L5 memory + context handling: SQLite store, context keys, follow-ups, pending questions | src/memory/store.py; src/dialogue/context.py (`_remember`, `_ask`, `_month`, `_category`, `_resume_pending`, `_followup`, `_set_budget`, `_check_budget`, `_show_budgets`); tests/test_memory.py, tests/test_context.py | a11f106 | [mm:ss-mm:ss] | A remembered category must not leak into a pending "set a budget" (`_ask` clears it, `_set_budget` reuses it only when `_resume_pending` set `resuming`) |
| 4 - P Vamsi Krishna (coordinator) | 2025AA05012 | Data + safety + evidence: repo base, data generator, safety checks, entities, vocab, tests, scripts, docs, Prayogashala run scripts | data/generate_transactions.py, transactions.csv; src/config.py, src/dates.py; src/nlu/safety.py, entities.py, vocab.py; tests/test_safety.py, conftest.py, test_chatbot.py; scripts/run_scenarios.py, run_app.sh, prep_demo.sh; docs/; evidence/transcripts/ | e6dea0f, 638c476 (base, data, safety, tests), fc4bd24 (run_app.sh), 7099d6f (prep_demo.sh), bfc46b7 (test_app.py path fix) | [mm:ss-mm:ss] | "may" the verb vs May the month (`_may_is_a_month`); blocking "delete all my transactions" and "show me my credit card number" without blocking "spent by credit card" |

Each member also needs: one cross-module review (plan: 1 reviews 2, 2 reviews 3, 3 reviews 4, 4 reviews 1; see docs/TEAM_SPLIT.md),
one experimental artifact (member 1: evidence/intent_accuracy.txt; member 2: evidence/test_tools_results.txt;
member 3: evidence/test_memory_results.txt; member 4: evidence/transcripts/), and an individual AI-use declaration.

## Individual contribution declaration
| Member | Reg. No. | Owned files / tasks | Commit IDs / evidence | Signature / date |
|---|---|---|---|---|
| 1 - Sahini Murali Krishna | 2025AA05798 | NLU, dialogue manager, responses, Streamlit UI | 3c03f31; evidence/intent_accuracy.txt | |
| 2 - Kameswara Rao K. | 2025AA05622 | Pandas tools, validators, tool router | 292cce6, df37889 (PR #1 9d16ffc, PR #2 e4d7970); evidence/test_tools_results.txt | |
| 3 - Aishwarya Singh | 2025AB05046 | SQLite memory, context, follow-ups | a11f106; evidence/test_memory_results.txt | |
| 4 - P Vamsi Krishna | 2025AA05012 | Data, safety checks, scripts, evidence, tests | e6dea0f, 638c476, fc4bd24, 7099d6f, bfc46b7; evidence/transcripts/ | |
