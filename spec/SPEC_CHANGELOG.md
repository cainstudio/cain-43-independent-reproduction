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

## 2026-12-18 (afternoon): anchored quick check, run provenance, tamper matrix

No change to the frozen engine, the sealed record, the evaluator or any result.

- Defect found by re-testing on fresh clones of `c3337e1`: editing `STATUS.json` **and** its line in `spec/PACKAGE_MANIFEST.sha256` passed the quick check (7/7), and so did a clone on a different commit. The manifest only checked the package against itself.
- `tools/verify_quick.py` step 8 `source_anchor`: fails if the git working tree differs from HEAD; with `--expect-commit` / `--expect-manifest` (values taken from outside the package) fails unless HEAD and the manifest hash match. Without them the result is printed as UNANCHORED. The unlisted-file check now also covers committed evidence under `results/` (only gitignored run outputs are skipped). Self-tamper adds a status-file edit and a coordinated status+manifest edit.
- `tools/tamper_matrix.py`: 10 damaged git clones plus a clean control; each damaged clone must be rejected by the step meant to catch it.
- `tools/write_provenance.py`, called by `VERIFY_FULL.sh` on exit (pass or fail): `results/RUN_PROVENANCE.json` with repository URL, commit, source and verifier hashes, OS, Python, hardware, seeds/config, timestamps, runtime, output SHA-256 manifest, verdict and exit status. Earlier run manifests have `git_commit: null` because the engine ran without `.git`; they are left unchanged.
- Previous manifest kept unchanged as `spec/PACKAGE_MANIFEST_2026-12-18_c3337e1.sha256`.
