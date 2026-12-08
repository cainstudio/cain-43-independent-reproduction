#!/usr/bin/env python3
"""Verify a researcher-signed KSR-81R reproduction attestation.

Checks, without trusting any CAIN signature:
  1. the Ed25519 signature over the canonical attestation payload;
  2. that signature.public_key_b64 == researcher.public_key_ed25519_b64;
  3. that the signing key is not one of CAIN's known pinned keys;
  4. that the declared engine hashes match this repository's frozen engine;
  5. that the conclusion equals the evaluator verdict;
  6. that a REPRODUCED conclusion reports 14/14 primary claims and 0 determinism mismatches.

Requires: pip install "cryptography>=42"
Usage: python3 attestation/verify_attestation.py results/ATTESTATION.json
"""
from __future__ import annotations

import argparse
import base64
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CAIN_BLOCKLIST = {
    "70nbNHoJwhWrpFSqivAjaPwZypXtMNR6Wu1/1PnQOy4=",
    "tOh40wrQGGYpF9XrO+Uk0cTj8od4HRyGtGZcEIZwTv8=",
    "pmnOnd2Ea1+vWtXpAbzjIYFwU4bWPHWgj92Af4UVsPQ=",
    "mXfYrdbNbAVvnP3fZ2mTP5BTsgU3vxagch3ba6Lc5rU=",
}


def canonical_bytes(obj: dict) -> bytes:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def verify(path: Path) -> tuple[bool, list[dict]]:
    rows: list[dict] = []

    def rec(name: str, ok: bool, detail: str = "") -> None:
        rows.append({"check": name, "pass": bool(ok), "detail": detail})

    from cryptography.exceptions import InvalidSignature
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

    att = json.loads(path.read_text())
    rec("schema", att.get("schema") == "cain43.reproduction_attestation.v1", str(att.get("schema")))
    rec("experiment_id", att.get("experiment_id") == "KSR-81R", str(att.get("experiment_id")))

    sig = att.get("signature") or {}
    body = {k: v for k, v in att.items() if k != "signature"}
    payload = canonical_bytes(body)
    rec("signed_payload_sha256",
        sig.get("signed_payload_sha256") == hashlib.sha256(payload).hexdigest(),
        "payload hash matches" if sig.get("signed_payload_sha256") else "missing")

    pub_b64 = sig.get("public_key_b64", "")
    rec("public_key_matches_researcher",
        pub_b64 == (att.get("researcher") or {}).get("public_key_ed25519_b64"),
        "signature key equals declared researcher key")
    rec("not_cain_own_key", pub_b64 not in CAIN_BLOCKLIST,
        "signing key is not a known CAIN pinned key" if pub_b64 not in CAIN_BLOCKLIST else "CAIN key used")

    try:
        pub = Ed25519PublicKey.from_public_bytes(base64.b64decode(pub_b64))
        pub.verify(base64.b64decode(sig.get("signature_b64", "")), payload)
        rec("ed25519_signature", True, "valid")
    except InvalidSignature:
        rec("ed25519_signature", False, "invalid signature")
    except Exception as exc:  # noqa: BLE001
        rec("ed25519_signature", False, f"{type(exc).__name__}: {exc}")

    expected = json.loads((ROOT / "spec" / "ENGINE_SHA256.json").read_text())
    declared = (att.get("evidence") or {}).get("engine_sha256") or {}
    bad = [k for k, v in expected.items() if declared.get(k) != v]
    rec("engine_hashes_match_frozen_snapshot", not bad, f"mismatched={bad}")

    verdict = ((att.get("evidence") or {}).get("results") or {}).get("evaluation_verdict")
    conclusion = att.get("conclusion")
    rec("conclusion_equals_evaluator_verdict", verdict == conclusion, f"verdict={verdict} conclusion={conclusion}")

    results = (att.get("evidence") or {}).get("results") or {}
    if conclusion == "REPRODUCED":
        ok = (results.get("primary_claims_passed") == 14
              and results.get("primary_claims_total") == 14
              and results.get("determinism_mismatches") == 0)
        rec("reproduced_claim_consistency", ok,
            f"{results.get('primary_claims_passed')}/{results.get('primary_claims_total')} claims, "
            f"{results.get('determinism_mismatches')} deterministic mismatches")
        ndev = results.get("disclosed_secondary_deviations")
        rec("secondary_control_disclosed", isinstance(ndev, int) and ndev >= 0,
            f"disclosed_secondary_deviations={ndev}, "
            f"within_tolerance={results.get('secondary_control_within_tolerance')}")
    else:
        rec("failed_or_partial_result_preserved", True,
            "non-REPRODUCED conclusions are valid and must be published")

    decl = (att.get("researcher") or {}).get("independence_declaration", "")
    rec("independence_declaration_present", len(decl) >= 40, f"{len(decl)} chars")

    return all(r["pass"] for r in rows), rows


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("attestation")
    args = ap.parse_args()
    ok, rows = verify(Path(args.attestation))
    for r in rows:
        print(f"[{'PASS' if r['pass'] else 'FAIL'}] {r['check']}: {r['detail']}")
    print(f"\nSUMMARY: {sum(1 for r in rows if r['pass'])}/{len(rows)} -> "
          f"{'VALID ATTESTATION' if ok else 'INVALID ATTESTATION'}")
    print("Note: a valid signature proves who signed this record. It does not prove the "
          "scientific claim by itself; read the raw output, evaluator report and deviations.")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
