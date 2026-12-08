#!/usr/bin/env python3
"""Frozen-artifact verifier for the CAIN-43 / KSR-81R reproduction package.

No CAIN engine import. No network. Python 3.10+ standard library only.

It verifies:
  1. every shipped engine file against spec/ENGINE_SHA256.json;
  2. every sealed reference file against the original MANIFEST.sha256;
  3. the original binary Merkle root over those manifest lines;
  4. the preregistration SHA-256 lock;
  5. that the sealed raw record contains exactly 40 seeds, 1000..1039;
  6. that the evaluator source does not import the engine or vendor verifier;
  7. that the public counters in the spec are not inflated.

A PASS proves artifact integrity relative to the published hashes. It does not
prove scientific truth, and it is not a reproduction.
"""
from __future__ import annotations

import ast
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SEALED = ROOT / "data" / "sealed"
STATUS_LINE = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def merkle_root_hex(leaves_hex: list[str]) -> str:
    if not leaves_hex:
        return hashlib.sha256(b"").hexdigest()
    layer = [bytes.fromhex(h) for h in leaves_hex]
    while len(layer) > 1:
        nxt = []
        for i in range(0, len(layer), 2):
            left = layer[i]
            right = layer[i + 1] if i + 1 < len(layer) else left
            nxt.append(hashlib.sha256(b"\x01" + left + right).digest())
        layer = nxt
    return layer[0].hex()


class Checks:
    def __init__(self) -> None:
        self.rows: list[dict] = []

    def rec(self, name: str, ok: bool, detail: str = "") -> None:
        self.rows.append({"check": name, "pass": bool(ok), "detail": detail})

    @property
    def ok(self) -> bool:
        return all(r["pass"] for r in self.rows)


def check_engine(checks: Checks) -> None:
    expected_path = ROOT / "spec" / "ENGINE_SHA256.json"
    if not expected_path.is_file():
        checks.rec("engine_hash_manifest_present", False, "spec/ENGINE_SHA256.json missing")
        return
    expected = json.loads(expected_path.read_text())
    bad = []
    for rel, want in sorted(expected.items()):
        p = ROOT / rel
        if not p.is_file():
            bad.append(f"missing:{rel}")
            continue
        got = sha256_file(p)
        if got != want:
            bad.append(f"mismatch:{rel}")
    checks.rec("engine_hashes_match", not bad, f"files={len(expected)} bad={bad}")


def check_sealed_bundle(checks: Checks) -> None:
    required = ["MANIFEST.sha256", "MERKLE_ROOT.txt", "KSR81R_PREREGISTRATION.json",
                "prereg_sha256.txt", "KSR81R_STATISTICS.json", "KSR81R_FINAL_REPORT.json"]
    missing = [f for f in required if not (SEALED / f).is_file()]
    checks.rec("sealed_required_files", not missing, f"missing={missing}")
    if missing:
        return

    lines = [ln.strip() for ln in (SEALED / "MANIFEST.sha256").read_text().splitlines() if ln.strip()]
    bad, leaves = [], []
    for line in lines:
        exp, rel = line.split("  ", 1)
        p = SEALED / rel
        if not p.is_file():
            bad.append(f"missing:{rel}")
            continue
        got = sha256_file(p)
        if got != exp:
            bad.append(f"mismatch:{rel}")
        leaves.append(hashlib.sha256(f"{exp}  {rel}".encode()).hexdigest())
    checks.rec("sealed_manifest_all_match", not bad and len(lines) >= 60,
               f"entries={len(lines)} bad={bad[:8]}")

    merkle = merkle_root_hex(leaves)
    want = (SEALED / "MERKLE_ROOT.txt").read_text().strip()
    checks.rec("sealed_merkle_root", merkle == want, f"got={merkle[:16]} expected={want[:16]}")

    prereg = (SEALED / "KSR81R_PREREGISTRATION.json").read_bytes()
    want_pre = (SEALED / "prereg_sha256.txt").read_text().strip()
    checks.rec("prereg_lock", hashlib.sha256(prereg).hexdigest() == want_pre,
               f"sha256={hashlib.sha256(prereg).hexdigest()[:16]}")


def check_raw_record(checks: Checks) -> None:
    raw = SEALED / "KSR81R_RAW_RESULTS"
    files = sorted(raw.glob("seed_*.json"))
    seeds = []
    for p in files:
        try:
            seeds.append(int(json.loads(p.read_text())["seed"]))
        except Exception:  # noqa: BLE001
            seeds.append(-1)
    checks.rec("raw_seed_files_40", len(files) == 40, f"found={len(files)}")
    checks.rec("raw_seed_ids_exact", sorted(seeds) == list(range(1000, 1040)),
               f"n={len(set(seeds))} min={min(seeds) if seeds else None} max={max(seeds) if seeds else None}")


def check_evaluator_isolation(checks: Checks) -> None:
    targets = list((ROOT / "evaluator").glob("*.py"))
    banned_modules = {"cain", "engine", "verify_ksr81r_offline"}
    offenders = []
    for path in targets:
        try:
            tree = ast.parse(path.read_text())
        except SyntaxError as exc:
            offenders.append(f"{path.name}: syntax error {exc}")
            continue
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    root = alias.name.split(".")[0]
                    if root in banned_modules:
                        offenders.append(f"{path.name}: import {alias.name}")
            elif isinstance(node, ast.ImportFrom):
                root = (node.module or "").split(".")[0]
                if root in banned_modules:
                    offenders.append(f"{path.name}: from {node.module} import ...")
    checks.rec("evaluator_does_not_import_engine", not offenders,
               f"files={len(targets)} offenders={offenders}")


def check_counters(checks: Checks) -> None:
    spec = json.loads((ROOT / "spec" / "EXPERIMENT_SPEC.json").read_text())
    c = spec["status_counters_at_publication"]
    ok = (c["external_review_attestations"] == 1
          and c["independent_live_engine_reproductions"] == 0
          and c["independent_scientific_replications"] == 0)
    checks.rec("public_counters_not_inflated", ok, json.dumps(c, sort_keys=True))


def check_status_line(checks: Checks) -> None:
    found = STATUS_LINE in (ROOT / "README.md").read_text()
    checks.rec("status_line_present", found, STATUS_LINE)


def main() -> int:
    checks = Checks()
    check_engine(checks)
    check_sealed_bundle(checks)
    check_raw_record(checks)
    check_evaluator_isolation(checks)
    check_counters(checks)
    check_status_line(checks)

    for row in checks.rows:
        print(f"[{'PASS' if row['pass'] else 'FAIL'}] {row['check']}: {row['detail']}")
    passed = sum(1 for r in checks.rows if r["pass"])
    print(f"\nSUMMARY: {passed}/{len(checks.rows)} checks passed -> "
          f"{'FROZEN ARTIFACTS VERIFIED' if checks.ok else 'VERIFICATION FAILED'}")
    return 0 if checks.ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
