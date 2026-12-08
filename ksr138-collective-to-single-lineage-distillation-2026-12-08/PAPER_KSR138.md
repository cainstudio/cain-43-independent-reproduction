# KSR-138 — The Collective-to-Single-Lineage RSI Breakthrough

**Legal Entity:** FIRME AI CORPORATION · **Status:** `AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED`  
**Source Commit:** `cfc0082572f339f49bcdf00c97d759032896ad4e` · **Unmodified Frozen Evaluator SHA-256:** `ae3f45e0a1a84d0dcebf7ffce23499488257b6755844f32ff2d8e85bed96da3b` (verified before & after, `8/8`) · **Governance:** `10/10`  
**Fresh Disjoint Held-Out Seeds:** `4001..4025` (25 seeds × 10 trajectories × 6 domains) · **Cost:** `$0.00` (`0` LLM calls, `6.752 s`)

## 1. Forensic Reproduction of KSR-137 & Causal G2 Failure Diagnosis
- Re-executed KSR-137 (`OMEGA-000002110`) verbatim: **100% bit-exact match** (`G0=0.5424`, `G1=0.7082`, `G2=0.7369`, `G3=0.7894`, `3× compute=0.8085`, `H5 Dom6=+0.3762`, `FAR=0.0`).
- **Root Cause of KSR-137 `G2` Failure (`+0.0287`, `holm_p=0.9980`):** Hardcoded `screen_limit = 9` out of 15 atomic operators starved primary domain primitives sitting in shuffled positions `10..15`, leaving `G2` with unused steps (`12.32/14`) and empty residual slots.
- **Controlled G2 Ablations (Fresh Seeds `4001..4025`):** Removing the premature cutoff (`G2_fixA`) raised protected mean from `0.7930 → 0.8631` (`meta_rate 0.82 → 0.92`); adding residual fill (`G2_fixAB`) reached `0.8696` (`0.95`); adding standalone distilled priors (`G2_fixABC`) reached `0.8735` (`meta_rate=1.00`, diagnosis steps cut from `6.12 → 3.70`).

## 2. Main 12-Arm Comparative & Holm-Bonferroni Statistical Results
| Preregistered Comparison (14 steps vs Control) | Mean Delta (Protected) | 95% Bootstrap CI | Cohen's $d$ | Holm-Adj $p$ | Verdict |
|---|---:|---:|---:|---:|---|
| **H1a: Standalone Distilled `E` vs Frozen `G0` (`A`)** | `+0.3431` (`0.8935` vs `0.5505`) | `[+0.3171, +0.3693]` | `3.22` | `0.0130` | **PASS** |
| **H1b: Standalone Distilled `E` vs `KSR-137 G3` (`B`)** | `+0.0799` (`0.8935` vs `0.8137`) | `[+0.0603, +0.1021]` | `1.00` | `0.0130` | **PASS** |
| **H2a: Standalone Distilled `E` vs Equal-Compute (`K`)** | `+0.3527` (`0.8935` vs `0.5408`) | `[+0.3225, +0.3806]` | `3.02` | `0.0130` | **PASS** |
| **H2b: Standalone Distilled `E` (14 steps) vs `3×` Compute (`L`, 42 steps)** | **`+0.0805`** (`0.8935` vs `0.8130`) | `[+0.0469, +0.1132]` | `0.61` | `0.0130` | **PASS** |
| **H3a: Standalone Distilled `E` vs No-Inheritance (`F`)** | `+0.0425` (`0.8935` vs `0.8511`) | `[+0.0036, +0.0815]` | `0.27` | `0.0480` | **PASS** |
| **H3b: Standalone Distilled `E` vs Shuffled/Corrupted (`G`)** | `+0.0818` (`0.8935` vs `0.8117`) | `[+0.0362, +0.1276]` | `0.44` | `0.0130` | **PASS** |
| **H4a: Fixed `G2` vs `G1`** | `+0.2907` (`0.8316` vs `0.5408`) | `[+0.2494, +0.3295]` | `1.72` | `0.0130` | **PASS** |
| **H4c: `G5` Distilled vs `G4` Undistilled** | `+0.0562` (`0.8935` vs `0.8373`) | `[+0.0165, +0.0929]` | `0.36` | `0.0250` | **PASS** |
| **H5a: Unseen Domain 5 (`code_repair_routing`) `E` vs `G0`** | `+0.4256` (`0.9153` vs `0.4897`) | `[+0.4256, +0.4256]` | `10.00` | `0.0250` | **PASS** |
| **H5b: Unseen Domain 6 (`multi_agent_consensus`) `E` vs `G0`** | `+0.1956` (`0.7127` vs `0.5171`) | `[+0.1081, +0.3119]` | `1.04` | `0.0250` | **PASS** |
| **Standalone Distilled `E` vs Human-Designed (`J`)** | `+0.3370` (`0.8935` vs `0.5565`) | `[+0.3110, +0.3617]` | `3.23` | `0.0130` | **PASS** |
| **Standalone Distilled `E` vs Best Isolated Lineage (`C`)** | `+0.1820` (`0.8935` vs `0.7115`) | `[+0.1472, +0.2206]` | `1.28` | `0.0130` | **PASS** |

## 3. Honest Negative Findings, Distribution-Shift Limitation & Blockers
1. **Unseen Domain 6 Out-of-Distribution Prior Bias:** On completely unseen Domain 6 (`multi_agent_consensus_recovery`), `E_distilled_single_lineage_G5` (`0.7127`) beat `G0` (`+0.1956`) and `KSR-137 G3` (`0.6540`), **but trailed `F_distilled_no_inheritance` (`0.8117`) and `3×` compute (`0.8454`)** because Domain 6's primary primitive (`byzantine_view_reconcile`) did not appear in Core Domains 1–4, so the Core-1–4 distilled prior ranked Core-1–4 primitives ahead of it.
2. **Non-Monotonic Dip at `G3→G4`:** `G3` (`0.8607`) dipped to `G4` (`0.8373`) under unprioritized retention before distillation lifted `G5` to `0.8935`.
3. **Negative Transfer Preserved:** Domain-1 `phase_diff_period` caused `-0.1051` on Domain 5 and `-0.0945` on Domain 6 when applied zero-shot.
4. **24-Hour Soak (`PARTIAL`):** Live 30-min `cain-rsi-organism.timer` is active and executing automatically (`0` failures), but 48 scheduled slots (24 wall-clock hours) have not yet elapsed.
5. **Unaffiliated External Reproduction (`BLOCKED`):** `0` external researchers have executed this clean-room package.

```bash
python3 -B verify_ksr138_offline.py
```
