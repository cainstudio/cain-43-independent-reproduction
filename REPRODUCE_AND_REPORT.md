# Reproduce and report

Exact commands, expected outputs, times and troubleshooting. Nothing here needs network access after the clone, credentials, a GPU or a paid service.

## 0. Requirements

| | |
|---|---|
| Python | 3.10 or newer, standard library only (tested: 3.12.7 in Docker, 3.14.4 Linux x86_64, 3.14.10 Termux aarch64) |
| CPU / RAM / disk | any; ~300 MB RAM per worker; < 100 MB disk for results |
| Network | clone only |
| Optional | `cryptography>=42` only to sign or verify an attestation; Docker for `environment/Dockerfile` |

## 1. Clone and pin

```bash
git clone https://github.com/cainstudio/cain-43-independent-reproduction.git
cd cain-43-independent-reproduction
git rev-parse HEAD            # write this down; it goes in your report
```

## 2. Quick integrity check (target 30 s)

```bash
./VERIFY_QUICK.sh
```

Expected last line: `QUICK INTEGRITY CHECK: PASS (8/8 steps) — UNANCHORED: ...` without options, or `— anchored to the expected value(s) you supplied` with them. Exit code 0. A receipt is written to `logs/QUICK_VERIFY.json`.

**Anchor the check to something outside the package.** The manifest only checks the package against itself, so an attacker who edits a file *and* its manifest line passes the hash steps. Take the commit you are auditing from outside this repository (a paper, a citation, the organisation profile, a signed attestation) and run:

```sh
./VERIFY_QUICK.sh --expect-commit <full commit sha>   # also: --expect-manifest <sha256 of spec/PACKAGE_MANIFEST.sha256>
```

The check then fails if HEAD differs, if the working tree differs from HEAD, or if the manifest hash differs. `python3 -I tools/tamper_matrix.py` (about 2 minutes) clones the package ten times, damages each clone in one way (edited source, result, status file, manifest; status file or verifier edited *together with* its manifest line; deleted evidence; added file; committed edit of run metadata; wrong commit) and requires every one to be rejected by the step meant to catch it, after a clean control clone passes.

Eight steps: Python version · the files listed in `spec/PACKAGE_MANIFEST.sha256` · no files the manifest does not list · `evaluator/verify_frozen.py` 10/10 · `reference/verify_ksr81r_offline.py data/sealed` 15/15 (recomputes 14 primary + 12 secondary contrasts from raw rows) · `evaluator/adversarial_tests.py` 11/11 · self-tamper test (a byte flip in a raw seed, a deleted seed, an edited engine file, an edited statistic, an edited document, an added file, an edited status file, and a status file edited together with its manifest line must all be rejected) · source anchor (working tree equals the commit; commit and manifest hash equal the values you passed).

## 3. Full reproduction

```bash
WORKERS=4 ./VERIFY_FULL.sh         # or: make full
```

Steps: quick check (stops on failure) → frozen engine, 40 seeds x 16 arms x 10 generations → independent evaluator → tamper suite. Logs in `logs/`, raw rows in `results/reproduction/`, verdict in `results/EVALUATION.json`. Exit code 0 only on `REPRODUCED`.

Expected: `FULL REPRODUCTION VERDICT: REPRODUCED`, 14/14 primary, 2/2 structural, 0 mismatches on the 15 deterministic arms, and **6 disclosed secondary deviations** on the hash-dependent `SHUFFLED_FAILURE_MEMORY` arm (expected, not a failure).

Measured wall times: see [VERIFICATION_STATUS.md](VERIFICATION_STATUS.md). Reference points: 372 s on 6 workers (x86_64, internal, 8 Dec), 775 s on 4 workers (Android phone, Darla Brown, 15 Dec).

Faster smoke run (3 seeds, never returns `REPRODUCED`): `make smoke`.

## 4. Inspect and recompute yourself

- Raw rows: `results/reproduction/seed_*.json` (yours) vs `data/sealed/KSR81R_RAW_RESULTS/seed_*.json` (sealed).
- Preregistration: `data/sealed/KSR81R_PREREGISTRATION.json`, lock `data/sealed/prereg_sha256.txt`.
- Claim definitions, tolerances: `spec/EXPERIMENT_SPEC.json`. Formulas: `docs/EVALUATOR.md`.
- Negative controls: arms `FROZEN_META`, `RESET_META`, `RANDOM_META_CHANGE`, `RANDOM_DIAGNOSIS`, `SHUFFLED_FAILURE_MEMORY` are in every seed file.
- Recompute any contrast with your own code from the seed files; that is the point.

## 5. Troubleshooting

| Symptom | Cause / fix |
|---|---|
| `package_manifest_sha256` FAIL with `changed=[...]` | A file differs from the release (local edit, line-ending conversion on Windows: clone with `git config core.autocrlf false`). Report it if your copy is unmodified. |
| `evaluator_rejects_tampering` FAIL on Termux/Android | `os.link` is not permitted there. Replace the three `os.link` calls in `evaluator/adversarial_tests.py` with `shutil.copy2` and disclose the patch (as Darla Brown did). |
| `python3: not found` | Use `PYTHON=python ./VERIFY_QUICK.sh` or `python -I tools/verify_quick.py`. |
| Full run killed / out of memory | Lower `WORKERS`. |
| Deviations other than the 6 on `SHUFFLED_FAILURE_MEMORY` | That is a real finding. Do not fix it; report it with the seed files. |
| `verify_cain42_external.py` fails offline | Expected: it downloads a different bundle (EXTBENCH-RSI-1) from the web and is not part of this package's checks. |

## 6. Report

1. Fill in [INDEPENDENT_REVIEW_TEMPLATE.md](INDEPENDENT_REVIEW_TEMPLATE.md).
2. Publish it with `results/reproduction/`, `results/EVALUATION.json` and `logs/` somewhere you control (Zenodo, OSF, your repository).
3. Optional: sign with your own Ed25519 key — `attestation/make_attestation.py` (see `attestation/README.md`); never use a key CAIN gave you.
4. Open an issue here with the link. Negative and failed results are recorded the same way as positive ones.
