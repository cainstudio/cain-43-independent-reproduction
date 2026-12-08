# Internal clean-room packaging test — NOT an independent reproduction

**Date:** 2026-12-08
**Operator:** CAIN / FIRME AI (interested party)
**Classification:** internal packaging test. It **does not** increment any independent
counter. It is not a D-class or E-class result.

## Purpose

Before publishing the reproduction package, we tested it exactly as an outsider
would: a fresh copy outside the development tree, no private repository access, no
network, no API keys, standard library only. The goal was to find packaging failures,
not to prove independence.

## Environment

| Item | Value |
|---|---|
| Source copy | `/tmp/cain43-cleanroom` (fresh copy of the package, not the dev tree) |
| OS | `Linux-7.0.0-44-generic-x86_64-with-glibc2.43` |
| Architecture | `x86_64` |
| Python | `3.14.4` (CPython) |
| CPU count | 8 |
| Workers | 6 |
| Hash seed | `0` (forced by the runner) |
| Network during run | none |
| Third-party packages used by the engine | none |

## Execution

```bash
python3 evaluator/verify_frozen.py
python3 engine/run_frozen.py --workers 6 --out results/reproduction
python3 evaluator/independent_evaluator.py --out results/EVALUATION.json
python3 evaluator/adversarial_tests.py
```

| Check | Result |
|---|---|
| Frozen artifacts | **10/10 PASS** |
| Seeds written | **40/40**, no failures |
| Start / finish (UTC) | `2026-12-08T03:27:40Z` / `2026-12-08T03:33:52Z` |
| Wall time | **371.9 s** (~6.2 min) on 6 workers |
| Evaluator verdict | **REPRODUCED** |
| Primary claims | **14/14 PASS** |
| Structural claims | **2/2 PASS** |
| Deterministic-arm mismatches | **0** over 40 seeds × 15 arms × 12 fields |
| Sealed statistics comparison | **MATCH** within tolerances |
| Evaluator adversarial suite | **11/11 PASS** |
| Attestation signing/verification (test key, deleted) | **11/11 PASS** |

This is consistent with the earlier engine replay (8 seeds, 15/16 arms bit-identical)
and extends it to the full 40-seed confirmatory set.

## Primary contrasts observed in the internal run

| Claim | Mean difference | Holm p | Pass |
|---|---:|---:|---|
| P1 meta vs frozen (all) | 0.1958 | 1.10e-14 | yes |
| P2 meta vs frozen (inventor-only) | 0.4750 | 1.68e-21 | yes |
| P3 meta vs frozen (dynamic transfer) | 0.2950 | 4.89e-15 | yes |
| P4 meta vs first-order | 0.2192 | 4.89e-15 | yes |
| P5 meta vs reset | 0.2258 | 2.00e-15 | yes |
| P6 meta vs random-meta | 0.1242 | 7.50e-08 | yes |
| P7 meta vs 2× compute | 0.3383 | 1.74e-19 | yes |
| P8 meta vs 3× compute | 0.2517 | 4.95e-17 | yes |
| P9 meta vs no-diagnosis | 0.0750 | 6.07e-04 | yes |
| P10 meta vs random-diagnosis | 0.0725 | 2.09e-04 | yes |
| P11 meta vs object-only (transfer) | 0.2850 | 4.89e-15 | yes |
| P12 strategy-only vs frozen (transfer) | 0.2875 | 2.28e-14 | yes |
| P13 compounding vs 2× | 0.3806 | 5.92e-16 | yes |
| P14 ops/invention (frozen worse) | 335.9162 | 6.90e-11 | yes |

Structural: `FROZEN_V0_BASELINE` = **0.000** on every seed; **0** false positives;
**700** total inventions admitted; **43** distinct reproduced primitive identities.

## The disclosed secondary-control deviation

`SHUFFLED_FAILURE_MEMORY` uses `hash()` in its memory-key lookup. CPython randomises
string hashing per process. The runner pins `PYTHONHASHSEED=0`, but the original sealed
run used a different hash seed. The internal run therefore differs on this one
secondary null control for 2 of 40 seeds:

| Seed | Field | Reproduced | Sealed |
|---:|---|---:|---:|
| 1001 | final_all_solve_rate | 0.7333 | 0.6000 |
| 1001 | final_tier34_solve_rate | 0.5000 | 0.3333 |
| 1001 | inventions_admitted | 18 | 13 |
| 1016 | final_all_solve_rate | 0.7333 | 0.6000 |
| 1016 | final_tier34_solve_rate | 0.5000 | 0.2500 |
| 1016 | inventions_admitted | 18 | 16 |

**This deviation is real and is published.** No primary contrast uses this arm. It
does not change `V0=0`, any P1–P14 contrast, or the zero-false-positive result. It
does mean the sealed record is not bit-reproducible for this one secondary arm
across hash seeds. The specification was clarified on this point before publication
(see `spec/SPEC_CHANGELOG.md`); seeds, arms, claims, effect floors and tolerances
were not changed.

## What this proves

- The package installs and runs from a clean copy with no private access.
- The frozen engine regenerates the sealed 40-seed raw record on 15/16 arms exactly.
- The independent evaluator reproduces the sealed statistics from the new raw rows.
- The adversarial suite and attestation tooling work end to end.

## What this does not prove

- It is **not** an independent reproduction. The operator is CAIN.
- It does **not** establish external novelty, AGI, Level E, or general RSI.
- It does **not** mean the public count has moved. The counters remain:

```
EXTERNAL REVIEWER ATTESTATIONS ....... 1 (scoped)
INDEPENDENT LIVE ENGINE REPRODUCTIONS 0
INDEPENDENT SCIENTIFIC REPLICATIONS .. 0
```

The first real D-class event requires an unaffiliated person, their own environment,
their own key, and their own publication.

## Artifacts in this directory

- `internal_cleanroom/reproduction/` — all 40 raw seed files and `RUN_MANIFEST.json`
- `internal_cleanroom/EVALUATION.json` — evaluator report
- `internal_cleanroom/logs/` — verify, evaluate and adversarial logs
- SHA-256 of the evaluator report: `d45ee938aba8fcd445212ea174d139d9b72b2e293e42bd6e8a013556b58a2b45`
- SHA-256 of the run manifest: `dc15ead955a00351ec40bcd3a064ef356b9a96ce9c95707674c8c655a14724fb`
- SHA-256 of seed 1000: `958915c7a6ed31a0dda633edbbda085e05bac3a39110fabde6389cda3c3cc796`

Anyone can re-run the same commands and compare.
