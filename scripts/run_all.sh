#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
WORKERS="${WORKERS:-4}"
mkdir -p results logs
echo "commit: $(git rev-parse HEAD 2>/dev/null || echo unknown)" | tee logs/commit.txt
python3 --version | tee -a logs/commit.txt
uname -a | tee -a logs/commit.txt

python3 evaluator/verify_frozen.py 2>&1 | tee logs/verify_frozen.log
python3 engine/run_frozen.py --workers "$WORKERS" --out results/reproduction 2>&1 | tee logs/run.log
python3 evaluator/independent_evaluator.py --out results/EVALUATION.json 2>&1 | tee logs/evaluate.log
python3 evaluator/adversarial_tests.py 2>&1 | tee logs/adversarial.log

echo
echo "Done. Publish results/reproduction/, results/EVALUATION.json and logs/."
echo "Then sign with attestation/make_attestation.py and read docs/EXTERNAL_SUBMISSION.md."
