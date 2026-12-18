<!-- START-HERE:BEGIN -->
# START HERE — Independent verification of CAIN

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · SECOND-ORDER RSI: NOT ESTABLISHED · MULTI-GENERATIONAL COMPOUNDING: NOT ESTABLISHED · LEVEL E: NOT ESTABLISHED · INDEPENDENT SCIENTIFIC REPLICATION OF RSI: NOT OBTAINED**

This repository lets anyone rerun one CAIN-42 recursive-self-improvement experiment, **KSR-81R**, from the frozen engine source, offline, with Python 3.10+ and nothing else. Its result after correction: the recursive engine beats frozen, reset and random controls, but shows **no gain from recursion at equal compute** (+0.0433, below its own 0.05 bar), and a hand-designed procedure beats it.

**INSPECT THE SOURCE → BUILD → RUN → REPRODUCE THE EVIDENCE → CHALLENGE THE RESULTS**

```bash
git clone https://github.com/cainstudio/cain-43-independent-reproduction.git
cd cain-43-independent-reproduction
./VERIFY_QUICK.sh --expect-commit <sha>   # integrity check (~10 s); last line: QUICK INTEGRITY CHECK: PASS (8/8 steps) — anchored ...
                             # without --expect-commit the result is UNANCHORED (package checked only against itself)
WORKERS=4 ./VERIFY_FULL.sh   # full engine reproduction; last line: FULL REPRODUCTION VERDICT: REPRODUCED
```

The quick check is **integrity only**. The full run is an **engine reproduction**, not a scientific replication. Neither is evidence of AGI.

| | |
|---|---|
| Guide for researchers | [RESEARCHER_START_HERE.md](RESEARCHER_START_HERE.md) |
| Every claim, its class, how to check it | [CLAIMS_AND_EVIDENCE_MATRIX.md](CLAIMS_AND_EVIDENCE_MATRIX.md) |
| Latest real check results (commit, time, output) | [VERIFICATION_STATUS.md](VERIFICATION_STATUS.md) |
| Limits · trust boundaries | [EXPERIMENTAL_LIMITATIONS.md](EXPERIMENTAL_LIMITATIONS.md) · [SECURITY_AND_TRUST_BOUNDARIES.md](SECURITY_AND_TRUST_BOUNDARIES.md) |
| Challenge it with your own targets | [INDEPENDENT_REPLICATION_PROTOCOL.md](INDEPENDENT_REPLICATION_PROTOCOL.md) · [REPRODUCE_AND_REPORT.md](REPRODUCE_AND_REPORT.md) · [report template](INDEPENDENT_REVIEW_TEMPLATE.md) |
| Outside checks so far | Darla Brown: signed, self-declared independent re-run of this frozen engine, 14/14 · Amanda: signed paid offline review of other CAIN files · no independent scientific replication yet |
<!-- START-HERE:END -->

<!-- EXTERNAL-VERIFY-60S:BEGIN -->
## Separate check of a different study: EXTBENCH-RSI-1 (`OMEGA-000002138`)

**This does not check this package or KSR-81R.** `verify_cain42_external.py` downloads the EXTBENCH-RSI-1 bundle from clawx.click and GitHub, so it needs network access and a CAIN-operated website. For this package use `./VERIFY_QUICK.sh` above. If you want to run it, download the file, read it, then run it (Python 3.10+, no pip installs):

```bash
curl -fsSLO https://raw.githubusercontent.com/cainstudio/cain-43-independent-reproduction/main/verify_cain42_external.py
less verify_cain42_external.py   # read it first
python3 -I verify_cain42_external.py
```

