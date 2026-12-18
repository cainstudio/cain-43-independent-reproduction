# START HERE — Independent verification of CAIN

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · SECOND-ORDER RSI: NOT ESTABLISHED · MULTI-GENERATIONAL COMPOUNDING: NOT ESTABLISHED · LEVEL E: NOT ESTABLISHED · INDEPENDENT SCIENTIFIC REPLICATION OF RSI: NOT OBTAINED**

You do not need to trust CAIN's developers. This page gets you from zero to your own verdict.

## What this is, in plain English

- **CAIN-42** is FIRME AI CORPORATION's research program on recursive self-improvement (RSI): software that improves programs, and tries to improve the procedure that does the improving. **CAIN-43** is the name of this reproduction package.
- This repository contains one experiment, **KSR-81R**, that anyone can run: the frozen engine source, the original sealed results (40 seeds), an evaluator written separately from the engine, and tamper tests. Pure Python standard library; no network, keys, GPU, model weights or paid API.
- **What KSR-81R showed:** in a small constructed program-synthesis setting, an engine that invents its own building blocks and tunes its own search procedure beat frozen, first-order, reset and random controls (14 preregistered contrasts).
- **What it did not show:** a gain from recursion **at equal compute**. Its "compute-matched" controls reset their library each generation; with the library kept (KSR-143R, 40 fresh seeds) the recursive arm led by +0.0433, below the study's own 0.05 bar ([correction](https://github.com/cainstudio/cain42-agi-rsi-superorganism-evidence-2026-12-14/blob/df24b796fb94f6d9412a1228c287eda837c5afa8/corrections-2026-12-15/README.md#3-ksr-81r)). A hand-designed static procedure also beat it (−0.0408).

## The path

| Step | Command | Time (measured) | What a pass means |
|---|---|---|---|
| **1. Inspect the source** | read `cain/ksr81r/` (6 files) and `evaluator/` | — | The engine that produced the sealed record is here, pinned by `spec/ENGINE_SHA256.json` |
| **2. Quick integrity check** | `./VERIFY_QUICK.sh` | **10.3 s** (2 vCPU x86_64, Python 3.14.4) | Files match published hashes; sealed statistics recompute from sealed raw rows; tampered copies are rejected. **Not a reproduction.** |
| **3. Full reproduction** | `WORKERS=4 ./VERIFY_FULL.sh` | see [VERIFICATION_STATUS.md](VERIFICATION_STATUS.md) (internal: 372 s on 6 workers) | The frozen engine, run on your machine, regenerates the sealed record; evaluator says `REPRODUCED`. **An engine reproduction, not a scientific replication.** |
| **4. Challenge the results** | [INDEPENDENT_REPLICATION_PROTOCOL.md](INDEPENDENT_REPLICATION_PROTOCOL.md) | your choice | Your own targets, your own controls, your own statistics |
| **5. Report** | [REPRODUCE_AND_REPORT.md](REPRODUCE_AND_REPORT.md) + [INDEPENDENT_REVIEW_TEMPLATE.md](INDEPENDENT_REVIEW_TEMPLATE.md) | — | Failures are published like successes |

```bash
git clone https://github.com/cainstudio/cain-43-independent-reproduction.git
cd cain-43-independent-reproduction
./VERIFY_QUICK.sh --expect-commit <sha you took from outside this repo>   # ends with: QUICK INTEGRITY CHECK: PASS (8/8 steps) — anchored ...
WORKERS=4 ./VERIFY_FULL.sh   # ends with: FULL REPRODUCTION VERDICT: REPRODUCED
```

Windows or no `sh`: `python -I tools/verify_quick.py`.

## Read next

| | |
|---|---|
| Every claim, its class and how to check it | [CLAIMS_AND_EVIDENCE_MATRIX.md](CLAIMS_AND_EVIDENCE_MATRIX.md) (machine-readable: [claims/CLAIMS_REGISTRY.json](claims/CLAIMS_REGISTRY.json)) |
| What the experiment cannot show | [EXPERIMENTAL_LIMITATIONS.md](EXPERIMENTAL_LIMITATIONS.md) |
| What is open, what is private, what to trust | [SECURITY_AND_TRUST_BOUNDARIES.md](SECURITY_AND_TRUST_BOUNDARIES.md) |
| Latest real check results | [VERIFICATION_STATUS.md](VERIFICATION_STATUS.md) |
| All of CAIN's RSI claims (not just this one) | [cain42-rsi-evidence-atlas](https://github.com/cainstudio/cain42-rsi-evidence-atlas) |

## Who has checked this so far

- **Darla Brown** (signed, self-declared independent) signed an Ed25519 attestation of a live re-run of this frozen engine on Android/Termux (15 Dec 2026): `REPRODUCED`, 14/14 primary, 2/2 structural; the signature verifies 11/11 ([record](external_reproductions/2026-12-15-darla-brown/README.md), [Zenodo](https://zenodo.org/records/25246277)). Her independence is self-declared, not verified by CAIN; the raw seed bundle is not yet on Zenodo.
- **Amanda** signed a paid offline review of published files in 100 CAIN repositories (not this engine run): [ledger](https://github.com/cainstudio/cain-42-external-review-ledger).
- CAIN's own clean-room runs are packaging tests and are **not** counted as independent.
- **Nobody outside CAIN has yet independently re-implemented the experiment** or produced new evidence for the recursion hypothesis. That is the open invitation.

## Contact

Open an issue (template: *Independent review report*) or a [discussion](https://github.com/cainstudio/cain-43-independent-reproduction/discussions/2). Security problems: see [SECURITY.md](SECURITY.md). You never need CAIN's permission to publish your result.
