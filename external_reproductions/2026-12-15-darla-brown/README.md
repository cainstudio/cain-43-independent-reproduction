# External Live Frozen-Engine Reproduction — KSR-81R (Darla Brown, 2026-12-15)

**Status line:** `AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED`

**Classification:** Class D (signed external live frozen-engine reproduction attestation verified `11/11`; raw seed bundle & logs pending Zenodo upload). **Not** a Class E independent scientific replication (`0` Class E replications to date).

---

## Summary

| Field | Value |
|---|---|
| **Researcher** | Darla Brown (Affiliation: Independent; self-declared non-affiliation in signed attestation) |
| **Experiment** | `KSR-81R` (frozen snapshot pinned at commit `a33ac0a48b125eaa810ad86d9411a6718c3bc6f0`) |
| **Execution date (UTC)** | `2026-12-15T14:53:17Z` – `2026-12-15T15:06:12Z` (`775.1 s`) |
| **Signed at (UTC)** | `2026-12-15T15:15:43Z` |
| **Zenodo record (DOI)** | [https://zenodo.org/records/25246277](https://zenodo.org/records/25246277) (`10.5281/zenodo.25246277`, CC-BY-4.0, created `2026-12-15T16:22:39Z`) |
| **Public key (Ed25519, base64)** | `dIj50sldHD+gXRtz8M6NHG3/z/Fo2ZamemELJPeYX7c=` |
| **Environment** | `Android-16-aarch64-64bit` (`aarch64`, Termux, Python `3.14.10`, 8 CPUs, 4 workers) |
| **Verdict** | `REPRODUCED` (`14/14` primary claims, `2/2` structural claims, `0` determinism mismatches over 40 seeds `1000..1039`) |
| **Disclosed secondary deviations** | `6` deviations in the hash-dependent 16th null-control arm (`within_tolerance=False`); not used in any primary claim |
| **Reported tamper suite** | `11/11` (per researcher report; 3 `os.link` calls in `evaluator/adversarial_tests.py` lines 42, 56, 111 replaced with `shutil.copy2` for Termux; frozen engine unchanged) |
| **Reported bundle SHA-256** | `101c43f071a01b60f35075b8aa920f62b825aaf77ed08adbf008341614dfb654` (`ksr81r-reproduction-darla-brown.zip`, not yet uploaded to Zenodo `25246277`) |

---

## Independent Verification Checks Performed

The verbatim files downloaded from Zenodo `25246277` are archived in this directory (`ATTESTATION.json` and `Darla_Brown_DIGEST.sha256`), along with machine-readable verification output in [`VERIFICATION_REPORT.json`](VERIFICATION_REPORT.json).

1. **Attestation signature & schema (`python3 attestation/verify_attestation.py`):** **11/11 PASS -> `VALID ATTESTATION`**.
   - Valid Ed25519 signature over canonical payload (`signed_payload_sha256: fdb73cd30f6878bb24f4a827494743debdb7c3f829af9af8c3d0fe49eea4bd85`).
   - Signing key equals declared researcher public key and is **not** in CAIN's pinned-key blocklist.
   - All 7 frozen engine file SHA-256 hashes match `spec/ENGINE_SHA256.json`.
   - `git_commit` (`a33ac0a48b125eaa810ad86d9411a6718c3bc6f0`) exists in this repository and `sealed_merkle_root` matches `data/sealed/MERKLE_ROOT.txt`.
2. **Digest-to-attestation cross-checks (`Darla_Brown_DIGEST.sha256`):**
   - `sha256(ATTESTATION.json)` (`07cf8e87db67177cca500fa2cd76fe4751c07b9ca88b317e5aea0f3356776bbc`) matches `results/ATTESTATION.json` in `Darla_Brown_DIGEST.sha256`.
   - Recomputing `dir_digest()` over the 41 `results/reproduction/*.json` hashes listed in `Darla_Brown_DIGEST.sha256` yields `ff18ed6f71a431e9b365651c3d44dad70352a31189437b93742ae6a444151fc5`, matching `evidence.results.reproduction_dir_sha256` in the signed attestation.
   - `results/EVALUATION.json` hash in `Darla_Brown_DIGEST.sha256` (`8bcee4762e8d99db158b1b8b940b945558f1052c6225ae3be3545b0a91a0a864`) matches `evidence.results.evaluation_json_sha256` in the signed attestation.

Verify locally:

```bash
python3 attestation/verify_attestation.py external_reproductions/2026-12-15-darla-brown/ATTESTATION.json
```

---

## Archival Completeness & Disclosures

- **Zenodo files pending upload:** Zenodo record `25246277` currently publishes **2 files**: `ATTESTATION.json` (3,243 bytes) and `Darla_Brown_DIGEST.sha256` (5,084 bytes). The remaining 49 bundle files hashed in `Darla_Brown_DIGEST.sha256` — `ksr81r-reproduction-darla-brown.zip`, the 40 raw `seed_*.json` files, `RUN_MANIFEST.json`, `EVALUATION.json`, `REPRODUCTION_REPORT.md`, `termux_patch.diff`, and logs (`run.log`, `evaluate.log`, `verify_frozen.log`, `adversarial.log`, `environment.txt`) — are **not yet uploaded** to Zenodo `25246277`. Full Class-D archival completeness under [`docs/SIGNED_EVIDENCE.md`](../../docs/SIGNED_EVIDENCE.md) (items 6–10) requires uploading those artifacts in a Zenodo version update so third parties can inspect raw per-seed outputs, evaluator output, and `termux_patch.diff` directly.
- **Independence declaration:** Ed25519 verification proves the attestation was signed by key `dIj50sldHD+gXRtz8M6NHG3/z/Fo2ZamemELJPeYX7c=` (not a CAIN key) and binds Darla Brown's non-affiliation statement; cryptographic verification does not itself establish independent identity vetting.
- **Scientific scope and 2026-12-15 KSR-81R correction:** Reproducing the frozen KSR-81R engine confirms that the frozen snapshot regenerates its sealed record (`14/14` preregistered contrasts) on independent hardware. It covers frozen KSR-81R only — it does **not** test the private canonical CAIN-42 engine, does **not** establish AGI, Level E, or general RSI, and is **not** a Class-E independent scientific replication. As disclosed in the [15 December 2026 KSR-81R correction](https://github.com/cainstudio/cain42-agi-rsi-superorganism-evidence-2026-12-14/blob/main/corrections-2026-12-15/README.md#3-ksr-81r), KSR-81R's P7/P8/P13 compute controls reset their library; when corrected with the library kept (KSR-143R, 40 fresh seeds, 1.001x compute), the recursive lead was `+0.0433` (95% CI `+0.0208` to `+0.0659`), below the `0.05` bar.
