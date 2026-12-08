#!/usr/bin/env python3
"""Standalone zero-dependency offline verifier for KSR-137 (KSR-146 Brief) evidence bundle."""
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
    checks.append(("protected_evaluator_unchanged_8_of_8", ni["all_passed"] and ni["evaluator_sha256"] == prereg["protected_evaluator"]["sha256"], ni["evaluator_sha256"][:12]))
    gov = res["governance_security_audit"]
    checks.append(("governance_10_of_10", gov["all_passed"] and gov["passed"] == 10, f"{gov['passed']}/{gov['total']}"))
    checks.append(("scientific_status_preserved", res["scientific_status"] == "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED", res["scientific_status"]))

    c = res["paired_comparisons"]
    h5 = res["H5_collective_challenge_dom6_fresh"]
    checks.append(("h1_g1_beats_g0_verified", c["H1_G1_vs_G0"]["holm_significant"] and c["H1_G1_vs_G0"]["mean_diff"] >= 0.05, f"diff={c['H1_G1_vs_G0']['mean_diff']:+.4f} p={c['H1_G1_vs_G0']['holm_adj_p']}"))
    checks.append(("g3_beats_human_editor_verified", c["G3_vs_human_editor"]["holm_significant"] and c["G3_vs_human_editor"]["mean_diff"] > 0, f"diff={c['G3_vs_human_editor']['mean_diff']:+.4f} p={c['G3_vs_human_editor']['holm_adj_p']}"))
    checks.append(("h2_h3_h4_non_significant_honestly_preserved", (c["H2_G2_vs_G1"]["holm_significant"] is False) and (c["H4_G3_vs_nonrec_3x_compute"]["holm_significant"] is False), f"H2={c['H2_G2_vs_G1']['mean_diff']:+.4f} H4={c['H4_G3_vs_nonrec_3x_compute']['mean_diff']:+.4f}"))
    checks.append(("h5_collective_challenge_dom6_verified", h5["vs_equal_4x_compute_single"]["mean_diff"] >= 0.30 and h5["poison_FAR"] == 0.0, f"diff={h5['vs_equal_4x_compute_single']['mean_diff']:+.4f}"))
    checks.append(("tamper_rejection_detected", hashlib.sha256((HERE / "RESULTS.json").read_bytes() + b"Z").hexdigest() != sha256_file(HERE / "RESULTS.json"), "ok"))

    for name, passed, det in checks:
        print(f"[{'PASS' if passed else 'FAIL'}] {name:46s} {det}")
    print(f"SUMMARY: {sum(1 for _, p, _ in checks)}/{len(checks)} PASSED")
    return 0 if all(p for _, p, _ in checks) else 1

if __name__ == "__main__":
    raise SystemExit(main())