Then submit your verification receipt (or critique/failure report) using the [External Reproduction Audit Issue Template](https://github.com/cainstudio/cain-43-independent-reproduction/issues/new?template=external-reproduction-audit.md).  
**Current count of verified signed external KSR-81R live-engine attestations:** `1` ([Darla Brown, 2026-12-15, Zenodo `10.5281/zenodo.25246277`](external_reproductions/2026-12-15-darla-brown/README.md), Ed25519 `11/11` PASS; raw bundle upload pending on Zenodo) · **Earlier unsigned reported re-runs:** `1` ([2026-12-11](reported_runs/2026-12-11/README.md)) · **Independent Class-E scientific replication:** still open.
<!-- EXTERNAL-VERIFY-60S:END -->

# CAIN-43 — Independent Reproduction Package: KSR-81R

<!-- KSR81R-CORRECTION-2026-12-15:BEGIN -->
> **Correction, 15 December 2026: KSR-81R shows no second-order gain at equal compute.** Its compute-matched and larger-budget controls (P7, P8) and its compounding contrast (P13) used arms that reset their library every generation. With the library kept (KSR-143R, 40 fresh seeds, 1.001x compute), the recursive arm led by **+0.0433** (95% interval +0.0208 to +0.0659), below the study's 0.05 bar. The original files and numbers are unchanged. [Details](https://github.com/cainstudio/cain42-agi-rsi-superorganism-evidence-2026-12-14/blob/main/corrections-2026-12-15/README.md#3-ksr-81r)
<!-- KSR81R-CORRECTION-2026-12-15:END -->

**Status line:** `AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED`

This repository is the standalone frozen-engine reproduction kit for KSR-81R and the ledger of external verification/reproduction results submitted against it. The five evidence classes below are kept strictly separate and never merged.

| Evidence class | Count | Scope |
|---|---:|---|
| A. External reviewer attestations | **1** | Amanda (`1amanda-ctrl`), Ed25519, 47 deterministic offline checks (3 packaging + 34 bundle + 10 KSR-84R replay), 2026-12-07. **Independence unverified** by the ledger's own assessment. Does **not** include source-level live engine execution. |
| B. Offline artifact verifications | **1 signer-reported** | Same attestation: SHA-256 manifests, Merkle roots, Ed25519 seals, published raw rows. **Independence not verified.** |
| C. Statistical reanalyses reported in a scoped attestation | **1 signer-reported** | Same attestation: recomputation of published contrasts from frozen raw data. **Independence not verified.** |
| **D. External live frozen-engine reproductions (KSR-81R)** | **1 signed attestation verified** (+ 1 unsigned reported) | **Darla Brown** (Independent, unaffiliated — self-declared), 2026-12-15, Android/Termux `aarch64`, Python 3.14.10, `775.1 s`: **`REPRODUCED`** (`14/14` primary, `2/2` structural, `0` determinism mismatches over 40 seeds, `6` disclosed secondary null-control deviations, `11/11` tamper checks with disclosed `os.link` -> `shutil.copy2` Termux patch in `evaluator/adversarial_tests.py`; frozen engine unchanged). Ed25519 attestation (`dIj50sldHD+gXRtz8M6NHG3/z/Fo2ZamemELJPeYX7c=`) passes `11/11` in `attestation/verify_attestation.py` and cryptographically matches `Darla_Brown_DIGEST.sha256` ([Zenodo `10.5281/zenodo.25246277`](https://zenodo.org/records/25246277) · [verification record](external_reproductions/2026-12-15-darla-brown/README.md)). **Archival gap:** Zenodo `25246277` currently hosts `ATTESTATION.json` and `Darla_Brown_DIGEST.sha256` only; the zip bundle (`sha256 101c43f0…`), raw seed JSONs, `EVALUATION.json`, logs, and `termux_patch.diff` are pending upload to Zenodo. Separately, an earlier **unsigned** Android/Termux terminal log (`2026-12-11`, `40/40` seeds, `14/14` primary) is archived in [`reported_runs/2026-12-11/`](reported_runs/2026-12-11/README.md) and is not counted as verified independent. |
| **E. Independent scientific replications** | **Still open** | No unaffiliated researcher has independently implemented the experiment and generated new evidence for the hypothesis. |

An internal clean-room run by CAIN is documented in
[`results/INTERNAL_CLEAN_ROOM_TEST.md`](results/INTERNAL_CLEAN_ROOM_TEST.md). It is a
packaging test. **It is not counted as an independent reproduction.**

---

## What this package reproduces

The **KSR-81R confirmatory experiment**:

- 40 preregistered seeds (`1000..1039`)
- 16 arms
- 10 generations
- base evaluation budget 260 ops per unsolved task
- four deterministic domains (`algebraic`, `graph`, `sequential`, unseen `dynamic`)
- pure Python standard library; **no network, no API keys, no model weights, no datasets to download**

The claim under test is bounded and specific: a frozen 1-step-local `V0` vocabulary
solves `0.000` of held-out tasks, while the recursive meta-improver invents executable
micro-IR primitives and outperforms frozen-meta, first-order, reset, random-meta,
2x-compute and 3x-compute controls on held-out tasks, an empty-library inventor-only
test and an unseen transfer domain.

It does **not** test AGI, Level E, open-ended arbitrary program synthesis, or general
recursive self-improvement.

---

## Quickstart (any Linux/macOS/ARM64, Python 3.10+)

```bash
git clone https://github.com/cainstudio/cain-43-independent-reproduction
cd cain-43-independent-reproduction

# 1. Verify the frozen engine and sealed record against their published hashes.
python3 evaluator/verify_frozen.py

# 2. Execute the frozen experiment (40 seeds x 16 arms x 10 generations).
#    Estimated 6-12 min on 4 workers, 22-30 min on 1 worker.
python3 engine/run_frozen.py --workers 4 --out results/reproduction

# 3. Run the independent evaluator. It recomputes every statistic from your raw rows.
python3 evaluator/independent_evaluator.py \
  --reproduction results/reproduction \
  --out results/EVALUATION.json

# 4. Run the adversarial suite that proves the evaluator rejects tampering.
python3 evaluator/adversarial_tests.py
```

Expected `verify_frozen.py`: `10/10 checks passed -> FROZEN ARTIFACTS VERIFIED`.
Expected evaluator verdict on a correct run: `REPRODUCED`, with
`14/14` primary claims and `2/2` structural claims.

If your run differs, that is the most important result in this repository. Publish it.
See [`docs/EXTERNAL_SUBMISSION.md`](docs/EXTERNAL_SUBMISSION.md). The public
invitation is [issue #1](https://github.com/cainstudio/cain-43-independent-reproduction/issues/1)
and [discussion #2](https://github.com/cainstudio/cain-43-independent-reproduction/discussions/2).

### Smoke test (3 seeds, ~2 min)

```bash
python3 engine/run_frozen.py --quick --out results/smoke
python3 evaluator/independent_evaluator.py --reproduction results/smoke --allow-partial
```

`--allow-partial` can only return `PARTIAL_SMOKE_ONLY`. It never returns `REPRODUCED`.

---

## Why this target

KSR-81R is the strongest CAIN experiment that is both scientifically meaningful and
genuinely executable by an outsider:

| Criterion | KSR-81R |
|---|---|
| Scientific importance | autonomous invention + second-order meta-improvement + cross-domain transfer |
| Frozen source | yes, snapshot pinned by SHA-256 |
| Frozen inputs | deterministic generator in the engine; no external dataset |
| Raw data | all 40 seed files published, sealed by manifest and Merkle root |
| Independent scoring | yes — `evaluator/independent_evaluator.py` is a separate implementation |
| Compute | 6-12 min on 4 CPU workers; $0 |
| Credentials | none |
| Pass/fail | 14 preregistered contrasts with effect floors, Holm correction and 95% CIs |
| Known nondeterminism | one disclosed hash-dependent secondary null control |

The original **engine source was previously withheld** under CAIN's IP policy. It is
released here as a frozen snapshot, and since 18 December 2026 it is under
**Apache-2.0** like the rest of this repository. CAIN's current development engine and
operator library remain private and are not part of this repository. See [`NOTICE.md`](NOTICE.md).

---

## Repository map

```
cain/ksr81r/                     frozen engine snapshot (domains, micro-IR, diagnosis, meta, engine)
spec/EXPERIMENT_SPEC.json        preregistered claims, tolerances, seeds, arms, compute
spec/ENGINE_SHA256.json          engine file hashes
data/sealed/                     complete sealed KSR-81R record (40 raw seeds, statistics, seal, manifest)
evaluator/verify_frozen.py       artifact-integrity verifier (no engine import)
evaluator/independent_evaluator.py  independent statistics + tolerance adjudication
evaluator/adversarial_tests.py   11 tamper/missing/duplicate/config rejection tests
engine/run_frozen.py             standalone runner (forces PYTHONHASHSEED=0)
attestation/                     schema, template, and verification for a researcher's signed result
docs/                            install (x86_64, ARM64, Termux, containers), execution, submission
results/                         your outputs (raw run, evaluation, attestation)
```

## What a result means — and does not mean

- **`REPRODUCED`** (from the evaluator) means: the engine on your machine regenerated
  the sealed raw record within preregistered tolerances, and the statistics recomputed
  from your rows match the sealed statistics. It is *your* execution, but the verdict is
  only an evaluator verdict until you sign and publish an attestation.
- A **live engine reproduction** counter increments only when an identifiable
  unaffiliated researcher executes the engine in an independently controlled
  environment, publishes raw output, execution logs, evaluator output, deviations and a
  detached signature made with their own key, and CAIN verifies that signature without
  generating it.
- A **scientific replication** is a stronger, separate class: an independent
  implementation or genuinely new evidence for the underlying hypothesis. It is not
  implied by re-running this engine.

An OMEGA seal or SHA-256 manifest proves **integrity**, never **truth**. A failed
reproduction will be published with the same care as a successful one.

## License

Everything in this repository — the frozen engine under `cain/`, the evaluator, verifiers,
scripts, sealed record and documents — is licensed under the **Apache License 2.0**
([`LICENSE`](LICENSE)), from 18 December 2026. This replaces the earlier non-commercial
Research Reproduction License (`LICENSE-CODE`, now a pointer) and the earlier CC BY 4.0
statement for documents. Third-party records keep their own licences (for example
Darla Brown's Zenodo record, CC BY 4.0).

---

## Package integrity

After cloning, you can check every shipped file against the release manifest:

```bash
sha256sum -c spec/PACKAGE_MANIFEST.sha256
```

The manifest covers the engine, evaluator, specification, attestation tooling,
documentation and the sealed reference record. It does not cover your generated
`results/` directory. If a single byte of the shipped package changes, this check
fails — which is the point.
