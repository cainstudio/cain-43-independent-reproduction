# Provenance and IP notice

**Owner of the canonical CAIN-42/CAIN-43 engine:** FIRME AI CORPORATION.

This repository contains a **frozen snapshot** of the KSR-81R engine. Since
18 December 2026 the snapshot and everything else in this repository are licensed
under the **Apache License 2.0** (`LICENSE`). The same engine files were already public
under Apache-2.0 in `cainstudio/cain42-external-replication-kit-2026-12-14`.
CAIN's current development engine, its operator library and its private evaluator
are not in this repository and are not licensed by it.

## Licence history

- 8 Dec 2026: engine snapshot published under the non-commercial "CAIN-43 Research
  Reproduction License v1.0" (`LICENSE-CODE`); documents described as CC BY 4.0;
  the repository `LICENSE` file was Apache-2.0. These conflicted.
- 18 Dec 2026: the owner chose Apache-2.0 for everything. `LICENSE-CODE` now only
  points to `LICENSE`; its old text is in the git history (commit `c65c37a`).
- The frozen preregistered specification (`spec/EXPERIMENT_SPEC.json`, field
  `frozen_source.license`) and the sealed record keep their original wording,
  because they are hash-pinned historical documents. That wording is superseded.

## Why the source is here

CAIN's general `IP_POLICY.md` keeps `cain/ksr*` source private. That policy is the
direct cause of the standing blocker "withheld-source live engine re-executions:
0". A claim that cannot be executed by an outsider cannot be independently
reproduced, only re-read. For this experiment only, the operator has authorized a
scoped **research-reproduction exception**: the exact frozen engine snapshot is
published with pinned hashes so an unaffiliated researcher can execute the real
engine, not a description of it. (Since 18 Dec 2026 that snapshot is Apache-2.0,
which permits commercial use; the exception still does not extend to the current
development engine.)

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
