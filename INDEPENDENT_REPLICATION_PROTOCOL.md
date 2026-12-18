# Independent replication protocol

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · SECOND-ORDER RSI: NOT ESTABLISHED · INDEPENDENT SCIENTIFIC REPLICATION OF RSI: NOT OBTAINED

This protocol is for researchers who want to test CAIN's claims **without relying on CAIN's interpretation of its own results**. It has three levels. Say which level you did; never report a lower level as a higher one.

| Level | Name | What you do | What it can establish |
|---|---|---|---|
| 1 | Integrity check | `./VERIFY_QUICK.sh` | The published files are the ones that were sealed, and the sealed statistics follow from the sealed raw rows |
| 2 | Engine reproduction | `./VERIFY_FULL.sh` | The frozen engine regenerates the sealed raw record on your hardware |
| 3 | Scientific replication | This protocol, sections 2–6 | Whether the hypothesis survives a test CAIN did not design |

Levels 1 and 2 cannot confirm the recursion hypothesis: a rerun of a flawed design reproduces the flaw (KSR-81R's library-reset controls are an example).

## 1. Before you start

- Record the exact commit (`git rev-parse HEAD`), OS, CPU, Python version, and whether you or your organisation have any relation to FIRME AI CORPORATION (employment, payment, family, shared accounts). Undisclosed ties make a report non-independent.
- **Pre-register.** Write your hypotheses, targets, controls, seeds, metrics, effect floor and analysis plan, then timestamp them *before* running anything (a public git commit, an OSF/Zenodo record, or an RFC 3161 timestamp). Analyses decided afterwards are exploratory and must be labelled so.

## 2. Choose your own targets

You may — and are encouraged to — select targets that CAIN's developers did not author:

- task families from an existing public benchmark, or ones you write yourself;
- a **sealed held-out split** that you keep private until your runs are locked (publish its hash first, the content after);
- at least one domain that is not in `cain/ksr81r/domains.py`.

You do not need CAIN's approval for your target choice. If the engine cannot express your tasks, that is a finding; report it.

## 3. Required controls (equal compute)

Every comparison must be at **equal measured compute** (the engine's `eval_ops`, or wall time on the same hardware — state which). At minimum:

| Control | Purpose |
|---|---|
| Frozen baseline (no improvement at all) | Is there any improvement? |
| First-order only (improves solutions, never the improver) | Is there anything beyond ordinary search? |
| **Library-kept** equal-compute control | The control KSR-81R lacked: same inherited library, same budget, no recursive meta-step |
| Random edit to the improver | Is the improver's self-change better than chance? |
| Extra search (same total budget spent on more search) | Is the gain just more compute? |
| Human-designed static procedure | Does self-improvement beat a careful hand design? (KSR-81R: it did not) |

## 4. Measure these separately — never as one "RSI score"

Primitive reuse · structural abstraction · new executable mechanisms · grammar modification · capability expansion (tasks newly solvable that were unsolvable before, on held-out data) · cross-domain transfer · improvement of the improver · second-order improvement (improver gain beyond first-order at equal compute) · multi-generational compounding (does the second-order gain grow across generations?).

Also report whether new capabilities are genuinely new or recombinations of human-written primitives within the existing micro-IR grammar.

## 5. Analysis

- Per-seed raw outputs, published in full.
- Paired differences with 95% confidence intervals; correct for multiple comparisons (KSR-81R used Holm); pre-registered effect floor.
- Report every pre-registered contrast, including failures. Report deviations from the plan.
- You may reuse `evaluator/independent_evaluator.py`, but an implementation of your own is stronger evidence.

## 6. Independent re-implementation (strongest)

The strongest replication does not run CAIN's code at all: re-implement the method from the description in `spec/EXPERIMENT_SPEC.json`, `docs/` and the source, run it on your targets, and compare. Licence note: the frozen engine is under a non-commercial research licence (`LICENSE-CODE`); a clean re-implementation from the published description is your own work.

## 7. Report

Use [INDEPENDENT_REVIEW_TEMPLATE.md](INDEPENDENT_REVIEW_TEMPLATE.md) and [REPRODUCE_AND_REPORT.md](REPRODUCE_AND_REPORT.md). Publish where CAIN cannot edit it (your own repository, Zenodo, OSF), then link it in an issue here. CAIN records the report in the claims registry as submitted, including negative results, and never edits your files. A report counts as an **independent scientific replication** only if it is level 3, pre-registered, signed or otherwise attributable to an identifiable person, and that person is unaffiliated with FIRME AI CORPORATION.
