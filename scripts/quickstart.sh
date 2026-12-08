#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
echo "== frozen artifact verification =="
python3 evaluator/verify_frozen.py
echo
echo "== 3-seed smoke run (NOT a reproduction) =="
python3 engine/run_frozen.py --quick --workers "${WORKERS:-2}" --out results/smoke
echo
echo "== partial evaluator (can only return PARTIAL_SMOKE_ONLY) =="
python3 evaluator/independent_evaluator.py --reproduction results/smoke --allow-partial \
  --out results/SMOKE_EVALUATION.json
echo
echo "Smoke test complete. For a real run, use: scripts/run_all.sh"
