# Specification changelog

The specification is frozen before execution. This file records every change so a
reader can see whether anything moved after a result was observed.

## v1.0 — 2026-12-08 (pre-execution)

Initial frozen specification: seeds, arms, generations, budget, 14 primary claims,
effect floors, Holm rule, structural claims, determinism contract, tolerances,
verdict vocabulary.

## v1.0.1 — 2026-12-08 (post internal clean-room run, pre publication)

**Change:** clarified the handling of `SHUFFLED_FAILURE_MEMORY` deviations above the
stated 0.10 / 1-count tolerance. The text now states explicitly that such deviations
are reported and disclosed, but do not by themselves fail the 14 primary claims,
because no primary claim uses that arm.

**Why:** the internal clean-room run reproduced all 14 primary claims and all 15
deterministic arms exactly, and observed 6 secondary-control deviations on 2 of 40
seeds. The original text already said the arm is "not part of any primary contrast"
and that deviations are disclosed; the clarification makes the adjudication explicit
instead of implicit.

**What did not change:** seeds, arms, generations, budget, the 14 claims, direction,
effect floors, Holm threshold, confidence level, numeric tolerances, the 15-arm
determinism contract, or the verdict vocabulary. No claim was added, removed or
weakened. The raw run and evaluator output that expose the deviations are published
in `results/INTERNAL_CLEAN_ROOM_TEST.md` and linked raw artifacts.

**Disclosure:** this clarification was made after the operator saw the internal run.
A reviewer should treat the internal run as packaging evidence only, and should read
the deviations themselves. External researchers are asked to report their own
deviations, including this arm.
