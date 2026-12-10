# Personal Budgeting Conversation Coach (Project P29)

Conversational AI (S1-26_AIMLCZG521), Assignment 1 - Phase I, Group 86.

## Purpose
A chatbot that answers questions about a **synthetic** spending history (June-November 2026). Each transaction has a date, category, description, amount and payment method.
It keeps context between turns ("What about groceries?" after asking about October) and
remembers budget limits after a restart. There is **no LLM**: language understanding is done
with classic NLP (TF-IDF + logistic regression for intent, rules for month/category/amount),
and every number in an answer comes from a pandas function.

Project number: A=5798, B=5622, C=5046, D=5012 -> sum 21,478 -> 21,478 mod 50 = 28 -> 28 + 1 = **P29**.

| Lesson | What we built |
|---|---|
| L1-L3 | Conversation workflow, intent + slot extraction, dialogue state, response templates, validation |
| **L4 Tools** | Allowlisted, read-only pandas functions behind a validating router |
| **L5 Memory** | SQLite: saved budgets (persist) and conversation context (month, category, last topic, pending question) |

## Architecture (short version, diagrams are in report section 3)
`message -> clean + threat check -> intent classifier + slot extractor -> dialogue handler
(reads/writes memory) -> tool router (validates, runs one allowlisted tool) -> response template -> reply`

```
app.py                 Streamlit chat window
src/nlu/               text cleaning, entities, slots, intent classifier, safety checks
src/dialogue/          dialogue_manager.py (decision logic), context.py (memory/follow-up handling), responses.py (templates)
src/tools/             budget functions (pandas), validators, tool router
src/memory/            SQLite memory store
data/                  generate_transactions.py, transactions.csv, intents.csv
scripts/               run_scenarios.py, evaluate_intents.py (create the evidence files)
tests/                 pytest suite
evidence/              real transcripts, test output, intent accuracy
report/                technical report PDF (in the submission ZIP; not pushed to GitHub)
```

## Prerequisites
Python 3.10+ (developed on 3.13). No API keys and no internet needed at run time.

## Setup
```bash
python -m venv .venv
.venv\Scripts\activate          # Windows   (Linux/Mac: source .venv/bin/activate)
pip install -r requirements.txt
copy .env.example .env          # optional; defaults work without it
python data/generate_transactions.py   # optional; data/transactions.csv is already included
```

## Run
```bash
streamlit run app.py                    # chat UI at http://localhost:8501
pytest                                  # 98 tests
python scripts/run_scenarios.py         # re-creates evidence/transcripts/*.txt
python scripts/evaluate_intents.py      # re-creates evidence/intent_accuracy.txt
```
"Today" is the real date unless `BUDGET_COACH_TODAY` is set in `.env` (the evidence was produced with 2026-12-05).

## Example
```
You: How much did I spend in October?
Bot: In October 2026 you spent ₹48,746 across 31 transactions. ...
You: What about groceries?
Bot: You spent ₹9,426 on Groceries in October 2026 (9 transactions, 19.3% ...)
```
Questions it understands: monthly summary, spending by payment method, list all transactions, spending on a category, top N expenses, compare two months,
set a budget, check a budget, show budgets. Type `help` in the app for examples.

## Security
- Synthetic data only; no secrets in the repo (`.env.example` has placeholders; `.env`, `*.db` and `logs/` are git-ignored).
- All SQL uses `?` placeholders. No `eval`, `exec`, `pickle` or shell calls.
- Tools run from a fixed allowlist, are read-only for transactions, and every argument is validated
  (month format/future/range, known category, amount 0 < x <= 1,000,000, top-N 1-20).
- Sensitive-data guardrail: requests for card numbers, CVV, PIN, OTP, passwords or account numbers (for example "show me my credit card number") are refused and logged. The data only holds the payment *method* (Credit Card, Debit Card, UPI, Cash), never a number.
- Prompt-injection and data-change attempts ("ignore previous instructions", "delete my transactions", SQL, script tags) are
  detected, refused and logged. User text never becomes a prompt, template, SQL or function name; only the classifier's fixed
  intent labels pick a handler. User text is not echoed in replies and is shown with `st.text` (no HTML/markdown rendering).
- Input is Unicode-normalised, stripped of control/invisible characters and limited to 300 characters. Logs hold only 60
  characters with digits hidden.

## Limitations
- Intent accuracy on held-out sentences is about 92% (evidence/intent_accuracy.txt); unusual wording can be misread.
- "This month" means the real current month, which has no data, so the bot says so.
- If a sentence names two categories (or two payment methods) only the first is answered.
- English only; one user; data stops at November 2026.
- Budgets are per category per month (one limit, no per-month limits).

## Team ownership
See CONTRIBUTIONS.md.

## AI assistance
Claude (Anthropic) was used to scaffold code and drafts; see section 9 of the report and CONTRIBUTIONS.md.
