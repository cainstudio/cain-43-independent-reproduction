# Baselines and controls

The experiment is only meaningful because the controls can falsify it. All controls
are implemented inside the frozen engine and run on identical task draws for each
`(seed, generation)`.

| Arm | What it is | What it rules out |
|---|---|---|
| `FROZEN_V0_BASELINE` | Frozen, strictly 1-step-local `V0` vocabulary; no invention. | That the tasks are solvable by the base vocabulary. Sealed result: **0.000**. |
| `FROZEN_META` | First-order invention with a frozen meta-procedure. | That recursive meta-improvement adds nothing beyond invention. |
| `FIRST_ORDER_ONLY` | First-order search only. | That depth or recursion is doing the work. |
| `NO_META` | No meta-level search. | That the meta-procedure is necessary. |
| `RESET_META` | Resets the meta-procedure every generation. | That carrying meta-state across generations matters. |
| `RANDOM_META_CHANGE` | Random meta-procedure changes. | That any change is as good as directed change. |
| `HUMAN_DESIGNED_META` | Strong static hand-designed procedure. | That the system beats a competent human design. Sealed secondary result: it does **not** (negative result, published). |
| `COMPUTE_MATCHED_NONRECURSIVE` | 2× budget, non-recursive. | That the gain is just more compute. |
| `LARGER_BUDGET_NONRECURSIVE` | 3× budget, non-recursive. | That the gain is just even more compute. |
| `NO_FAILURE_DIAGNOSIS` | Removes failure diagnosis. | That diagnosis causes the gain. |
| `RANDOM_DIAGNOSIS` | Replaces diagnosis with random signal. | That any extra signal causes the gain. |
| `SHUFFLED_FAILURE_MEMORY` | Shuffled table lookup. | That the tabular failure memory itself helps. Secondary null; hash-dependent. |
| `NO_FAILURE_MEMORY` | Removes the tabular memory. | Same, without the lookup. |
| `OBJECT_KNOWLEDGE_ONLY` | Keeps object knowledge, drops strategy knowledge. | Which knowledge form transfers. |
| `STRATEGY_KNOWLEDGE_ONLY` | Keeps strategy knowledge, drops object knowledge. | Which knowledge form transfers. |
| `FULL_RECURSIVE_META` | Full recursive meta-improvement over the governed loop. | The treatment. |

## Compute accounting

`eval_ops` counts every evaluation, including meta-probe ops. The primary efficiency
claims (P7, P8) require `FULL_RECURSIVE_META` to beat the 2× and 3× controls **at
lower total eval_ops**, not merely at equal budget. The sealed record reports
`26715` total ops for `FULL`, versus `27444` for 2× and `37062` for 3×.

## The negative control that matters

`HUMAN_DESIGNED_META` is not a strawman. The sealed record shows the autonomous
system is roughly at parity and slightly behind it on all-task solve rate
(`-0.0408`, 95% CI `[-0.0649, -0.0168]`). A reproduction that hides this would be
incomplete. The evaluator reports all 14 primary claims and the secondary result is
preserved in `data/sealed/KSR81R_STATISTICS.json`.
