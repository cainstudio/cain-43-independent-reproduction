#!/bin/sh
# FULL REPRODUCTION of the frozen KSR-81R experiment (40 seeds x 16 arms x 10 generations).
# Runs the frozen engine, then the independent evaluator, then the tamper suite.
# Measured: see REPRODUCE_AND_REPORT.md (about 6 min on 6 workers, 13 min on 4 workers of a phone).
# Offline, Python 3.10+ standard library only. Exit 0 only if the evaluator verdict is REPRODUCED.
# A REPRODUCED verdict is an ENGINE REPRODUCTION. It is NOT a scientific replication of RSI.
#   WORKERS=4 ./VERIFY_FULL.sh
set -eu
cd "$(dirname "$0")"
PY="${PYTHON:-python3}"
WORKERS="${WORKERS:-$( "$PY" -c 'import os;print(max(1,min(8,os.cpu_count() or 1)))' )}"
mkdir -p results logs
START=$(date +%s)
# Always write results/RUN_PROVENANCE.json (commit, hashes, environment, outputs, exit status).
trap 'RC=$?; "$PY" -I tools/write_provenance.py --start "$START" --exit-status "$RC" --workers "$WORKERS" || true; exit $RC' EXIT
echo "== 1/5 quick integrity check"
rm -f results/EVALUATION.json results/RUN_PROVENANCE.json
# Pass --expect-commit/--expect-manifest through: CAIN43_EXPECT_COMMIT=<sha> ./VERIFY_FULL.sh
if ! "$PY" -I tools/verify_quick.py > logs/verify_quick.log 2>&1; then cat logs/verify_quick.log; echo "FAIL: quick integrity check failed; not running the engine"; exit 1; fi
cat logs/verify_quick.log
echo "== 2/5 environment"
{ echo "commit: $(git rev-parse HEAD 2>/dev/null || echo unknown)"; "$PY" --version; uname -a; echo "workers: $WORKERS"; date -u +%Y-%m-%dT%H:%M:%SZ; } | tee logs/environment.txt
echo "== 3/5 frozen engine run (long)"
rm -rf results/reproduction
"$PY" -I engine/run_frozen.py --workers "$WORKERS" --out results/reproduction 2>&1 | tee logs/run.log
echo "== 4/5 independent evaluator"
"$PY" -I evaluator/independent_evaluator.py --reproduction results/reproduction --out results/EVALUATION.json 2>&1 | tee logs/evaluate.log || true
echo "== 5/5 evaluator tamper suite"
ADV=0; "$PY" -I evaluator/adversarial_tests.py > logs/adversarial.log 2>&1 || ADV=1; cat logs/adversarial.log
END=$(date +%s)
VERDICT=$("$PY" -I -c 'import json,sys;print(json.load(open("results/EVALUATION.json"))["verdict"])' 2>/dev/null || echo MISSING)
echo "wall time: $((END-START)) s" | tee -a logs/environment.txt
echo "FULL REPRODUCTION VERDICT: $VERDICT (engine reproduction of KSR-81R only; not a scientific replication of RSI)"
echo "Report it: REPRODUCE_AND_REPORT.md and INDEPENDENT_REVIEW_TEMPLATE.md"
[ "$ADV" -eq 0 ] || { echo "FAIL: evaluator tamper suite failed"; exit 1; }
[ "$VERDICT" = "REPRODUCED" ]
