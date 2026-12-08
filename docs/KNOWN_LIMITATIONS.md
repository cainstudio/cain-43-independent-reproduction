# Known limitations

These limits are part of the result. They are not disclaimers added after the fact.

## Scientific scope

1. **Bounded substrate.** Primitives are executable micro-IR ASTs in a finite
   structured space (`SEQ_SCAN`, `FIXPOINT_ITER`, `WINDOW_REDUCE`, `TWO_STAGE_COMP`
   plus low-level ALU/branch steps). This is not unrestricted Python synthesis.
2. **Bounded meta-space.** The meta-improver searches a structured seven-lever
   procedure space. It does not rewrite an interpreter or invent arbitrary algorithms.
3. **Static expert parity, not superiority.** `FULL_RECURSIVE_META` roughly matches a
   strong hand-designed static control. The sealed secondary result is negative:
   `-0.0408` all-task solve rate versus `HUMAN_DESIGNED_META`,
   95% CI `[-0.0649, -0.0168]`.
4. **Constructed domains.** The four domains are deterministic and constructed, not
   naturally occurring workloads. Transfer to the unseen `dynamic` domain is real
   within this substrate but is not evidence of general transfer.
5. **Secondary failure-memory null.** The tabular failure-memory lookup shows little
   incremental benefit once probes and fail-fast screening are active.
6. **No external novelty judgment.** Primitive novelty is exact relative to `V0` and
   `Cl_2(V0)` but was not judged by an external blinded panel.

## Reproduction limits

7. **One disclosed nondeterministic arm.** `SHUFFLED_FAILURE_MEMORY` uses Python's
   randomised string hash. Its `eval_ops_total` will not match the sealed run unless
   the hash seed matches. The runner pins `PYTHONHASHSEED=0` for stability, but the
   original sealed run used a different seed. No primary contrast uses this arm's cost.
8. **Interpreter drift.** The sealed run used CPython 3.14 on the CAIN host. The
   package requires Python 3.10+. Determinism is checked on 15 arms, but a future
   interpreter could change floating-point or hash behaviour. Record your version.
9. **Hardware nondeterminism is not expected but not exhaustively ruled out.** The
   engine uses no threads inside a seed and no native extensions. Wall time varies;
   science fields should not.
10. **Preregistration provenance.** The ordering of the original freeze and run is
    operator-asserted. Review-time artifacts and pinned keys have RFC 3161 anchors,
    but the historical run does not. A researcher can timestamp this package on clone,
    which does not retroactively fix the original ordering.
11. **Record-level forgery.** A fully self-consistent, re-hashed forgery can pass a
    record-level verifier. Live execution plus independent evaluation is the
    mitigation; hashes alone are not truth.
12. **Evaluator is new code.** It is independent of the vendor scorer, but it is still
    code with possible bugs. The adversarial suite and published formulas let others
    audit it. If you find an evaluator bug, publish it; do not patch silently.
13. **External participation is zero.** This package cannot create an unaffiliated
    researcher. Until one accepts and executes, the live count stays zero.

## What this package does not claim

- AGI: not established.
- Level E: not established.
- General recursive self-improvement: not established.
- That a rerun is a scientific replication.
- That a hash, Merkle root or OMEGA seal proves scientific truth.
