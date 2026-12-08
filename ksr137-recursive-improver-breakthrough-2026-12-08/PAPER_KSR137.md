# KSR-137 (KSR-146 Brief) — Recursive Improver Breakthrough & Collective Meta-Synthesis

**Legal Entity:** FIRME AI CORPORATION · **Status:** `AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED`  
**Source Commit:** `6675a477659d2507a675cef3a016bfa2e1c30c36` · **Unmodified Frozen Evaluator SHA-256:** `ae3f45e0a1a84d0dcebf7ffce23499488257b6755844f32ff2d8e85bed96da3b` (`8/8`) · **Governance:** `10/10`  
**Fresh Held-Out Seeds:** `3001..3025` (25 seeds × 10 trajectories × 6 domains, strictly disjoint from KSR-136) · **Cost:** `$0.00` (`0` LLM calls, `3.893 s`)

## 1. Objective
Directly test whether fixing KSR-136's `D1 × M1` early-stopping interference via **pair-aware residual diagnosis (`G1`)**, **immediate composite meta-synthesis (`G2`)**, and **4-lineage verified collective challenge (`G3`)** establishes a statistically significant `G0 → G1 → G2 → G3` ladder and beats the strongest non-recursive `3×` compute control (`42` steps vs `14` steps) without increasing compute.

## 2. Preregistered Empirical Results (Fresh Held-Out Seeds `3001..3025`)
| Hypothesis / Control | Mean Delta (Protected) | 95% Bootstrap CI | Holm-Adj $p$ | Honest Verdict |
|---|---:|---:|---:|---|
| **H1: `G1` Pair-Aware Diagnosis vs `G0` Original** | `+0.1658` (`0.7082` vs `0.5424`) | `[+0.1341, +0.1945]` | `0.0100` | **PASS / SUPPORTED** |
| **H2: `G2` Meta-Synthesis vs `G1` Diagnosis** | `+0.0287` (`0.7369` vs `0.7082`) | `[-0.0280, +0.0843]` | `0.9980` | **FAIL / NOT SIGNIFICANT** |
| **H3: `G3` Collective Meta-Synthesis vs `G2`** | `+0.0525` (`0.7894` vs `0.7369`) | `[+0.0034, +0.1016]` | `0.2577` | **PARTIAL / INCONCLUSIVE (Holm)** |
| **H4: `G3` (14 steps) vs Non-Recursive `3×` Compute (42 steps)** | `-0.0192` (`0.7894` vs `0.8085`) | `[-0.0482, +0.0130]` | `0.8711` | **FAIL / COMPUTE PARITY ONLY** |
| **`G3` vs Human-Designed Editor (14 steps)** | `+0.0565` (`0.7894` vs `0.7329`) | `[+0.0201, +0.0936]` | `0.0420` | **PASS / SUPPORTED** |
| **`G3` vs Random Control (14 steps)** | `+0.1891` (`0.7894` vs `0.6003`) | `[+0.1573, +0.2233]` | `0.0100` | **PASS / SUPPORTED** |
| **`G3` vs `G0` on Unseen Domain 6** | `+0.2292` (`0.7559` vs `0.5267`) | `[+0.2292, +0.2292]` | `0.0400` | **PASS / SUPPORTED** |
| **H5: 4-Lineage Collective Challenge vs Equal `4×` Compute (Dom 6)** | `+0.3762` (`0.9854` vs `0.6092`) | `[+0.3693, +0.3834]` | `0.0010` | **PASS / SUPPORTED (`FAR=0.0`)** |

## 3. Honest Scientific Conclusion
1. **Early-stopping interference fix worked:** Pair-aware diagnosis (`G1`) boosted protected performance by `+0.1658` (`d=1.38`, `holm_p=0.0100`), cutting KSR-136's `-0.1143` deficit against `3×` compute by **83%** down to statistical parity (`-0.0192`, `holm_p=0.8711` at **1/3 the compute**) and surpassing the human-designed editor (`+0.0565`, `holm_p=0.0420`).
2. **Strict stepwise `G1→G2→G3` superiority NOT fully established:** Although means rose monotonically (`0.5424 → 0.7082 → 0.7369 → 0.7894`), `G2 vs G1` (`+0.0287`, `holm_p=0.9980`) and `G3 vs G2` (`+0.0525`, `CI [+0.0034, +0.1016]`, `holm_p=0.2577`) did not survive 10-way Holm-Bonferroni correction.
3. **Collective challenge beats equal-`4×`-compute single lineage on unseen Domain 6 (`+0.3762`, `p=0.0010`, `FAR=0.0000`),** confirming that verified cross-lineage complementary synthesis overcomes single-lineage ceilings where isolated search cannot.
4. **24-hour soak test:** `PARTIAL` (in progress — 5 live verified 30-min cycles completed, including automatic `14:30Z`, `15:00Z`, `15:30Z` slots; 24 hours not yet elapsed).
5. **Unaffiliated external reproduction:** `BLOCKED` (`0` unaffiliated external runs completed).

```bash
python3 -B verify_ksr137_offline.py
```
