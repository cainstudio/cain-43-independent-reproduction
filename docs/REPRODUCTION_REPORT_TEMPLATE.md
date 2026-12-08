# Independent reproduction report — KSR-81R

**Researcher:** <name or stable pseudonym>
**Affiliation (optional):** <...>
**Date (UTC):** <...>
**Repository commit:** <git rev-parse HEAD>
**Signed attestation:** <link / path>

## 1. Environment

| Item | Value |
|---|---|
| OS / kernel | |
| Architecture | |
| Python | |
| CPU count | |
| Container digest | |
| Frozen-artifact check | `verify_frozen.py`: _/7 |

## 2. Execution

- Command:
- Start / finish (UTC):
- Wall time:
- Workers:
- Network used during run: none / <explain>
- Deviations from the protocol:

## 3. Results

| Check | Result |
|---|---|
| Evaluator verdict | |
| Primary claims passed | _/14 |
| Structural claims passed | _/2 |
| Deterministic-arm mismatches | |
| Disclosed `SHUFFLED_FAILURE_MEMORY` deviations | |
| Sealed-statistics comparison | MATCH / DIFFER |
| Adversarial suite | _/11 |

### Failed or divergent claims

<For each: claim id, reproduced effect, sealed effect, CI, p, and your interpretation.>

## 4. Reproduction conclusion

<One of: REPRODUCED / PARTIALLY_REPRODUCED / NOT_REPRODUCED / INVALID. State exactly
what was reproduced and what was not. Do not generalise beyond the experiment.>

## 5. What this does and does not establish

- This is a live execution of the frozen KSR-81R engine: yes/no.
- This is an independent scientific replication with new evidence: no (unless you
  actually implemented a new experiment; describe it if so).
- AGI: not established.
- Level E: not established.
- General RSI: not established.
- External novelty: not assessed by this run.

## 6. Limitations and conflicts

<List packaging limits, hardware limits, interpreter differences, and any conflict of
interest. State if you are affiliated with CAIN — if so, this is not an independent
reproduction.>

## 7. Artifacts

- Raw output digest:
- Evaluator JSON digest:
- Logs:
- Signature verification output:
