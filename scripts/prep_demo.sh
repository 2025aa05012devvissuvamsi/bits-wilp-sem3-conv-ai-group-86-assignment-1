#!/bin/bash
cd /workspace/bits-wilp-sem3-conv-ai-group-86-assignment-1 || exit 1

echo "== prep_demo: this script will:"
echo "   1) set BUDGET_COACH_TODAY=2026-12-05 in .env (created from .env.example if missing)"
echo "   2) DELETE data/budget_memory.db (all saved budgets/memory; a backup copy is kept as .bak)"
echo

# 1) Fixed date so numbers match the transcripts
if [ ! -f .env ]; then
  cp .env.example .env && echo "[env] created .env from .env.example"
fi
if grep -q '^BUDGET_COACH_TODAY=' .env; then
  sed -i 's|^BUDGET_COACH_TODAY=.*|BUDGET_COACH_TODAY=2026-12-05|' .env
else
  echo 'BUDGET_COACH_TODAY=2026-12-05' >> .env
fi
echo "[env] $(grep '^BUDGET_COACH_TODAY=' .env)"

# 2) Clean memory so old budgets don't appear
if [ -f data/budget_memory.db ]; then
  cp data/budget_memory.db data/budget_memory.db.bak
  rm -f data/budget_memory.db
  echo "[db]  deleted data/budget_memory.db (backup: data/budget_memory.db.bak)"
else
  echo "[db]  data/budget_memory.db not found, nothing to delete"
fi

echo
echo "== prep_demo done"