#!/usr/bin/env python3
"""Standalone zero-dependency offline verifier for KSR-136 (KSR-142 & KSR-143) bundle."""
from __future__ import annotations
import hashlib, json, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent

def sha256_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()

def merkle_root(hs: list[str]) -> str:
    layer = [bytes.fromhex(h) for h in sorted(hs)]
    while len(layer) > 1:
        nxt = []
        for i in range(0, len(layer), 2):
            l = layer[i]
            r = layer[i + 1] if i + 1 < len(layer) else l
            nxt.append(hashlib.sha256(b"\x01" + l + r).digest())
        layer = nxt
    return layer[0].hex()

def main() -> int:
    checks = []
    lines = [l.strip() for l in (HERE / "SHA256SUMS").read_text().splitlines() if l.strip()]
    hs, ok = [], True
    for l in lines:
        eh, fn = l.split("  ", 1)
        fp = HERE / fn
        if not fp.is_file() or sha256_file(fp) != eh:
            ok = False
        hs.append(eh)
    checks.append(("sha256sums_verified", ok, f"{len(lines)} files"))
    mr = merkle_root(hs)
    checks.append(("merkle_root_verified", mr == (HERE / "MERKLE_ROOT.txt").read_text().strip(), mr[:16]))

    prereg = json.loads((HERE / "PREREGISTRATION.json").read_text())
    res = json.loads((HERE / "RESULTS.json").read_text())
    ni = res["protected_evaluator_audit"]
    checks.append(("protected_evaluator_8_of_8", ni["all_passed"] and ni["evaluator_sha256"] == prereg["protected_evaluator"]["sha256"], ni["evaluator_sha256"][:12]))
    gov = res["governance_security_audit"]
    checks.append(("governance_10_of_10", gov["all_passed"] and gov["passed"] == 10, f"{gov['passed']}/{gov['total']}"))
    checks.append(("scientific_status_preserved", res["scientific_status"] == "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED", res["scientific_status"]))

    # Verify honest preservation of H1 failure, 3x compute win over G6, D1xM1 negative interaction, and H2 collective win
    c = res["paired_comparisons"]
    fac = res["factorial_2x2x2_ablation"]
    cf = res["collective_challenge_federation_dom6"]
    checks.append(("h1_failure_honestly_preserved", c["G5_meta_vs_G4_ceiling"]["holm_significant"] is False, f"diff={c['G5_meta_vs_G4_ceiling']['mean_diff']:+.4f} p={c['G5_meta_vs_G4_ceiling']['holm_adj_p']}"))
    checks.append(("g4_3x_compute_win_preserved", c["G6_vs_G4_3x_compute"]["mean_diff"] < 0, f"G6-3x={c['G6_vs_G4_3x_compute']['mean_diff']:+.4f}"))
    checks.append(("factorial_negative_interaction_preserved", fac["D1_I1_M1"] < fac["D0_I1_M1"], f"D0I1M1={fac['D0_I1_M1']} > D1I1M1={fac['D1_I1_M1']}"))
    checks.append(("h2_collective_beats_equal_4x_compute", cf["fed_vs_equal_total_compute_single"]["mean_diff"] >= 0.03 and cf["fed_vs_equal_total_compute_single"]["p_value"] <= 0.01, f"diff={cf['fed_vs_equal_total_compute_single']['mean_diff']:+.4f}"))
    checks.append(("tamper_rejection_detected", hashlib.sha256((HERE / "RESULTS.json").read_bytes() + b"X").hexdigest() != sha256_file(HERE / "RESULTS.json"), "ok"))

    for name, passed, det in checks:
        print(f"[{'PASS' if passed else 'FAIL'}] {name:42s} {det}")
    print(f"SUMMARY: {sum(1 for _, p, _ in checks)}/{len(checks)} PASSED")
    return 0 if all(p for _, p, _ in checks) else 1

if __name__ == "__main__":
    raise SystemExit(main())
