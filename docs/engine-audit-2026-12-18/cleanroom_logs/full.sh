#!/bin/bash
cd /root/cain-work/osengine-b1993f-20261218/cleanroom
D="docker run --rm --network none --memory 700m --cpus 2 -v $PWD/out:/out cain43-cleanroom:c65c37a"
date -u +%FT%TZ > out/START
{ time $D python engine/run_frozen.py --workers 2 --out /out/reproduction ; } > out/run.log 2>&1; echo "rc=$?" >> out/run.log
{ time $D python evaluator/independent_evaluator.py --reproduction /out/reproduction --out /out/EVALUATION.json ; } > out/evaluate.log 2>&1; echo "rc=$?" >> out/evaluate.log
{ time $D python evaluator/adversarial_tests.py ; } > out/adversarial.log 2>&1; echo "rc=$?" >> out/adversarial.log
date -u +%FT%TZ > out/END
