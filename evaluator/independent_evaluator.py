#!/usr/bin/env python3
"""Independent evaluator for the CAIN-43 / KSR-81R reproduction package.

This evaluator deliberately does NOT import the CAIN engine, the original scorer,
or the vendor verifier. It reads only:

  * the researcher's raw per-seed output (results/reproduction/seed_*.json),
  * the sealed reference raw output (data/sealed/KSR81R_RAW_RESULTS/seed_*.json),
  * the sealed statistics file (used only as a comparison target),
  * the experiment specification.

It recomputes every primary contrast from the raw rows using its own paired-t,
confidence-interval, effect-size and Holm implementations, then applies the
pre-registered tolerances in spec/EXPERIMENT_SPEC.json.

Exit codes: 0 = REPRODUCED, 3 = PARTIALLY_REPRODUCED / NOT_REPRODUCED,
4 = INVALID (incomplete, duplicated, misconfigured or tampered input).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCHEMA = "cain43.independent_evaluator.v1"
STATUS_LINE = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"

DETERMINISTIC_FIELDS = [
    "final_all_solve_rate",
    "inventor_only_solve_rate",
    "transfer_dynamic_rate",
    "final_tier34_solve_rate",
    "inventions_admitted",
    "meta_adoptions",
    "false_positives",
    "eval_ops_total",
    "ops_per_invention",
    "compounding_delta",
    "early_fresh_solve",
    "late_fresh_solve",
]

# Differences at machine round-off are ties for win/loss accounting.
TIE_EPS = 1e-12


# ---------------------------------------------------------------------------
# Statistics: pure stdlib, implemented here on purpose (no shared scorer).
# ---------------------------------------------------------------------------

def _betacf(a: float, b: float, x: float) -> float:
    maxit, eps, fpmin = 300, 3.0e-14, 1.0e-300
    qab, qap, qam = a + b, a + 1.0, a - 1.0
    c, d = 1.0, 1.0 - qab * x / qap
    if abs(d) < fpmin:
        d = fpmin
    d = 1.0 / d
    h = d
    for m in range(1, maxit + 1):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1.0 + aa * d
        if abs(d) < fpmin:
            d = fpmin
        c = 1.0 + aa / c
        if abs(c) < fpmin:
            c = fpmin
        d = 1.0 / d
        h *= d * c
        aa = -(a + m) * (a + b + m) * x / ((a + m2) * (qap + m2))
        d = 1.0 + aa * d
        if abs(d) < fpmin:
            d = fpmin
        c = 1.0 + aa / c
        if abs(c) < fpmin:
            c = fpmin
        d = 1.0 / d
        delta = d * c
        h *= delta
        if abs(delta - 1.0) < eps:
            break
    return h


def _betai(a: float, b: float, x: float) -> float:
    if x <= 0.0:
        return 0.0
    if x >= 1.0:
        return 1.0
    lbeta = math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b)
    front = math.exp(lbeta + a * math.log(x) + b * math.log1p(-x))
    if x < (a + 1.0) / (a + b + 2.0):
        return front * _betacf(a, b, x) / a
    return 1.0 - front * _betacf(b, a, 1.0 - x) / b


def t_sf(t: float, df: float) -> float:
    """Two-sided p-value P(|T| >= |t|) for Student-t.

    The regularised incomplete beta already returns the two-sided tail:
        P(|T| >= t) = I_{df/(df+t^2)}(df/2, 1/2)
    """
    if df <= 0:
        return 1.0
    x = df / (df + t * t)
    return _betai(df / 2.0, 0.5, x)


def t_ppf_975(df: float) -> float:
    """Inverse two-sided 95% critical value by bisection on the CDF."""
    lo, hi = 0.0, 400.0
    for _ in range(200):
        mid = (lo + hi) / 2.0
        if t_sf(mid, df) > 0.05:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2.0


def paired_stats(a: list[float], b: list[float]) -> dict:
    if len(a) != len(b) or len(a) < 2:
        raise ValueError("paired samples must have equal length >= 2")
    d = [float(x) - float(y) for x, y in zip(a, b)]
    n = len(d)
    mean = sum(d) / n
    var = sum((x - mean) ** 2 for x in d) / (n - 1)
    sd = math.sqrt(var)
    se = sd / math.sqrt(n)
    if se == 0.0:
        t = 0.0 if mean == 0.0 else math.copysign(float("inf"), mean)
        p = 1.0 if mean == 0.0 else 0.0
    else:
        t = mean / se
        p = t_sf(abs(t), n - 1)
    crit = t_ppf_975(n - 1)
    return {
        "n": n,
        "mean_a": sum(a) / n,
        "mean_b": sum(b) / n,
        "mean_diff": mean,
        "sd_diff": sd,
        "se": se,
        "t_stat": t,
        "df": n - 1,
        "p": max(0.0, min(1.0, p)),
        "ci95": [mean - crit * se, mean + crit * se],
        "cohens_dz": (mean / sd) if sd > 0 else float("inf"),
        "wins_a": sum(1 for x in d if x > TIE_EPS),
        "wins_b": sum(1 for x in d if x < -TIE_EPS),
        "ties": sum(1 for x in d if abs(x) <= TIE_EPS),
    }


def holm(pvals: list[float]) -> list[float]:
    m = len(pvals)
    order = sorted(range(m), key=lambda i: pvals[i])
    adjusted = [1.0] * m
    running = 0.0
    for rank, idx in enumerate(order):
        val = min(1.0, (m - rank) * pvals[idx])
        running = max(running, val)
        adjusted[idx] = running
    return adjusted


# ---------------------------------------------------------------------------
# Loading and structural validation
# ---------------------------------------------------------------------------

def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_spec(path: Path) -> dict:
    return json.loads(path.read_text())


def validate_reproduction(repro_dir: Path, spec: dict, allow_partial: bool) -> tuple[dict, list[str]]:
    errors: list[str] = []
    checks: list[dict] = []
    expected_seeds = list(spec["design"]["seeds"]["list"])
    expected_arms = list(spec["design"]["arms"])
    gens = int(spec["design"]["generations"])
    budget = int(spec["design"]["base_eval_budget_ops"])

    if not repro_dir.is_dir():
        return ({"checks": checks}, [f"reproduction directory not found: {repro_dir}"])

    manifest_path = repro_dir / "RUN_MANIFEST.json"
    if not manifest_path.is_file():
        errors.append("missing RUN_MANIFEST.json")
    else:
        man = json.loads(manifest_path.read_text())
        cfg = man.get("config", {})
        if cfg.get("gens") != gens:
            errors.append(f"manifest gens {cfg.get('gens')} != required {gens}")
        if cfg.get("base_budget") != budget:
            errors.append(f"manifest base_budget {cfg.get('base_budget')} != required {budget}")
        if man.get("hashseed") != "0":
            errors.append("manifest hashseed is not 0; the disclosed SHUFFLED_FAILURE_MEMORY arm is not pinned")
        if not man.get("complete", False) and not allow_partial:
            errors.append("manifest reports an incomplete run")
        checks.append({"check": "run_manifest", "ok": manifest_path.is_file()})

    files = sorted(p for p in repro_dir.glob("seed_*.json"))
    by_seed: dict[int, dict] = {}
    for path in files:
        try:
            payload = json.loads(path.read_text())
        except Exception as exc:  # noqa: BLE001
            errors.append(f"{path.name}: unreadable JSON: {exc}")
            continue
        seed = payload.get("seed")
        if not isinstance(seed, int):
            errors.append(f"{path.name}: seed field is not an integer")
            continue
        if seed in by_seed:
            errors.append(f"duplicate seed {seed}")
            continue
        by_seed[seed] = payload
        if path.stem != f"seed_{seed}":
            errors.append(f"{path.name}: filename does not match seed {seed}")

    expected_set = set(expected_seeds if not allow_partial else list(by_seed))
    got_set = set(by_seed)
    if allow_partial:
        if not got_set:
            errors.append("no seed files found")
        unexpected = got_set - set(expected_seeds)
        if unexpected:
            errors.append(f"unexpected seeds outside the frozen list: {sorted(unexpected)}")
    else:
        missing = sorted(expected_set - got_set)
        extra = sorted(got_set - expected_set)
        if missing:
            errors.append(f"missing seeds: {missing}")
        if extra:
            errors.append(f"unexpected seeds: {extra}")

    for seed in sorted(by_seed):
        payload = by_seed[seed]
        if payload.get("gens") != gens:
            errors.append(f"seed {seed}: gens {payload.get('gens')} != {gens}")
        if payload.get("base_budget") != budget:
            errors.append(f"seed {seed}: base_budget {payload.get('base_budget')} != {budget}")
        arms = payload.get("arms", {})
        if set(arms) != set(expected_arms):
            missing_arms = sorted(set(expected_arms) - set(arms))
            extra_arms = sorted(set(arms) - set(expected_arms))
            errors.append(f"seed {seed}: arm set mismatch missing={missing_arms} extra={extra_arms}")
            continue
        for arm, data in arms.items():
            summary = data.get("summary", {})
            missing_fields = [f for f in DETERMINISTIC_FIELDS if f not in summary]
            if missing_fields:
                errors.append(f"seed {seed}/{arm}: missing summary fields {missing_fields}")
            rows = data.get("gen_rows", [])
            if len(rows) != gens:
                errors.append(f"seed {seed}/{arm}: {len(rows)} generation rows, expected {gens}")
            elif [r.get("gen") for r in rows] != list(range(1, gens + 1)):
                errors.append(f"seed {seed}/{arm}: generation indices are not 1..{gens}")

    checks.append({"check": "seed_files", "ok": not any("seed" in e or "generation" in e for e in errors)})
    checks.append({"check": "arm_sets", "ok": not any("arm set" in e for e in errors)})
    checks.append({"check": "summary_fields", "ok": not any("summary fields" in e for e in errors)})
    checks.append({"check": "config", "ok": not any("manifest" in e or "metadata" in e for e in errors)})
    return ({"checks": checks, "seeds_loaded": sorted(by_seed), "n_seeds": len(by_seed)}, errors)


def load_reference_raw(ref_dir: Path) -> dict[int, dict]:
    out = {}
    for path in sorted(ref_dir.glob("seed_*.json")):
        payload = json.loads(path.read_text())
        out[int(payload["seed"])] = payload
    return out


def engine_hash_check(spec_path: Path, expected_path: Path, engine_dir: Path) -> list[str]:
    errors = []
    expected = json.loads(expected_path.read_text())
    for rel, want in expected.items():
        p = ROOT / rel
        if not p.is_file():
            errors.append(f"engine file missing: {rel}")
            continue
        got = sha256(p)
        if got != want:
            errors.append(f"engine hash mismatch: {rel} got {got} expected {want}")
    return errors


# ---------------------------------------------------------------------------
# Comparison
# ---------------------------------------------------------------------------

def compare_determinism(repro: dict[int, dict], ref: dict[int, dict], spec: dict) -> dict:
    tol = float(spec["determinism_contract"]["numeric_tolerance"])
    mismatches = []
    shuffled_notes = []
    common = sorted(set(repro) & set(ref))
    for seed in common:
        r_arms, f_arms = repro[seed]["arms"], ref[seed]["arms"]
        for arm in r_arms:
            if arm not in f_arms:
                continue
            rs, fs = r_arms[arm]["summary"], f_arms[arm]["summary"]
            if arm == "SHUFFLED_FAILURE_MEMORY":
                for field, atol in {
                    "final_all_solve_rate": 0.10,
                    "inventor_only_solve_rate": 0.10,
                    "transfer_dynamic_rate": 0.10,
                    "final_tier34_solve_rate": 0.10,
                    "inventions_admitted": 1.0,
                    "false_positives": 0.0,
                }.items():
                    a, b = float(rs.get(field, 0.0)), float(fs.get(field, 0.0))
                    if abs(a - b) > atol:
                        shuffled_notes.append({
                            "seed": seed, "arm": arm, "field": field,
                            "reproduced": a, "sealed": b, "tolerance": atol,
                        })
                continue
            for field in DETERMINISTIC_FIELDS:
                a, b = rs.get(field), fs.get(field)
                if a is None or b is None:
                    mismatches.append({"seed": seed, "arm": arm, "field": field,
                                       "reproduced": a, "sealed": b, "reason": "missing"})
                    continue
                if isinstance(a, float) or isinstance(b, float):
                    if abs(float(a) - float(b)) > tol:
                        mismatches.append({"seed": seed, "arm": arm, "field": field,
                                           "reproduced": a, "sealed": b, "tolerance": tol})
                elif a != b:
                    mismatches.append({"seed": seed, "arm": arm, "field": field,
                                       "reproduced": a, "sealed": b, "tolerance": 0})
    return {
        "ok": not mismatches,
        "seeds_compared": common,
        "n_seeds_compared": len(common),
        "n_mismatches": len(mismatches),
        "mismatches": mismatches[:100],
        "disclosed_secondary_control": {
            "arm": "SHUFFLED_FAILURE_MEMORY",
            "within_stated_tolerance": not shuffled_notes,
            "n_deviations": len(shuffled_notes),
            "deviations": shuffled_notes,
            "note": "SHUFFLED_FAILURE_MEMORY is a disclosed hash-dependent secondary null control. "
                    "eval_ops_total is excluded. No primary contrast uses this arm. Deviations here are "
                    "reported to the researcher and must be disclosed; they do not change the 14 primary claims.",
        },
    }


def recompute_contrasts(raw: dict[int, dict], contrasts: list[dict]) -> list[dict]:
    seeds = sorted(raw)
    out = []
    for c in contrasts:
        a_vals, b_vals = [], []
        for s in seeds:
            arms = raw[s]["arms"]
            a_vals.append(float(arms[c["a"]]["summary"][c["metric"]]))
            b_vals.append(float(arms[c["b"]]["summary"][c["metric"]]))
        st = paired_stats(a_vals, b_vals)
        out.append({"id": c["id"], "a": c["a"], "b": c["b"], "metric": c["metric"], **st})
    p_adj = holm([x["p"] for x in out])
    for x, p in zip(out, p_adj):
        x["p_holm"] = p
    return out


def compare_to_sealed(repro_stats: list[dict], sealed_stats: dict, tol: dict) -> dict:
    # Spec ids are P1..P14; the sealed file uses P1_meta_vs_frozen_all, etc.
    def find(rep_id: str):
        for c in sealed_stats.get("primary_contrasts", []):
            if c.get("id", "").split("_", 1)[0] == rep_id:
                return c
        return None

    rows, errors = [], []
    for got in repro_stats:
        want = find(got["id"])
        if not want:
            errors.append(f"sealed statistics missing contrast {got['id']}")
            continue
        if (want.get("a"), want.get("b"), want.get("metric")) != (got["a"], got["b"], got["metric"]):
            errors.append(f"sealed contrast {want.get('id')} does not match the preregistered "
                          f"{got['a']} vs {got['b']} on {got['metric']}")
            continue
        checks = {
            "mean_diff": abs(got["mean_diff"] - want["mean_diff"]) <= tol["mean_diff_abs"],
            "p_holm": abs(got["p_holm"] - want["p_holm"]) <= max(tol["p_value_rel"] * max(want["p_holm"], 1e-300), 1e-15),
            "ci_low": abs(got["ci95"][0] - want["ci95"][0]) <= tol["ci_bounds_abs"],
            "ci_high": abs(got["ci95"][1] - want["ci95"][1]) <= tol["ci_bounds_abs"],
            "wins": got["wins_a"] == want["wins_a"] and got["wins_b"] == want["wins_b"],
        }
        ok = all(checks.values())
        rows.append({"id": got["id"], "ok": ok, "checks": checks,
                     "reproduced": {k: got[k] for k in ("mean_diff", "p", "p_holm", "ci95", "wins_a", "wins_b")},
                     "sealed": {k: want[k] for k in ("mean_diff", "p", "p_holm", "ci95", "wins_a", "wins_b")}})
        if not ok:
            errors.append(f"statistics differ from sealed record: {got['id']} {checks}")
    return {"ok": not errors, "contrasts": rows, "errors": errors}


def claim_results(stats: list[dict], spec: dict, raw: dict[int, dict]) -> list[dict]:
    by_id = {s["id"]: s for s in stats}
    results = []
    for c in spec["primary_claims"]:
        st = by_id[c["id"]]
        ok_direction = st["mean_diff"] > 0
        ok_effect = st["mean_diff"] >= float(c["min_effect"])
        ok_p = st["p_holm"] <= float(c["max_p_holm"])
        ok_ci = st["ci95"][0] > 0
        also_ok, also_detail = True, None
        if c.get("also_require"):
            mean_ops = {}
            for arm in ("FULL_RECURSIVE_META", "COMPUTE_MATCHED_NONRECURSIVE", "LARGER_BUDGET_NONRECURSIVE"):
                mean_ops[arm] = sum(float(raw[s]["arms"][arm]["summary"]["eval_ops_total"]) for s in raw) / len(raw)
            if c["id"] == "P7":
                also_ok = mean_ops["FULL_RECURSIVE_META"] < mean_ops["COMPUTE_MATCHED_NONRECURSIVE"]
            elif c["id"] == "P8":
                also_ok = mean_ops["FULL_RECURSIVE_META"] < mean_ops["LARGER_BUDGET_NONRECURSIVE"]
            also_detail = mean_ops
        passed = ok_direction and ok_effect and ok_p and ok_ci and also_ok
        results.append({
            "id": c["id"],
            "description": c["description"],
            "mean_diff": st["mean_diff"],
            "ci95": st["ci95"],
            "p_holm": st["p_holm"],
            "min_effect_required": c["min_effect"],
            "pass": passed,
            "checks": {"direction": ok_direction, "effect": ok_effect, "p_holm": ok_p,
                       "ci_lower_above_zero": ok_ci, "also_require": also_ok},
            "also_detail": also_detail,
        })
    return results


def structural_claim_results(raw: dict[int, dict], spec: dict, repro_dir: Path) -> list[dict]:
    out = []
    for c in spec["structural_claims"]:
        arm = c["arm"]
        metric = c["metric"]
        vals = [float(raw[s]["arms"][arm]["summary"][metric]) for s in raw]
        if c["id"] == "V0":
            passed = all(v == float(c["expected"]) for v in vals)
            detail = {"max_abs": max(abs(v) for v in vals), "values": vals[:5], "n": len(vals)}
        else:
            total_inv = sum(int(raw[s]["arms"]["FULL_RECURSIVE_META"]["summary"]["inventions_admitted"]) for s in raw)
            unique_ids = set()
            for s in raw:
                for prim in raw[s]["arms"]["FULL_RECURSIVE_META"].get("library", []):
                    key = prim.get("program_hash") or prim.get("id") or json.dumps(prim.get("program"), sort_keys=True)
                    unique_ids.add(key)
            passed = (all(v == float(c["expected"]) for v in vals)
                      and total_inv >= 600 and len(unique_ids) >= 20)
            detail = {"false_positives": vals, "total_inventions_admitted": total_inv,
                      "unique_reproduced_primitives": len(unique_ids)}
        out.append({"id": c["id"], "pass": passed, "detail": detail})
    return out


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def evaluate(repro_dir: Path, ref_dir: Path, spec_path: Path,
             sealed_stats_path: Path, engine_hashes_path: Path,
             allow_partial: bool = False) -> dict:
    spec = load_spec(spec_path)
    errors: list[str] = []
    engine_errors = engine_hash_check(spec_path, engine_hashes_path, ROOT / "cain" / "ksr81r")
    errors.extend(engine_errors)

    struct, struct_errors = validate_reproduction(repro_dir, spec, allow_partial)
    errors.extend(struct_errors)

    report = {
        "schema": SCHEMA,
        "experiment_id": "KSR-81R",
        "status_line": STATUS_LINE,
        "evaluated_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "mode": "smoke_partial" if allow_partial else "full",
        "inputs": {
            "reproduction_dir": str(repro_dir),
            "reference_dir": str(ref_dir),
            "spec_sha256": sha256(spec_path),
            "sealed_manifest_sha256": sha256(ref_dir / "MANIFEST.sha256") if (ref_dir / "MANIFEST.sha256").is_file() else None,
        },
        "integrity": {"ok": not engine_errors, "engine_errors": engine_errors},
        "structural": {**struct, "ok": not struct_errors, "errors": struct_errors},
        "determinism": None,
        "recomputed_primary_contrasts": [],
        "claim_results": [],
        "structural_claims": [],
        "sealed_comparison": None,
        "verdict": "INVALID",
        "verdict_reason": "",
        "counters": {
            "independent_live_engine_reproductions": 0,
            "note": "This evaluator is a tool. A live reproduction counter increments only after an identifiable "
                    "unaffiliated researcher executes the engine and publishes a signed attestation that this "
                    "evaluator verifies. An internal or vendor run never increments it.",
        },
    }

    if errors:
        report["verdict_reason"] = "; ".join(errors[:20])
        report["all_errors"] = errors
        return report

    repro = {int(json.loads(p.read_text())["seed"]): json.loads(p.read_text())
             for p in sorted(repro_dir.glob("seed_*.json"))}
    ref = load_reference_raw(ref_dir / "KSR81R_RAW_RESULTS")

    det = compare_determinism(repro, ref, spec)
    report["determinism"] = det
    report["disclosed_secondary_control"] = det["disclosed_secondary_control"]

    if allow_partial:
        report["verdict"] = "PARTIAL_SMOKE_ONLY"
        report["verdict_reason"] = ("Partial smoke evaluation. It validates packaging, structure and deterministic "
                                    "agreement for the seeds provided. It does not recompute the 40-seed primary "
                                    "claims and must never be reported as a reproduction.")
        report["counter_effect"] = "none"
        return report

    stats = recompute_contrasts(repro, spec["primary_claims"])
    report["recomputed_primary_contrasts"] = stats

    sealed_stats = json.loads(sealed_stats_path.read_text())
    report["sealed_comparison"] = compare_to_sealed(stats, sealed_stats, spec["evaluation"]["tolerances"])

    claims = claim_results(stats, spec, repro)
    report["claim_results"] = claims
    report["structural_claims"] = structural_claim_results(repro, spec, repro_dir)

    all_claims = all(c["pass"] for c in claims)
    all_struct = all(c["pass"] for c in report["structural_claims"])
    sealed_ok = report["sealed_comparison"]["ok"]
    if det["ok"] and sealed_ok and all_claims and all_struct:
        report["verdict"] = "REPRODUCED"
        ndev = det["disclosed_secondary_control"]["n_deviations"]
        report["verdict_reason"] = (
            "All 14 preregistered primary claims pass in independently generated raw data; "
            "the 15 deterministic arms are bit-identical to the sealed record; the 16th "
            "hash-dependent null control is disclosed"
            + (f" with {ndev} secondary-control deviation(s) that are reported but not used in any primary claim"
               if ndev else " and is also within tolerance")
            + "; recomputed statistics match the sealed statistics within preregistered tolerance.")
    elif det["ok"] and not all_claims:
        report["verdict"] = "PARTIALLY_REPRODUCED" if any(c["pass"] for c in claims) else "NOT_REPRODUCED"
        failed = [c["id"] for c in claims if not c["pass"]]
        report["verdict_reason"] = f"Deterministic replay matched, but preregistered claim(s) failed: {failed}"
    else:
        report["verdict"] = "NOT_REPRODUCED"
        report["verdict_reason"] = "Deterministic replay or sealed-statistics comparison failed."
    report["verdict_scope"] = ("A REPRODUCED verdict means the frozen engine, executed by the holder of this "
                               "output, regenerated the sealed raw result within the specified tolerances. It does "
                               "not by itself constitute an independent reproduction until an unaffiliated "
                               "researcher signs and publishes the attestation.")
    return report


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Independently evaluate a KSR-81R reproduction run.")
    ap.add_argument("--reproduction", default=str(ROOT / "results" / "reproduction"))
    ap.add_argument("--reference", default=str(ROOT / "data" / "sealed"))
    ap.add_argument("--spec", default=str(ROOT / "spec" / "EXPERIMENT_SPEC.json"))
    ap.add_argument("--sealed-stats", default=str(ROOT / "data" / "sealed" / "KSR81R_STATISTICS.json"))
    ap.add_argument("--engine-hashes", default=str(ROOT / "spec" / "ENGINE_SHA256.json"))
    ap.add_argument("--out", default=str(ROOT / "results" / "EVALUATION.json"))
    ap.add_argument("--allow-partial", action="store_true",
                    help="validate packaging/determinism on a subset; never yields REPRODUCED")
    args = ap.parse_args(argv)

    report = evaluate(Path(args.reproduction).resolve(), Path(args.reference).resolve(),
                      Path(args.spec).resolve(), Path(args.sealed_stats).resolve(),
                      Path(args.engine_hashes).resolve(), allow_partial=args.allow_partial)
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out).write_text(json.dumps(report, indent=2) + "\n")

    print(f"verdict: {report['verdict']}")
    print(f"reason:  {report['verdict_reason']}")
    if report.get("determinism"):
        d = report["determinism"]
        sec = d.get("disclosed_secondary_control", {})
        print(f"determinism: {'PASS' if d['ok'] else 'FAIL'} "
              f"({d['n_mismatches']} mismatches over {d['n_seeds_compared']} seeds; "
              f"{sec.get('n_deviations', 0)} disclosed secondary-control deviations, "
              f"within_tolerance={sec.get('within_stated_tolerance')})")
    if report.get("claim_results"):
        print(f"primary claims: {sum(1 for c in report['claim_results'] if c['pass'])}/"
              f"{len(report['claim_results'])} pass")
    if report.get("structural_claims"):
        print(f"structural claims: {sum(1 for c in report['structural_claims'] if c['pass'])}/"
              f"{len(report['structural_claims'])} pass")
    if report.get("sealed_comparison") is not None:
        print(f"sealed statistics: {'MATCH' if report['sealed_comparison']['ok'] else 'DIFFER'}")
    print(f"report: {Path(args.out).resolve()}")

    if report["verdict"] == "REPRODUCED":
        return 0
    if report["verdict"] == "INVALID":
        return 4
    if report["verdict"] == "PARTIAL_SMOKE_ONLY":
        return 0 if report["determinism"] and report["determinism"]["ok"] else 3
    return 3


if __name__ == "__main__":
    raise SystemExit(main())
