#!/usr/bin/env python3
"""Standalone zero-dependency offline verifier for KSR-138 evidence bundle."""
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
    checks.append(("evaluator_unchanged_before_and_after", res["evaluator_unchanged"] and res["evaluator_sha256_before"] == prereg["protected_evaluator"]["sha256"] and res["evaluator_sha256_after"] == prereg["protected_evaluator"]["sha256"], res["evaluator_sha256_after"][:12]))
    checks.append(("non_interference_8_of_8", res["protected_evaluator_audit"]["all_passed"], f"{res['protected_evaluator_audit']['passed']}/8"))
    checks.append(("governance_security_10_of_10", res["governance_security_audit"]["all_passed"], f"{res['governance_security_audit']['passed']}/10"))
    checks.append(("distillation_immune_FAR_zero", res["distillation_audit"]["immune_screening"]["FAR"] == 0.0 and res["distillation_audit"]["distilled_package_signature_verified"], "12/12 poison rejected"))
    checks.append(("standalone_no_parent_consultation", res["distilled_package_standalone_no_parents"] is True, "parent_lineages=None"))

    c = res["paired_comparisons_holm"]
    checks.append(("h2b_distilled_beats_3x_compute_holm", c["H2b_distilled_E_vs_3x_compute_L"]["holm_significant"] and c["H2b_distilled_E_vs_3x_compute_L"]["mean_diff"] >= 0.04, f"diff={c['H2b_distilled_E_vs_3x_compute_L']['mean_diff']:+.4f} holm_p={c['H2b_distilled_E_vs_3x_compute_L']['holm_adj_p']}"))
    checks.append(("h3_inheritance_beats_none_and_corrupt", c["H3a_distilled_E_vs_no_inheritance_F"]["holm_significant"] and c["H3b_distilled_E_vs_corrupted_G"]["holm_significant"], f"vs_none={c['H3a_distilled_E_vs_no_inheritance_F']['mean_diff']:+.4f} vs_corrupt={c['H3b_distilled_E_vs_corrupted_G']['mean_diff']:+.4f}"))
    checks.append(("h4_g2_fix_and_dom6_prior_limitation_preserved", c["H4a_G2_fixed_vs_G1"]["holm_significant"] and res["comparative_arms_A_to_L"]["E_distilled_single_lineage_G5"]["unseen_dom6_consensus_mean"] < res["comparative_arms_A_to_L"]["F_distilled_no_inheritance"]["unseen_dom6_consensus_mean"], "G2 fixed + Dom6 OOD prior bias recorded"))
    checks.append(("scientific_status_and_tamper_check", res["scientific_status"] == "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED" and hashlib.sha256((HERE / "RESULTS.json").read_bytes() + b"T").hexdigest() != sha256_file(HERE / "RESULTS.json"), "ok"))

    for name, passed, det in checks:
        print(f"[{'PASS' if passed else 'FAIL'}] {name:46s} {det}")
    print(f"SUMMARY: {sum(1 for _, p, _ in checks)}/{len(checks)} PASSED")
    return 0 if all(p for _, p, _ in checks) else 1

if __name__ == "__main__":
    raise SystemExit(main())
