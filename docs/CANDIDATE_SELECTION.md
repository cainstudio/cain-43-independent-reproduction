# Reproduction target selection

**Selected: KSR-81R — autonomous micro-IR primitive invention and recursive
meta-improvement (confirmatory run).**

## Candidates considered

| Candidate | Scientific importance | Executable source | Frozen inputs | Raw data | Independent scoring | Compute | Pass/fail clarity | Decision |
|---|---|---|---|---|---|---|---|---|
| **KSR-81R engine replay** | **High** — invention beyond a frozen V0, second-order meta-improvement, transfer, compute-matched controls | **Yes**, 5.4k LOC pure stdlib (released here as a frozen snapshot) | **Yes** — deterministic generator; no dataset or weights | **Yes** — 40 raw seed files, manifest, Merkle root, seal | **Yes** — new evaluator written for this package | **6–12 min / 4 cores** | **Yes** — 14 preregistered contrasts, effect floors, Holm, CIs | **SELECTED** |
| Primitive invention (KSR-96 GAP-OP) | High | Public repo ships verifier and evidence; engine source not public | Partly | Yes | Verifier exists but is vendor-written | Low | 382-check verifier; claims partly null | Rejected for round 1: source/reproducibility weaker, and its headline is a mix of supported claims and walls. A good second target. |
| Cross-lineage transfer (KSR-92 / lineage tests) | Medium-high | Evidence + reanalysis, engine withheld | Yes | Yes | Reanalysis possible | Low | Clear contrasts | Rejected for round 1: offline statistical scope already externally covered; no stronger live-execution path than KSR-81R. |
| Recursive improvement (KSR-83) | High | Engine withheld; seal **DENIED** at verifier stage | Yes | Yes | Reanalysis possible | Low | Clear but negative/partial | Rejected for round 1: a denied seal and a negative late−early slope make it a poor first live-reproduction target. It should be reproduced later precisely because it is negative. |
| KSR-107 partition probe | Medium | Small, public | Yes | Yes | Vendor verifier | Very low | Clear | Rejected for round 1: constructed microcosm, narrower capability, and the live-source path is less mature. Good as a fast follow-up. |
| KSR-95 15-arm clean-room study | High | Public verifier; engine not clearly vendored | Partly | Yes | Vendor verifier | Low-medium | 7/14 supported, honest nulls | Rejected for round 1: the public status is mostly offline evidence; KSR-81R has a cleaner executable loop. |

## Why not the easiest experiment

KSR-107 is easier and smaller. It was not chosen because it demonstrates a narrow
partition-selection probe in a constructed microcosm, not the core capability. The
mission explicitly says not to default to the easiest target when it has little
scientific significance.

KSR-81R is still tractable: pure Python, no network, no weights, under 12 minutes
on four cores. It tests a meaningful capability (autonomous invention of executable
primitives and meta-level improvement) with controls that can falsify it:

- frozen base vocabulary `V0` must solve **0.000**;
- `FULL_RECURSIVE_META` must beat `FROZEN_META`, `FIRST_ORDER_ONLY`, `RESET_META`,
  `RANDOM_META_CHANGE`, `NO_FAILURE_DIAGNOSIS`, `RANDOM_DIAGNOSIS`;
- it must beat **2x** and **3x** non-recursive compute at lower total ops;
- it must transfer to an unseen fourth domain;
- it must show zero false positives on unseen larger-size tests.

The sealed record also publishes a negative secondary result: the recursive
meta-improver roughly matches, and slightly trails, a strong static
`HUMAN_DESIGNED_META` control (`-0.0408`, 95% CI `[-0.0649, -0.0168]`). That
negative is part of the target and must survive reproduction too.

## Pre-execution frozen specification

`spec/EXPERIMENT_SPEC.json` was written before any execution in this package. It
fixes:

- seed list `1000..1039`;
- all 16 arms;
- 10 generations;
- base budget 260;
- `PYTHONHASHSEED=0`;
- 14 primary claims with direction, minimum effect, and Holm threshold;
- structural claims (`V0 = 0`, zero false positives, ≥600 admissions, ≥20 distinct primitives);
- determinism contract and the one disclosed nondeterministic arm;
- numeric tolerances;
- verdict vocabulary (`REPRODUCED`, `PARTIALLY_REPRODUCED`, `NOT_REPRODUCED`, `INVALID`);
- counters that must not move without external evidence.

The specification is frozen by hash in the repository commit. Any change requires a
new commit and a documented deviation; it cannot be edited after seeing a result.
