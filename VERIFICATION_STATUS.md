# Verification status

The most recent **real** check results, with commit, environment and output. Nothing here is projected. Rows are added, never removed; a failure would be listed the same way. This file is not in the package manifest so that it can be updated without re-sealing the package.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · SECOND-ORDER RSI: NOT ESTABLISHED · MULTI-GENERATIONAL COMPOUNDING: NOT ESTABLISHED · LEVEL E: NOT ESTABLISHED · INDEPENDENT SCIENTIFIC REPLICATION OF RSI: NOT OBTAINED**

All rows below were run by CAIN's own operator sessions. **They are internal checks, not independent ones.**

## Quick integrity check (`./VERIFY_QUICK.sh`)

| Date (UTC) | Commit | Environment | Result | Time |
|---|---|---|---|---|
| 2026-12-18 03:22 | first version (6 steps), pre-merge working tree | Linux x86_64, 2 vCPU (shared, load ~2.7), CPython 3.14.4 | `PASS (6/6 steps)`: manifest files, verify_frozen 10/10, offline recomputation 15/15, tamper suite 11/11, self-tamper 5/5 rejected | 10.3 s |
| 2026-12-18 03:3x | `b06a80c` (7 steps), host | same host | `PASS (7/7 steps)` | 8.3–11.1 s |
| 2026-12-18 03:40 | `b06a80c`, Docker `python:3.12.7-slim`, `--network none`, 2 CPUs, 3 runs, box busy with other jobs | x86_64, CPython 3.12.7 | `PASS (7/7 steps)` each time | 19.0–20.5 s |
| 2026-12-18 03:44 | `1d16874`, inside the full-run container | x86_64, CPython 3.12.7 | `PASS (7/7 steps)` | 11.5 s |
| 2026-12-18 ~04:20 | `c9dc8ee` (main after PR #6), fresh public clone | Linux x86_64, CPython 3.14.4 | **FAIL (6/7)**: `package_manifest_sha256` — run B's log files were listed but not committed (`.gitignore` ignores every `logs/` folder). The check before merging ran on a working copy where the files existed. Fixed by renaming the folder to `run_logs/`. The active GitHub workflow does not run `VERIFY_QUICK.sh`, so it stayed green; `ci/verify-quick.yml` would have caught this. | 9.3 s |

Negative tests on damaged copies (same machine): one appended byte in `data/sealed/KSR81R_RAW_RESULTS/seed_1005.json` → `FAIL (2/6)`, exit 1; deleted `cain/ksr81r/meta.py` → `FAIL (3/6)`, exit 1; changed `.gitignore` → `FAIL (5/6)`, exit 1.

## Full engine reproduction (40 seeds x 16 arms x 10 generations)

| Date (UTC) | Commit | Environment | Result | Time |
|---|---|---|---|---|
| 2026-12-18 03:22–03:36 | `c65c37afa1ba1fd5d9639f6cc711c63335f06b90` (main) | Docker image built from `environment/Dockerfile` (`python:3.12.7-slim-bookworm`, image `sha256:f7558eedb72b…`), `--network none`, 700 MB, 2 CPUs, 2 workers, non-root user; fresh clone, no caches or credentials | `REPRODUCED`: 14/14 primary, 2/2 structural, 0 mismatches on 15 deterministic arms over 40 seeds, 6 disclosed deviations on `SHUFFLED_FAILURE_MEMORY` (expected); evaluator tamper suite 11/11; verify_frozen 10/10 | engine **14 min 1 s**; whole run 14 min 10 s ([audit and logs](docs/engine-audit-2026-12-18/README.md)) |
| 2026-12-08 | package at publication | Linux x86_64, 8 CPUs, 6 workers, CPython 3.14.4 | `REPRODUCED`, 14/14, 2/2, 0 mismatches ([record](results/INTERNAL_CLEAN_ROOM_TEST.md)) | 372 s |

### `./VERIFY_FULL.sh` end to end (wrapper added 18 Dec)

| Date (UTC) | Commit | Environment | Result | Time |
|---|---|---|---|---|
| 2026-12-18 03:42 | `b06a80c` | Docker from `environment/Dockerfile` (image `sha256:60ed25fc2f7e…`), `--network none`, 2 CPUs, 700 MB, `WORKERS=2`, fresh clone | **FAIL**: `mkdir: cannot create directory 'logs': Permission denied`. The Dockerfile left `/work` owned by root, so the non-root user could not write `logs/` (the same bug stopped `make full`). Fixed in `1d16874`. | 1 s |
| 2026-12-18 03:43–03:55 | `1d1687404092962f86d522d36379aa30c1796fcd` (fresh clone on the host; the container has no `git`, so its own log says `commit: unknown`) | same, image `sha256:7271a00159f9f766111df92300dd8f1558964fcf50e0f2e5580906bd9a416375` | **PASS**: quick check 7/7 inside the container (11.5 s); engine wrote 40/40 seeds; evaluator `REPRODUCED`, 14/14 primary, 2/2 structural, sealed statistics match, 0 mismatches over 40 seeds, 6 disclosed deviations on `SHUFFLED_FAILURE_MEMORY` (expected); tamper suite 11/11; exit code 0. `EVALUATION.json` SHA-256 `1b8b0880f8945fa7d767547ec929ca8ae36d5bc72378e6a7c3868397026f82ff` | engine 706.6 s; whole script **727 s** |

Commits after `1d16874` on this branch change only wording and this status page; the engine, evaluator, scripts and sealed record are unchanged.

Raw outputs of both 18 Dec runs (40 seed files of the first, evaluator output and logs of the second): [results/internal_cleanroom_2026-12-18/](results/internal_cleanroom_2026-12-18/README.md).

## External records (not run by CAIN)

| Date | Who | Result | Notes |
|---|---|---|---|
| 2026-12-15 | Darla Brown | `REPRODUCED`, 14/14, 2/2, 775 s on 4 workers, Android/Termux aarch64, Python 3.14.10 | Signed Ed25519 attestation verifies 11/11 ([record](external_reproductions/2026-12-15-darla-brown/README.md)); signed, self-declared independent; raw bundle not yet on Zenodo |

## GitHub Actions

| Workflow | What it runs | Status |
|---|---|---|
| `.github/workflows/clean-room.yml` (`clean-room-smoke`) | verify_frozen, tamper suite, 3-seed smoke run, partial evaluator (can never report `REPRODUCED`) | last 8 runs green, most recent 2026-12-16 on `c65c37a` (~30 s) — [runs](https://github.com/cainstudio/cain-43-independent-reproduction/actions/workflows/clean-room.yml) |
| `ci/verify-quick.yml` | `./VERIFY_QUICK.sh` + claims-matrix check on Linux/macOS, Python 3.10/3.12 | **not active** (needs an owner with the `workflow` token scope to move it into `.github/workflows/`) |

A green workflow means the checks ran and passed on that commit. It is not a scientific result.
