# Independent review report — template

Copy this file, fill it in, publish it where CAIN cannot edit it, and link it in an issue. Leave nothing blank: write "not done" or "not applicable".

## 1. Reviewer

- Name or handle:
- Declared affiliation:
- Any relation to FIRME AI CORPORATION or its staff (employment, payment, contract, family, shared accounts or devices): 
- Paid for this review? By whom?
- Public key or other way to verify authorship (optional):

## 2. What was checked

- Level reached (1 integrity check / 2 engine reproduction / 3 scientific replication — see `INDEPENDENT_REPLICATION_PROTOCOL.md`):
- Repository URL and exact commit (`git rev-parse HEAD`):
- Pre-registration link and timestamp (level 3):

## 3. Environment

- OS, architecture, CPU count, RAM:
- Python version and implementation:
- Container image digest (if used):
- Network available during the run? (should be no)
- Workers:

## 4. Commands executed (verbatim, in order)

```
```

## 5. Independent targets (level 3)

- Who chose the targets, and from where:
- Held-out / sealed split: hash published at (time), content revealed at (time):
- Controls run (frozen, first-order, library-kept equal compute, random edit, extra search, human design):

## 6. Results

- Quick check last line and exit code:
- Full run: verdict, primary x/14, structural x/2, deterministic mismatches, secondary deviations, wall time:
- Level 3 contrasts with estimates, 95% CIs, corrections, and pass/fail against your pre-registered floor:
- Link to raw outputs (seed files, logs, EVALUATION.json):
- SHA-256 of your published bundle:

## 7. Deviations and failures

- Deviations from the documented procedure (patches, changed parameters) and why:
- Anything that failed, crashed or differed:

## 8. Conclusions

- What you can now say, in one or two sentences, and what you cannot:
- Does this support, contradict or not bear on: first-order improvement / second-order improvement at equal compute / compounding?

## 9. Signature or attestation

- Signed attestation file (optional, `attestation/make_attestation.py`, your own key):
- Date (UTC):
