# Experimental limitations — KSR-81R

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · SECOND-ORDER RSI: NOT ESTABLISHED · MULTI-GENERATIONAL COMPOUNDING: NOT ESTABLISHED · LEVEL E: NOT ESTABLISHED**

The detailed, frozen list is [docs/KNOWN_LIMITATIONS.md](docs/KNOWN_LIMITATIONS.md) (pinned by the package manifest, so it is not edited). This page adds what was learned after it was frozen, and is the one to read first.

## Found after the freeze

1. **No second-order gain at equal compute (correction, 15 Dec 2026).** The 2x/3x-budget controls (P7, P8) and the compounding contrast (P13) used arms that reset their library every generation; they are no-inheritance controls. KSR-143R re-ran the missing control with the library kept (40 fresh seeds, 1.001x compute): +0.0433 (95% CI +0.0208 to +0.0659), below the preregistered 0.05 bar; at 1.162x compute: −0.0067 (−0.0325 to +0.0191). Verdict `NO_SECOND_ORDER_GAIN_AT_EQUAL_COMPUTE`. Reproducing KSR-81R reproduces this defect too. **The KSR-143R run code is not public yet**, so this correction cannot itself be re-run from public code. [Correction](https://github.com/cainstudio/cain42-agi-rsi-superorganism-evidence-2026-12-14/blob/df24b796fb94f6d9412a1228c287eda837c5afa8/corrections-2026-12-15/README.md#3-ksr-81r)
2. **Item 13 of the frozen list is out of date.** It says external participation is zero. Since then one signed external engine re-run was received (Darla Brown, 15 Dec 2026, non-affiliation self-declared). No independent scientific replication exists.
3. **Counters disagree in wording across files.** `spec/EXPERIMENT_SPEC.json` (frozen at publication, read by `verify_frozen.py`) says `independent_live_engine_reproductions: 0`; `STATUS.json` lists 1 signed attestation with `fully_archived_independent_live_engine_reproductions: 0` because the raw bundle is not yet on Zenodo and independence is self-declared. Both are kept; the registry in `claims/` is the current statement.

4. **Missing commit in container runs.** `results/reproduction/RUN_MANIFEST.json` records `git_commit: null` when `git` is absent (for example the slim Docker image). Record the commit yourself (`git rev-parse HEAD` on the host).

## Scope (summary of the frozen list)

- Bounded substrate: executable micro-IR ASTs over a fixed set of human-written low-level operations; not open-ended program synthesis. "Invention" means new compositions inside that grammar; the grammar itself is never modified.
- Bounded meta-space: the meta-improver tunes a seven-lever procedure; it does not rewrite its own code.
- Constructed, deterministic domains; transfer to the unseen `dynamic` domain is within this substrate only.
- A hand-designed static procedure beats the recursive one on all-task solve rate (−0.0408, CI −0.0649 to −0.0168).
- One disclosed nondeterministic arm (`SHUFFLED_FAILURE_MEMORY`, hash-dependent): 6 secondary deviations are expected on rerun; no primary claim uses it.
- Freeze-before-run ordering is operator-asserted, not externally timestamped.
- A self-consistent, re-hashed forgery would pass a record-level verifier; only a live re-run plus independent evaluation guards against that.
- The evaluator is new code by the same organisation; it is separate from the engine but not independent of CAIN.

## What a pass of this package does not mean

Not AGI. Not general RSI. Not second-order RSI. Not compounding. Not a scientific replication. A hash or seal proves integrity, never truth.
