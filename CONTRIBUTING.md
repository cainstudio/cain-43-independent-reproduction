# Contributing

The most valuable contribution is an **independent execution**, not a code change.

## Before you change anything

- Do not modify `cain/ksr81r/`, `data/sealed/`, or `spec/ENGINE_SHA256.json`.
- If you find a bug, open an issue with the exact command, commit, hashes and error.
- Do not patch the frozen engine to make a result pass. Publish the failure.

## Reproduction contributions

Follow `docs/EXTERNAL_SUBMISSION.md`. Publish raw output, logs, environment,
evaluator report, deviations, conclusion and your signed attestation.

## Evaluator contributions

The evaluator is intentionally independent of the vendor scorer. Changes must:

- keep it free of `cain`, `engine` and vendor-verifier imports;
- add or update an adversarial case for any new check;
- keep the 40-seed verdict deterministic;
- not weaken tolerances after a result is known.

## Packaging contributions

- Keep the package standard-library only for the experiment path.
- Keep `verify_frozen.py` green.
- Add install notes for any platform you test.
- Never replace a zero counter with a projected value.

## Code of conduct

Be accurate, specific and civil. Negative results are welcome and will be published.
