# Signed evidence and the five separate classifications

**These classes are never merged, summed, or relabelled.**

| Class | Who does it | What it proves | Current count |
|---|---|---|---|
| **A. External review** | A qualified reviewer inspects specified artifacts and publishes a scoped attestation. | That the named artifacts were inspected and the scoped checks were run. | **1** (Amanda; scoped; independence unverified) |
| **B. Offline artifact verification** | An independent verifier validates published records without rerunning the experiment. | Record integrity and recomputability, not live execution. | **1 signer-reported** (0 verified independent) |
| **C. Independent statistical reanalysis** | An independent evaluator recalculates published results from frozen raw data. | That the published statistics follow from the published rows. | **1 signer-reported** (0 verified independent) |
| **D. Independent live engine reproduction** | An unaffiliated researcher executes the actual frozen engine in an independently controlled environment. | That the engine, on another machine, regenerates the result. | **0** |
| **E. Independent scientific replication** | An unaffiliated researcher independently implements or reimplements the experiment and evaluates the hypothesis with new evidence. | That the scientific claim survives a genuinely new experiment. | **0** |

A single attestation can satisfy A, B and C simultaneously if it is explicit about
each. It cannot satisfy D or E without execution and, for E, new evidence.

## Requirements for a D-class (live) reproduction

A live reproduction is counted only when all of the following exist and are
published together:

1. an identifiable researcher or a stable, independently verifiable pseudonymous
   identity;
2. a detached signature made with the researcher's own key (never CAIN's);
3. the exact experiment identifier (`KSR-81R`);
4. the frozen source hashes (`spec/ENGINE_SHA256.json`) and dataset/record hashes
   (`data/sealed/MANIFEST.sha256`, Merkle root);
5. the independent execution environment (OS, architecture, Python, container
   digest, CPU count);
6. execution logs and timestamps;
7. the raw per-seed output;
8. independent scoring (`results/EVALUATION.json` from
   `evaluator/independent_evaluator.py`);
9. a comparison against the original findings;
10. documented deviations;
11. a reproducibility conclusion using the predefined tolerances.

A failed reproduction is published exactly like a successful one. It is never
discarded, hidden, or reclassified as "invalid" merely because it failed.

## Attestation format

Schema: `attestation/SCHEMA.json`
Template: `attestation/TEMPLATE.json`
Signing tool: `attestation/make_attestation.py`
Verifier: `attestation/verify_attestation.py`

The signature is Ed25519 over the canonical JSON of the attestation **without** the
`signature` object:

```python
json.dumps(body, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
```

The verifier checks the signature, the declared researcher key, the engine hashes,
the conclusion against the evaluator verdict, and that the signing key is not one of
CAIN's known pinned keys. The blocklist is a guard against self-attestation; it is
not a proof that an unknown key is external. Independence ultimately depends on
disclosed identity, affiliation, conflict-of-interest statement, and the community's
ability to check the record.

## What an OMEGA seal means here

CAIN's OMEGA infrastructure may be used to seal the submitted record after
verification, if the researcher authorizes it. An OMEGA seal establishes:

- that a specific record existed at a specific time;
- that its bytes match a published hash/Merkle root;
- that the seal was issued by a CAIN-controlled key.

It does **not** establish:

- that the researcher is independent;
- that the statistics are correct;
- that the experiment was executed;
- scientific truth.

Do not convert "sealed" into "verified", or "verified" into "replicated".

## What CAIN will never do

- generate a signature on behalf of an external researcher;
- sign an external researcher's claims with a CAIN identity;
- count a CAIN employee, contractor, or agent as unaffiliated;
- increment a counter because an invitation was sent, a repository was downloaded,
  a verifier was run, or an internal test passed;
- replace a zero with a projected or pending count.
