# Engine audit and clean-room build, 18 Dec 2026 — INTERNAL

Written by a CAIN team agent session. **Internal, not independent.** Copied unchanged from the audit's working folder; `SHA256SUMS.txt` lists the original files; its paths start with `report/`, so check from the parent folder of a copy named `report`, or strip that prefix first.

- [OPEN_SOURCE_ENGINE_AUDIT.md](OPEN_SOURCE_ENGINE_AUDIT.md): which engine is public, source-to-preregistration hash identity, licence conflict, clean-room build (Docker, `--network none`), full run `REPRODUCED` in 14 min 01 s on 2 vCPU, tamper tests, source-to-evidence traceability, what remains private.
- `cleanroom_logs/`: the exact Dockerfile, runner script, logs, `RUN_MANIFEST.json`, `EVALUATION.json` and per-file SHA-256 of the 40 raw seed outputs.

Findings from this audit that were acted on in the same change: `VERIFY_QUICK.sh` runs both integrity checks and fails on unlisted files; the web-based `verify_cain42_external.py` is labelled as a check of a different study.
