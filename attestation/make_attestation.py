#!/usr/bin/env python3
"""Create and sign a KSR-81R reproduction attestation with YOUR OWN key.

This script is run by the external researcher. CAIN never runs it on the
researcher's behalf and never holds the researcher's private key.

Requires (only for this optional step):
    pip install "cryptography>=42"

Usage:
    # 1. Generate a key once (keep the private key offline/secure):
    python3 attestation/make_attestation.py --generate-key --key-out my-ed25519.pem
    # 2. Sign after your run:
    python3 attestation/make_attestation.py \
        --evaluation results/EVALUATION.json \
        --run-manifest results/reproduction/RUN_MANIFEST.json \
        --name "Researcher Name" --affiliation "University X" \
        --private-key my-ed25519.pem \
        --out results/ATTESTATION.json
"""
from __future__ import annotations

import argparse
import base64
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def canonical_bytes(obj: dict) -> bytes:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def dir_digest(files: list[Path], base: Path) -> str:
    rows = sorted((p.relative_to(base).as_posix(), hashlib.sha256(p.read_bytes()).hexdigest()) for p in files)
    return hashlib.sha256(canonical_bytes({"files": rows})).hexdigest()


def load_key(path: Path):
    from cryptography.hazmat.primitives import serialization
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

    data = path.read_bytes()
    if data.startswith(b"-----BEGIN"):
        return serialization.load_pem_private_key(data, password=None)
    raw = base64.b64decode(data.strip())
    if len(raw) != 32:
        raise SystemExit("raw key file must be base64 of exactly 32 bytes, or a PEM private key")
    return Ed25519PrivateKey.from_private_bytes(raw)


def b64(raw: bytes) -> str:
    return base64.b64encode(raw).decode("ascii")


def generate_key(path: Path) -> None:
    from cryptography.hazmat.primitives import serialization
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

    key = Ed25519PrivateKey.generate()
    pem = key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption(),
    )
    path.write_bytes(pem)
    path.chmod(0o600)
    pub = key.public_key().public_bytes(
        encoding=serialization.Encoding.Raw, format=serialization.PublicFormat.Raw
    )
    print(f"wrote private key to {path} (mode 0600). Back it up; do not publish it.")
    print(f"your public key (base64): {b64(pub)}")


def main() -> int:
    ap = argparse.ArgumentParser(description="Create a signed KSR-81R reproduction attestation.")
    ap.add_argument("--generate-key", action="store_true")
    ap.add_argument("--key-out", default="my-ed25519.pem")
    ap.add_argument("--evaluation", default=str(ROOT / "results" / "EVALUATION.json"))
    ap.add_argument("--run-manifest", default=str(ROOT / "results" / "reproduction" / "RUN_MANIFEST.json"))
    ap.add_argument("--reproduction-dir", default=str(ROOT / "results" / "reproduction"))
    ap.add_argument("--name", required=False)
    ap.add_argument("--affiliation", default=None)
    ap.add_argument("--contact", default=None)
    ap.add_argument("--private-key", default=None)
    ap.add_argument("--out", default=str(ROOT / "results" / "ATTESTATION.json"))
    args = ap.parse_args()

    if args.generate_key:
        generate_key(Path(args.key_out))
        return 0
    if not args.private_key or not args.name:
        ap.error("--private-key and --name are required to sign")

    from cryptography.hazmat.primitives import serialization

    key = load_key(Path(args.private_key))
    pub_raw = key.public_key().public_bytes(
        encoding=serialization.Encoding.Raw, format=serialization.PublicFormat.Raw
    )

    ev = json.loads(Path(args.evaluation).read_text())
    man_path = Path(args.run_manifest).resolve()
    man = json.loads(man_path.read_text())
    repro_dir = Path(args.reproduction_dir).resolve()

    claims = ev.get("claim_results", [])
    structs = ev.get("structural_claims", [])
    det = ev.get("determinism") or {}
    repro_files = sorted(repro_dir.glob("seed_*.json")) + [man_path]

    attestation = {
        "schema": "cain43.reproduction_attestation.v1",
        "experiment_id": "KSR-81R",
        "researcher": {
            "name_or_pseudonym": args.name,
            "affiliation": args.affiliation,
            "contact": args.contact,
            "public_key_ed25519_b64": b64(pub_raw),
            "independence_declaration": (
                "I am not an employee, contractor, officer or agent of FIRME AI CORPORATION or CAIN, "
                "and I have no undisclosed conflict of interest. I executed the frozen engine myself "
                "in an environment I controlled."
            ),
        },
        "evidence": {
            "repository_url": "https://github.com/cainstudio/cain-43-independent-reproduction",
            "git_commit": man.get("git_commit") or "",
            "engine_sha256": man.get("engine_sha256", {}),
            "sealed_merkle_root": "b1b436f131f69e78fafd4a556874eaa44e98ef1324db8d9b88436e6a8dcde0c5",
            "environment": {
                "os": man.get("platform", ""),
                "arch": man.get("machine", ""),
                "python": man.get("python", ""),
                "cpu_count": man.get("cpu_count"),
                "container_digest": None,
            },
            "execution": {
                "started_utc": man.get("started_utc", ""),
                "finished_utc": man.get("finished_utc", ""),
                "command": man.get("command", ""),
                "wall_s": man.get("wall_s_total"),
            },
            "results": {
                "reproduction_dir_sha256": dir_digest(repro_files, repro_dir.parent),
                "evaluation_json_sha256": hashlib.sha256(Path(args.evaluation).read_bytes()).hexdigest(),
                "evaluation_verdict": ev.get("verdict"),
                "primary_claims_passed": sum(1 for c in claims if c.get("pass")),
                "primary_claims_total": len(claims),
                "structural_claims_passed": sum(1 for c in structs if c.get("pass")),
                "determinism_mismatches": det.get("n_mismatches", -1),
                "disclosed_secondary_deviations": (det.get("disclosed_secondary_control") or {}).get("n_deviations", -1),
                "secondary_control_within_tolerance": bool((det.get("disclosed_secondary_control") or {}).get("within_stated_tolerance")),
            },
        },
        "deviations": [],
        "conclusion": ev.get("verdict"),
        "limitations": [
            "This attestation covers the frozen KSR-81R engine only.",
            "It does not establish AGI, Level E, open-ended synthesis, or general recursive self-improvement.",
            "A hash or seal proves integrity, not scientific truth.",
            "The reproduction compares against the sealed record; it is not a new scientific replication.",
        ],
    }

    signed_payload = canonical_bytes(attestation)
    signature = key.sign(signed_payload)
    attestation["signature"] = {
        "algorithm": "Ed25519",
        "public_key_b64": b64(pub_raw),
        "signature_b64": b64(signature),
        "signed_payload_sha256": hashlib.sha256(signed_payload).hexdigest(),
        "signed_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(attestation, indent=2) + "\n")
    print(f"wrote signed attestation to {out}")
    print(f"public key: {b64(pub_raw)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
