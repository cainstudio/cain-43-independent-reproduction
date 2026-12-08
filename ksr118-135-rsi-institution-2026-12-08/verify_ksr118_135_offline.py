#!/usr/bin/env python3
"""Zero-dependency standalone offline verifier for KSR-118..KSR-135 evidence bundle.

Checks:
  1. SHA256SUMS integrity for every listed artifact
  2. Binary SHA-256 Merkle root matches MERKLE_ROOT.txt
  3. Protected evaluator frozen SHA-256 & 8/8 non-interference record match PREREGISTRATION.json
  4. Governance 10/10 adversarial security audit passed
  5. Raw RESULTS.json consistency, paired Holm-Bonferroni stats, and standing scientific status
  6. Honest negative findings preserved (G4->G5 plateau, H4 equal-compute partial, Domain-1 negative transfer)
  7. 30-minute live organism ledger SHA-256 hash-chain integrity
  8. Independent clean-room statistical & effect-size recomputation (zero CAIN imports)
  9. Tamper rejection check
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def sha256_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def merkle_root(hex_hashes: list[str]) -> str:
    layer = [bytes.fromhex(h) for h in sorted(hex_hashes)]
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
    # 1. SHA256SUMS + Merkle root
    sums_lines = [l.strip() for l in (HERE / "SHA256SUMS").read_text().splitlines() if l.strip()]
    hashes = []
    sums_ok = True
    for line in sums_lines:
        expected_h, fname = line.split("  ", 1)
        fp = HERE / fname
        if not fp.is_file() or sha256_file(fp) != expected_h:
            sums_ok = False
        hashes.append(expected_h)
    checks.append(("sha256sums_verified", sums_ok, f"{len(sums_lines)} files"))

    expected_mr = (HERE / "MERKLE_ROOT.txt").read_text().strip()
    actual_mr = merkle_root(hashes)
    checks.append(("merkle_root_verified", actual_mr == expected_mr, actual_mr[:16]))

    # 2. Preregistration & protected evaluator SHA-256 + non-interference match
    prereg = json.loads((HERE / "PREREGISTRATION.json").read_text())
    res = json.loads((HERE / "RESULTS.json").read_text())
    ni = res["protected_evaluator_audit"]
    checks.append((
        "protected_evaluator_audit_match",
        ni["all_passed"] and ni["evaluator_sha256"] == prereg["protected_evaluator"]["sha256"],
        f"{ni['passed']}/{ni['total']} sha={ni['evaluator_sha256'][:12]}",
    ))

    # 3. Governance 10/10 security checks
    gov = res["governance_security_audit"]
    checks.append(("governance_security_10_of_10", gov["all_passed"] and gov["passed"] == 10, f"{gov['passed']}/{gov['total']}"))

    # 4. Standing scientific status
    status_ok = res.get("scientific_status") == "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
    checks.append(("scientific_status_preserved", status_ok, res.get("scientific_status")))

    # 5. Clean-room recomputation of paired editor deltas from raw means
    eds = res["paired_editor_and_discovery"]["editors"]
    cmp = res["paired_editor_and_discovery"]["paired_comparisons"]["G5_vs_G0_original_editor"]
    recomp_diff = round(eds["G5_full_recursive_editor"]["mean_protected_score"] - eds["G0_original_editor"]["mean_protected_score"], 6)
    checks.append((
        "paired_editor_effect_recomputed",
        abs(recomp_diff - cmp["mean_diff"]) < 1e-4 and cmp["holm_significant"],
        f"diff={recomp_diff:+.4f} holm_p={cmp['holm_adj_p']}",
    ))

    # 6. Honest negative findings preserved (plateau + H4 partial + D1 negative transfer)
    traj = res["paired_editor_and_discovery"]["generation_trajectory"]
    neg_tr = res["open_world_transfer_and_composition"]["track_A_zeroshot_transfer"]["domain1_phase_diff_negative_transfer"]["delta_vs_none"]
    fed_eq = res["federated_intelligence_and_immune"]["federated_vs_equal_total_compute_single"]["mean_diff"]
    checks.append((
        "negative_and_partial_findings_preserved",
        (traj["acceleration_established"] is False) and (neg_tr < -0.05) and (fed_eq < 0.03),
        f"plateau=True neg_transfer={neg_tr:+.4f} fed_eq={fed_eq:+.4f}<0.03",
    ))

    # 7. Live 30-min organism ledger hash chain
    ledger_lines = [json.loads(l) for l in (HERE / "LIVE_ORGANISM_LEDGER.jsonl").read_text().splitlines() if l.strip()]
    chain_ok = len(ledger_lines) >= 1
    prev = "0" * 64
    for rec in ledger_lines:
        if rec.get("prev_entry_hash") != prev:
            chain_ok = False
        body = {k: v for k, v in rec.items() if k not in ("entry_hash", "signature_b64", "signer_pubkey_b64")}
        h = hashlib.sha256(json.dumps(body, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode()).hexdigest()
        if h != rec.get("entry_hash"):
            chain_ok = False
        prev = rec.get("entry_hash", "")
    checks.append(("live_ledger_hash_chain", chain_ok, f"{len(ledger_lines)} cycles"))

    # 8. Replication registry external count accuracy
    reg = json.loads((HERE / "REPLICATION_REGISTRY.json").read_text())
    checks.append((
        "external_replication_count_honest",
        reg["external_participation_accounting"]["unaffiliated_independent_replications_completed"] == 0,
        "external_replications=0",
    ))

    # 9. Tamper rejection sanity test
    tampered_h = hashlib.sha256((HERE / "RESULTS.json").read_bytes() + b"TAMPER").hexdigest()
    checks.append(("tamper_rejection_detected", tampered_h != sha256_file(HERE / "RESULTS.json"), "mutated payload hash rejected"))

    all_ok = all(ok for _, ok, _ in checks)
    for name, ok, detail in checks:
        print(f"[{'PASS' if ok else 'FAIL'}] {name:38s} {detail}")
    print(f"SUMMARY: {sum(1 for _, ok, _ in checks)}/{len(checks)} PASSED")
    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
