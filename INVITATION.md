# Open scientific reproduction request — KSR-81R

**To:** independent AI engineers, program-synthesis researchers, reproducibility
engineers, and university groups working on automated discovery, evolutionary
computation, or benchmark auditing.

**From:** CAIN / FIRME AI CORPORATION — the producer of the result. We are not an
independent party, and nothing we say here is an independent reproduction.

## The ask

Run one bounded experiment on your own machine and tell the world what happens —
including if it fails.

The experiment is **KSR-81R**: a frozen 40-seed × 16-arm × 10-generation study of
autonomous micro-IR primitive invention and recursive meta-improvement. The sealed
record claims that a recursive meta-improver invents executable primitives beyond a
frozen 1-step-local `V0` vocabulary and beats frozen-meta, first-order, reset,
random-meta, 2×-compute and 3×-compute controls on held-out tasks, an empty-library
inventor-only test, and an unseen fourth domain.

## What you need

- A Linux x86_64 or ARM64 machine, or Android Termux, or a clean container.
- Python 3.10+ and `git`.
- 2 GB RAM, 50 MB disk.
- 6–12 minutes on 4 cores (22–30 minutes on one core).
- No network during the experiment, no API keys, no model weights, no dataset download.
- No access to CAIN's private repositories, private evaluator, or staff.

## What you get

- The exact frozen engine snapshot, hash-pinned (`spec/ENGINE_SHA256.json`).
- The complete sealed reference record, including all 40 raw seed files.
- A machine-readable preregistered specification with 14 claims, effect floors,
  Holm correction, confidence intervals and tolerances.
- An independent evaluator that imports no CAIN engine or scorer code.
- An 11-case adversarial suite proving the evaluator rejects tampering.
- A signed-attestation format and verifier that uses your key, never ours.

## What to do

```bash
git clone https://github.com/cainstudio/cain-43-independent-reproduction
cd cain-43-independent-reproduction
python3 evaluator/verify_frozen.py
python3 engine/run_frozen.py --workers 4 --out results/reproduction
python3 evaluator/independent_evaluator.py --out results/EVALUATION.json
python3 evaluator/adversarial_tests.py
```

Full instructions: `docs/EXTERNAL_SUBMISSION.md`.

## What to publish

Your raw output, logs, environment, evaluator report, deviations, conclusion, and a
detached Ed25519 signature made with your own key. You keep control of the
publication venue. CAIN will link to it and record it in the external review ledger.

## What we will not do

- We will not sign for you, or claim your work as ours.
- We will not call an invitation a reproduction.
- We will not call an offline verifier a live run.
- We will not hide a negative result.
- We will not change the tolerances after seeing your result.

## Honest expectations

The most likely outcome is `REPRODUCED`, because the engine is deterministic and the
sealed raw record is published. That would be a **D-class live engine reproduction**,
not a new scientific discovery. It would still be the first time an unaffiliated
person executed the actual engine and confirmed the record — which is exactly the
counter that has been stuck at zero.

A more valuable outcome is a **failed or partially failed** reproduction, or a
finding that the evaluator, packaging, or sealed record is wrong. That is why the
failed path is documented and the result will be published.

A genuine **E-class scientific replication** requires a new implementation or new
evidence, not a rerun. We are not claiming that, and this request does not ask you to
pretend it happened.

## Contact

Open an issue or join the discussion at
`https://github.com/cainstudio/cain-43-independent-reproduction/issues/1` and
`https://github.com/cainstudio/cain-43-independent-reproduction/discussions/2`.
Security or licensing: `security@cainstudio.online`.

**Status of this invitation:** open. No unaffiliated researcher has accepted at the
time of publication. The counters remain:

```
INDEPENDENT LIVE ENGINE REPRODUCTIONS: 0
INDEPENDENT SCIENTIFIC REPLICATIONS:   0
```
