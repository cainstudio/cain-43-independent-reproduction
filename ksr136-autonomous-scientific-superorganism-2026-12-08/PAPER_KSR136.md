# KSR-136 — Autonomous Scientific Superorganism & Bounded RSI Master Evolution (KSR-142 & KSR-143)

**Legal Entity:** FIRME AI CORPORATION · **Status:** `AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED`  
**Source Commit:** `1e4bd2a90d79d420be358c394a2019316819bdd3` · **Protected Evaluator SHA-256:** `ae3f45e0a1a84d0dcebf7ffce23499488257b6755844f32ff2d8e85bed96da3b` (`8/8` non-interference) · **Governance:** `10/10`  
**Compute:** `$0.00` API spend · `0` LLM calls · `3.567 s` deterministic local execution

## 1. Predecessor Forensic Audit
Verified OMEGA-sealed predecessors: `KSR-20` (`OMEGA-000001802`), `KSR-81R` (`OMEGA-000002034`), `KSR-92` (`OMEGA-000002065`), `KSR-95` (`OMEGA-000002083`), `KSR-98` (`OMEGA-000002086`), and `KSR-118..135` (`OMEGA-000002105 ALLOWED`). Targeted the two explicit ceilings exposed in `KSR-118..135`: (1) the `G4→G5` saturation plateau (`+0.0000`) and (2) the `H4` equal-total-compute federation miss (`+0.0192 < +0.03`).

## 2. Experimental Results (6 Domains Including Brand-New Unseen Domain 6 `multi_agent_consensus_recovery`)
| Preregistered Hypothesis / Control | Result (Protected Held-Out) | 95% Bootstrap CI | Holm-Adj $p$ | Honest Verdict |
|---|---:|---:|---:|---|
| **H1: `G5` Meta-Synthesis vs `G4` Ceiling (14 steps)** | `+0.0083` (`0.6681` vs `0.6598`) | `[-0.0202, +0.0338]` | `1.0000` | **FAIL / NOT SUPPORTED** |
| **`G6` Superorganism vs `G0` Original Editor** | `+0.1158` (`0.6665` vs `0.5507`) | `[+0.0608, +0.1722]` | `0.0100` | **SUPPORTED** |
| **`G6` vs `G4` Non-Recursive `3×` Compute (42 steps)** | **`-0.1143`** (`3×` compute won!) | `[-0.1709, -0.0585]` | `0.0080` | **NEGATIVE (Compute Beat `G6`)** |
| **`G6` vs No-Inheritance / Shuffled Memory** | `+0.1276` / `+0.1221` | `[+0.0724, +0.1852]` | `0.0080` | **SUPPORTED** |
| **H2: Collective Challenge Federation vs Isolated (Dom 6)** | `+0.3954` (`0.9854` vs `0.5901`) | `[+0.3869, +0.4041]` | `0.0010` | **SUPPORTED** |
| **H2: Collective Challenge Federation vs Equal `4×` Compute (Dom 6)** | **`+0.3722`** (`0.9854` vs `0.6132`) | `[+0.3637, +0.3809]` | `0.0010` | **SUPPORTED (Broke KSR-124 Ceiling)** |
| **H3: Unseen Domain 6 `G6` vs `G0` & Neg Transfer `D1→D6`** | `+0.3317` / `-0.0926` (`D1` neg) | `[+0.3317, +0.3317]` | `0.0280 / 0.0010` | **SUPPORTED (Neg Transfer Caught)** |
| **H4: `2×2×2` Factorial Interaction (`D × I × M`)** | `D0_I1_M1=0.6841` vs `D1_I1_M1=0.6604` | `-0.0237` interaction | N/A | **NEGATIVE INTERACTION DISCOVERED** |

## 3. Causal Diagnosis of the Genuine Negative Finding (Why H1 Failed at 14 Steps)
The `2×2×2` factorial ablation (`D0_I1_M1 = 0.6841` vs `D1_I1_M1 = 0.6604`) revealed a **real negative architectural interaction**: early-stopping EIG screening (`D1`) terminated Stage 1 before discovering both parent primitives needed for composite meta-synthesis (`M1`). Under tight 14-step budgets, premature stopping starved meta-synthesis — explaining why `G4_nonrecursive_3x_compute` (42 steps) outperformed `G6` by `+0.1143`. By contrast, when 4 specialized lineages already held complementary parent primitives and combined them via verified cross-lineage challenge (H2 on unseen Domain 6), collective synthesis outperformed **both** the strongest isolated lineage (`+0.3954`) and equal-`4×`-compute single-lineage search (`+0.3722`, `p = 0.0010`, `FAR = 0.0000`).

## 4. Limitations & Independent Replication
- **Sustained acceleration:** NOT ESTABLISHED (`velocity_regime = diminishing_returns`).
- **Multi-day soak:** Persistent checkpoint/resume state (`CHECKPOINT.json`) and 30-min `cain-rsi-organism.timer` are live; multi-day soak cannot be claimed until multi-day wall-clock time elapses.
- **External replications:** **0 unaffiliated external researchers** have executed this bundle.

```bash
python3 -B verify_ksr136_offline.py
```
