#!/usr/bin/env python3
"""CAIN-42 60-Second Zero-Dependency Clean-Room External Verifier (FIRME AI CORPORATION).

Downloads the live sealed EXTBENCH-RSI-1 bundle (OMEGA-000002138) from clawx.click/evidence/
into an isolated temporary directory, executes the bundle's standalone zero-import verifier,
checks the OMEGA publication seal binding, and prints a copy-pasteable verification receipt
for independent third-party review submission.

Requires ONLY Python 3.10+ standard library (zero CAIN imports, zero pip packages).
"""
from __future__ import annotations
import datetime as dt
import hashlib
import json
import platform
import subprocess
import sys
import tempfile
import urllib.request
from pathlib import Path

BASE = "https://clawx.click/evidence/extbench-rsi-1-canonical-ml-2026-12-09"
SEAL_URL = "https://clawx.click/evidence/omega-publication-seals/seals/extbench-rsi-1-canonical-ml-2026-12-09.json"
FILES = [
    "PREREGISTRATION.json",
    "RESULTS.json",
    "RAW_TRIALS.jsonl",
    "MCPGATE_RECEIPTS.jsonl",
    "ADVERSARIAL_PROBES.json",
    "REPORT.md",
    "MANIFEST.json",
    "MERKLE_ROOT.txt",
    "verify_extbench_rsi1_offline.py",
]


def fetch(url: str, dest: Path) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "CAIN42-External-Verifier/1.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        data = r.read()
    dest.write_bytes(data)
    return data


def main() -> int:
    with tempfile.TemporaryDirectory(prefix="cain42_ext_verify_") as td:
        tdir = Path(td)
        for name in FILES:
            fetch(f"{BASE}/{name}", tdir / name)
        seal_bytes = fetch(SEAL_URL, tdir / "OMEGA_SEAL.json")
        seal = json.loads(seal_bytes.decode("utf-8"))
        merkle = (tdir / "MERKLE_ROOT.txt").read_text(encoding="utf-8").strip()

        r = subprocess.run(
            [sys.executable, "-I", str(tdir / "verify_extbench_rsi1_offline.py"), str(tdir)],
            capture_output=True,
            text=True,
        )
        print(r.stdout.strip())
        if r.stderr.strip():
            print(r.stderr.strip(), file=sys.stderr)

        seal_path = seal.get("action", {}).get("path", "")
        seal_ok = (
            seal.get("verdict") == "ALLOWED"
            and seal.get("seal_label") == "OMEGA-000002138"
            and merkle in seal_path
        )
        print(f"[{'PASS' if seal_ok else 'FAIL'}] omega_seal_binding:{seal.get('seal_label')} verdict={seal.get('verdict')}")

        receipt = {
            "verified_at_utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "bundle": "extbench-rsi-1-canonical-ml-2026-12-09",
            "omega_seal": seal.get("seal_label"),
            "merkle_root": merkle,
            "verifier_exit_code": r.returncode,
            "seal_binding_ok": seal_ok,
            "python_version": platform.python_version(),
            "platform": platform.platform(),
            "status_reminder": "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED",
        }
        receipt["receipt_sha256"] = hashlib.sha256(
            json.dumps(receipt, sort_keys=True, separators=(",", ":")).encode("utf-8")
        ).hexdigest()
        print("\n=== COPY-PASTEABLE EXTERNAL VERIFICATION RECEIPT ===")
        print(json.dumps(receipt, indent=2))
        return 0 if (r.returncode == 0 and seal_ok) else 1


if __name__ == "__main__":
    raise SystemExit(main())
