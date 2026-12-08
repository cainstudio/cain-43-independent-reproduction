# The independent evaluator

**File:** `evaluator/independent_evaluator.py`
**Imports allowed:** Python standard library only.
**Imports forbidden and statically rejected:** `cain`, `cain.ksr81r`, `engine`,
`verify_ksr81r_offline`.

The evaluator is deliberately a second implementation. It does not call the CAIN
scorer, does not import the engine, and does not trust any `verdict`/`pass` field
in the raw output. It recomputes everything from the per-seed rows.

## What it computes

For every preregistered contrast with arms `a`, `b` and metric `m`:

- paired differences `d_i = a_i - b_i` over the seeds;
- mean difference, sample SD, standard error, `t = mean / SE`, `df = n - 1`;
- two-sided p-value via the regularised incomplete beta,
  `P(|T| ≥ t) = I_{df/(df+t²)}(df/2, 1/2)`;
- 95% CI with the exact Student-t critical value found by bisection;
- Cohen's `dz = mean / SD`;
- wins / losses / ties, where `|d| ≤ 1e-12` counts as a tie to absorb
  machine round-off (the sealed record uses the same practical convention);
- Holm-Bonferroni adjustment across the 14 primary contrasts.

## Claim adjudication

For each claim in `spec/EXPERIMENT_SPEC.json`, a claim passes only if **all** hold:

1. the effect is in the preregistered direction;
2. the mean effect is at least the preregistered floor (`min_effect`);
3. the Holm-adjusted p-value is at most `0.05`;
4. the lower 95% CI bound is above zero;
5. any `also_require` condition holds (for P7/P8: total `eval_ops` of
   `FULL_RECURSIVE_META` is lower than the compute-matched control).

The effect floors are not cosmetic. They prevent a statistically significant but
scientifically trivial difference from passing.

## Determinism contract

Fifteen arms must match the sealed raw record on 12 fields with absolute tolerance
`1e-9`. `SHUFFLED_FAILURE_MEMORY` is excluded from that exact contract because its
memory lookup uses `hash()` and CPython randomises string hashes per process. The
evaluator instead checks its solve-rate, invention and false-positive fields with a
stated tolerance and explicitly excludes `eval_ops_total`. Any deviation is written
to `determinism.shuffled_arm_scientific_deviations` and disclosed in the verdict.

This is a real limitation, not a bug: it is inherited from the sealed engine. The
runner pins `PYTHONHASHSEED=0` to make the researcher's own run stable, but the
original sealed run used a different hash seed, so `eval_ops_total` for this one
secondary null control will not match. No primary contrast uses that arm's cost.

## Structural checks

- The seed set is exactly `1000..1039`; duplicates and extras are invalid.
- Every seed has all 16 arms, 10 generation rows, and config `gens=10`, budget `260`.
- `FROZEN_V0_BASELINE` has `final_all_solve_rate == 0.0` for every seed.
- `FULL_RECURSIVE_META` has zero false positives; ≥600 total admissions; ≥20
  distinct reproduced primitives (by `program_hash`).

## Verdicts

| Verdict | Meaning |
|---|---|
| `REPRODUCED` | structure valid, all 14 claims pass in your rows, 15 deterministic arms match, statistics match sealed within tolerance |
| `PARTIALLY_REPRODUCED` | structure valid, deterministic replay matched, some claims fail |
| `NOT_REPRODUCED` | deterministic replay or statistics comparison failed |
| `INVALID` | incomplete, duplicated, misconfigured, tampered or missing artifacts |
| `PARTIAL_SMOKE_ONLY` | generated with `--allow-partial`; can never be a reproduction |

## Adversarial test suite

`evaluator/adversarial_tests.py` runs 11 cases and must print `11/11`:

1. valid control → `REPRODUCED`;
2. tampered metric → rejected;
3. forged embedded verdict + tampered value → rejected;
4. missing seed → `INVALID`;
5. duplicate seed → `INVALID`;
6. altered seed identity → `INVALID`;
7. missing generation row → `INVALID`;
8. wrong budget → `INVALID`;
9. missing arm → `INVALID`;
10. tampered sealed statistics → rejected;
11. evaluator recomputes 14 contrasts rather than copying them.

The tests use the sealed record as the known-good control. That is legitimate
because the sealed record is the reference the evaluator is designed to adjudicate;
the real reproduction test is the engine run.

## What the evaluator does not do

- It does not judge external novelty.
- It does not prove the underlying hypothesis in a new domain.
- It does not verify the original preregistration ordering.
- It does not turn a run into an independent reproduction. Only an identifiable,
  unaffiliated researcher's signed attestation does that.
