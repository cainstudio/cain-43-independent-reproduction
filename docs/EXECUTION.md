# Execution protocol

## 0. Freeze check

```bash
python3 evaluator/verify_frozen.py
```

This must print `10/10 checks passed -> FROZEN ARTIFACTS VERIFIED`. If it does not,
stop. Do not run a modified engine. Report the failure.

## 1. Run

```bash
python3 engine/run_frozen.py --workers 4 --out results/reproduction
```

The runner:

- re-executes itself with `PYTHONHASHSEED=0` if needed;
- runs exactly the 16 arms for each seed;
- writes `results/reproduction/seed_<n>.json` atomically;
- writes `results/reproduction/RUN_MANIFEST.json` with engine hashes, Python
  version, platform, CPU count, config and timestamps.

It makes no network calls and uses no credentials.

## 2. Evaluate

```bash
python3 evaluator/independent_evaluator.py --out results/EVALUATION.json
```

Exit codes: `0` REPRODUCED, `3` PARTIALLY_REPRODUCED / NOT_REPRODUCED,
`4` INVALID.

The evaluator checks, in order:

1. engine hashes;
2. exact seed set (`1000..1039`), no duplicates, no extras;
3. all 16 arms, 10 generation rows, config `gens=10`, `budget=260`, `hashseed=0`;
4. bit-identical replay of the 15 deterministic arms on 12 fields
   (tolerance `1e-9`);
5. the disclosed `SHUFFLED_FAILURE_MEMORY` arm on scientific fields only;
6. recomputation of all 14 primary contrasts from **your** raw rows;
7. comparison of your recomputed statistics with the sealed statistics;
8. the structural claims (`V0=0`, zero false positives, ≥600 admissions, ≥20 distinct primitives).

## 3. Adversarial self-check

```bash
python3 evaluator/adversarial_tests.py
```

This proves the evaluator rejects tampered values, forged verdicts, missing seeds,
duplicate observations, altered seeds, missing trials, wrong budgets and missing
arms. It is part of the package, not part of your scientific result.

## 4. What to publish

- `results/reproduction/` (all 40 seed files + `RUN_MANIFEST.json`)
- `results/EVALUATION.json`
- your console log
- your environment record (`uname -a`, `python3 --version`, `git rev-parse HEAD`,
  container digest if used)
- your signed attestation (see `attestation/`)

Do not edit raw outputs. If you must transform them for publication, publish the
original hashes and the transformation script.

## Timing and resources

Measured on the CAIN host (x86_64, CPython 3.14): ~33.6 s per seed serial for 16
arms. With 4 workers, 40 seeds ≈ 6 minutes. One worker ≈ 22–30 minutes. Disk output
is under 50 MB. Memory per worker is modest (<300 MB observed); run fewer workers on
a 2 GB machine.

## If it fails

A failed reproduction is a result. Keep:

- the exact failing seed and field;
- the evaluator JSON;
- the engine hashes;
- your environment;
- whether the failure is deterministic across two reruns.

Then publish it. Do not delete it, and do not adjust the spec after seeing it.
