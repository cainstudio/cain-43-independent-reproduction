# Provenance and IP notice

**Owner of the canonical CAIN-42/CAIN-43 engine:** FIRME AI CORPORATION.

This repository contains a **frozen snapshot** of the KSR-81R engine, released
solely for non-commercial scientific reproduction under `LICENSE-CODE`. The
canonical engine, its operator library and its private evaluator remain private
and are not licensed by this repository.

## Why the source is here

CAIN's general `IP_POLICY.md` keeps `cain/ksr*` source private. That policy is the
direct cause of the standing blocker "withheld-source live engine re-executions:
0". A claim that cannot be executed by an outsider cannot be independently
reproduced, only re-read. For this experiment only, the operator has authorized a
scoped **research-reproduction exception**: the exact frozen engine snapshot is
published with pinned hashes so an unaffiliated researcher can execute the real
engine, not a description of it. The exception does not extend to any other
experiment, to the current development engine, or to commercial use.

## Frozen provenance

- Origin: `cainstudio/cain-42-ksr81r-autonomous-invention` (private canonical source)
- Snapshot: `cain/ksr81r/` in this repository, 2026-12-08
- Engine file hashes: `spec/ENGINE_SHA256.json`
- Sealed reference record: `data/sealed/` — complete original bundle, including the
  original `README.md` whose hash is pinned in `MANIFEST.sha256`
- Original seal: `OMEGA-000002034`, verdict `ALLOWED`

## A provenance defect found during this work

The public repository `cainstudio/cain42-ksr81r-evidence` changed its `README.md`
after sealing (commit `15ef69c`) without re-sealing the manifest. A clean clone of
that public repository therefore fails its own offline verifier:

```
[FAIL] manifest_sha256_all_match: entries=66, bad=['mismatch:README.md']
SUMMARY: 14/15 checks passed -> FAILED
```

This package avoids the defect by shipping the **sealed bytes**. The incident is
recorded in `docs/BLOCKER_MATRIX.md`. Integrity claims must be checked against the
frozen record, not against a mutable public README.

## What a hash proves

A SHA-256 manifest, Merkle root or OMEGA seal establishes that a record has not
changed relative to an anchor. It does **not** establish that the record is true,
that the statistics are correct, or that the experiment was independently
reproduced. Those require execution and independent evaluation.
