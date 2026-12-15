<!-- EXTERNAL-VERIFY-60S:BEGIN -->
## 60-Second Zero-Dependency External Audit (`EXTBENCH-RSI-1` · `OMEGA-000002138`)

Run on any clean machine with Python 3.10+ (no pip installs, zero CAIN imports):

```bash
curl -fsSL https://raw.githubusercontent.com/cainstudio/cain-43-independent-reproduction/main/verify_cain42_external.py | python3 -I -
```

Then submit your verification receipt (or critique/failure report) using the [External Reproduction Audit Issue Template](https://github.com/cainstudio/cain-43-independent-reproduction/issues/new?template=external-reproduction-audit.md).  
**Current count of verified independent external reproductions:** `0` (`EXTERNAL_REPRODUCTION_PENDING`).
<!-- EXTERNAL-VERIFY-60S:END -->

# CAIN-43 — Independent Reproduction Package: KSR-81R

<!-- KSR81R-CORRECTION-2026-12-15:BEGIN -->
> **Correction, 15 December 2026: KSR-81R shows no second-order gain at equal compute.** Its compute-matched and larger-budget controls (P7, P8) and its compounding contrast (P13) used arms that reset their library every generation. With the library kept (KSR-143R, 40 fresh seeds, 1.001x compute), the recursive arm led by **+0.0433** (95% interval +0.0208 to +0.0659), below the study's 0.05 bar. The original files and numbers are unchanged. [Details](https://github.com/cainstudio/cain42-agi-rsi-superorganism-evidence-2026-12-14/blob/main/corrections-2026-12-15/README.md#3-ksr-81r)
<!-- KSR81R-CORRECTION-2026-12-15:END -->

**Status line:** `AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED`

**This repository is a reproduction kit, not a reproduction.** It exists so that an
unaffiliated researcher can execute the actual frozen KSR-81R engine and decide,
independently, whether the sealed result survives. The counters below are literal.

| Evidence class | Count | Scope |
|---|---:|---|
| External reviewer attestations | **1** | Amanda (`1amanda-ctrl`), Ed25519, 47 deterministic offline checks (3 packaging + 34 bundle + 10 KSR-84R replay), 2026-12-07. **Independence unverified** by the ledger's own assessment. Does **not** include source-level live engine execution. |
| Offline artifact verifications | **1 signer-reported** | Same attestation: SHA-256 manifests, Merkle roots, Ed25519 seals, published raw rows. **0 verified independent.** |
| Statistical reanalyses reported in a scoped attestation | **1 signer-reported** | Same attestation: recomputation of published contrasts from frozen raw data. **0 verified independent.** |
| **Independent live engine reproductions** | **0** | No unaffiliated researcher has executed the frozen engine in an independently controlled environment and published a signed attestation. |
| **Independent scientific replications** | **0** | No unaffiliated researcher has independently implemented the experiment and generated new evidence for the hypothesis. |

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
released here as a frozen, non-commercial **research reproduction** snapshot under
`LICENSE-CODE`; the canonical engine remains private. This exception exists solely so
that the scientific claim can be executed by an outsider. See [`NOTICE.md`](NOTICE.md).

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

- Code: [`LICENSE-CODE`](LICENSE-CODE) — Research Reproduction License v1.0. Non-commercial;
  reproduction and verification only; no redistribution of modified engine source.
- Evidence and documents: [`LICENSE`](LICENSE) (CC BY 4.0) unless stated otherwise.
- Commercial licensing / source access: `security@cainstudio.online`.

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
