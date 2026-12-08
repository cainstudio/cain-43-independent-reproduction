# External researcher workflow

This is the complete route from clone to published evidence. Nothing here requires
contact with CAIN, private credentials, or a CAIN-controlled service.

## 1. Clone and pin

```bash
git clone https://github.com/cainstudio/cain-43-independent-reproduction
cd cain-43-independent-reproduction
git rev-parse HEAD | tee results/GIT_COMMIT.txt
```

Use a clean directory. If you already have a copy, do not pull mid-run; record the
commit you actually used.

## 2. Verify the frozen artifacts

```bash
python3 evaluator/verify_frozen.py | tee results/verify_frozen.log
```

Require `10/10 checks passed`. If not, stop and publish the failure.

## 3. Set up the environment

Choose one:

- `docs/INSTALL_LINUX_X86_64.md`
- `docs/INSTALL_ARM64.md`
- `docs/INSTALL_TERMUX.md`
- `docs/INSTALL_CONTAINER.md`

Record OS, architecture, Python version, CPU count, and container digest. The
experiment is offline; if your setup tries to reach the network, something is wrong.

## 4. Execute

```bash
python3 engine/run_frozen.py --workers 4 --out results/reproduction \
  2>&1 | tee results/run.log
```

Do not change seeds, arms, generations, budget, or hash seed. If you need to use one
worker, that is a resource choice, not a protocol change; record it.

## 5. Evaluate independently

```bash
python3 evaluator/independent_evaluator.py \
  --reproduction results/reproduction \
  --out results/EVALUATION.json 2>&1 | tee results/evaluate.log
```

The evaluator recomputes every statistic from your rows. It does not call the CAIN
engine, scorer, or verifier.

## 6. Self-check the evaluator

```bash
python3 evaluator/adversarial_tests.py | tee results/adversarial.log
```

Require `11/11`. This checks the evaluator, not your scientific result.

## 7. Compare and explain

Read `results/EVALUATION.json`. In your own words, state:

- the verdict (`REPRODUCED`, `PARTIALLY_REPRODUCED`, `NOT_REPRODUCED`, or `INVALID`);
- every failed claim, if any;
- every deviation from the protocol and why;
- whether a rerun reproduces the same failure;
- what you believe the result means, and what it does not mean.

## 8. Publish the artifacts

Publish, under your own control (your repository, Zenodo, OSF, an institutional
archive, or a public gist):

- `results/reproduction/` (40 seed files + `RUN_MANIFEST.json`);
- `results/EVALUATION.json`;
- `results/run.log`, `results/evaluate.log`, `results/verify_frozen.log`,
  `results/adversarial.log`;
- environment record;
- your signed `ATTESTATION.json`;
- a short `REPRODUCTION_REPORT.md` using
  `docs/REPRODUCTION_REPORT_TEMPLATE.md`.

Compute a directory digest before publishing so others can check the bytes.

## 9. Sign with your own key

```bash
python3 -m pip install "cryptography>=42"
python3 attestation/make_attestation.py --generate-key --key-out my-ed25519.pem
python3 attestation/make_attestation.py \
  --evaluation results/EVALUATION.json \
  --run-manifest results/reproduction/RUN_MANIFEST.json \
  --name "Your Name" --affiliation "Your Institution" \
  --private-key my-ed25519.pem \
  --out results/ATTESTATION.json
python3 attestation/verify_attestation.py results/ATTESTATION.json
```

Never publish `my-ed25519.pem`. Publish only the public key and signed attestation.

## 10. Notify CAIN and the community

Open an issue or discussion in the reproduction repository with a link to your
published artifacts. CAIN will verify the signature and the engine hashes, and will
record the result — positive or negative — in the external review ledger.

If you find a packaging defect, open an issue with the exact command, hash, and
error. Do not patch the frozen engine to make a result pass; publish the defect.

## What counts as what

| You did | Class |
|---|---|
| Read the evidence and signed a scoped review | A |
| Ran `verify_frozen.py` / offline verifiers | B |
| Recomputed statistics from the published raw rows | C |
| Ran the frozen engine and published raw output + signed attestation | D |
| Independently implemented the experiment and generated new evidence | E |

A repository download is not a reproduction. An invitation is not a reproduction.
An internal CAIN run is not independent. A green verifier is not a live run.
