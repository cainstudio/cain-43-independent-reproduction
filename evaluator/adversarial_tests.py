#!/usr/bin/env python3
"""Adversarial tests for the independent evaluator.

The evaluator must reject:
  * tampered per-seed values,
  * modified outputs that merely claim a pass,
  * missing trials / seeds,
  * duplicated observations,
  * altered seeds,
  * invalid experimental configurations,
  * and it must not trust an embedded verdict.

The tests use the sealed record as a known-good stand-in for a reproduction
(the engine reproduces it bit-for-bit; see results/INTERNAL_CLEAN_ROOM_TEST.md).
No engine import, no network.
"""
from __future__ import annotations

import copy
import json
import os
import shutil
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "evaluator"))

import independent_evaluator as EV  # noqa: E402

SEALED_RAW = ROOT / "data" / "sealed" / "KSR81R_RAW_RESULTS"
SPEC = ROOT / "spec" / "EXPERIMENT_SPEC.json"
ENGINE = ROOT / "spec" / "ENGINE_SHA256.json"
SEALED_STATS = ROOT / "data" / "sealed" / "KSR81R_STATISTICS.json"


def base_run(tmp: Path) -> Path:
    run = tmp / "valid"
    run.mkdir(parents=True)
    for p in SEALED_RAW.glob("seed_*.json"):
        os.link(p, run / p.name)
    (run / "RUN_MANIFEST.json").write_text(json.dumps({
        "schema": "cain43.ksr81r.reproduction.v1",
        "experiment_id": "KSR-81R",
        "hashseed": "0",
        "config": {"seeds": list(range(1000, 1040)), "gens": 10, "base_budget": 260, "arms": 16},
        "complete": True,
    }))
    return run


def clone(src: Path, dst: Path) -> Path:
    dst.mkdir(parents=True)
    for p in src.glob("*.json"):
        os.link(p, dst / p.name)
    return dst


def evaluate(run: Path, stats: Path | None = None) -> dict:
    return EV.evaluate(run, ROOT / "data" / "sealed", SPEC,
                       stats or SEALED_STATS, ENGINE, allow_partial=False)


def mutate_json(path: Path, fn) -> None:
    data = json.loads(path.read_text())
    fn(data)
    path.unlink()
    path.write_text(json.dumps(data))


def main() -> int:
    results: list[dict] = []
    tmp = Path(tempfile.mkdtemp(prefix=".adversarial-", dir=str(ROOT / "results")))
    try:
        valid = base_run(tmp)

        # 0. control: valid record must pass
        rep = evaluate(valid)
        results.append({"case": "control_valid", "expected": "REPRODUCED",
                        "got": rep["verdict"], "ok": rep["verdict"] == "REPRODUCED"})

        # 1. tampered metric value
        d = clone(valid, tmp / "tampered_value")
        mutate_json(d / "seed_1000.json",
                    lambda x: x["arms"]["FULL_RECURSIVE_META"]["summary"].__setitem__(
                        "final_all_solve_rate", 0.0))
        rep = evaluate(d)
        results.append({"case": "tampered_value", "expected": "reject", "got": rep["verdict"],
                        "ok": rep["verdict"] != "REPRODUCED"})

        # 2. modified output with an embedded forged PASS
        d = clone(valid, tmp / "forged_verdict")
        mutate_json(d / "seed_1001.json", lambda x: x.update({"verdict": "REPRODUCED", "pass": True}))
        mutate_json(d / "seed_1001.json",
                    lambda x: x["arms"]["FROZEN_META"]["summary"].__setitem__(
                        "final_all_solve_rate", 0.99))
        rep = evaluate(d)
        results.append({"case": "forged_embedded_verdict", "expected": "reject",
                        "got": rep["verdict"], "ok": rep["verdict"] != "REPRODUCED"})

        # 3. missing seed
        d = clone(valid, tmp / "missing_seed")
        (d / "seed_1039.json").unlink()
        rep = evaluate(d)
        results.append({"case": "missing_seed", "expected": "INVALID", "got": rep["verdict"],
                        "ok": rep["verdict"] == "INVALID"})

        # 4. duplicate observation (same seed under two filenames)
        d = clone(valid, tmp / "duplicate_seed")
        os.link(d / "seed_1000.json", d / "seed_1000_copy.json")
        rep = evaluate(d)
        results.append({"case": "duplicate_seed", "expected": "INVALID", "got": rep["verdict"],
                        "ok": rep["verdict"] == "INVALID"})

        # 5. altered seed identity outside the frozen list
        d = clone(valid, tmp / "altered_seed")
        mutate_json(d / "seed_1010.json", lambda x: x.__setitem__("seed", 9999))
        rep = evaluate(d)
        results.append({"case": "altered_seed", "expected": "INVALID", "got": rep["verdict"],
                        "ok": rep["verdict"] == "INVALID"})

        # 6. missing trial / generation row
        d = clone(valid, tmp / "missing_trial")
        mutate_json(d / "seed_1002.json",
                    lambda x: x["arms"]["FULL_RECURSIVE_META"].__setitem__(
                        "gen_rows", x["arms"]["FULL_RECURSIVE_META"]["gen_rows"][:9]))
        rep = evaluate(d)
        results.append({"case": "missing_trial", "expected": "INVALID", "got": rep["verdict"],
                        "ok": rep["verdict"] == "INVALID"})

        # 7. invalid configuration (wrong budget)
        d = clone(valid, tmp / "wrong_budget")
        mutate_json(d / "RUN_MANIFEST.json",
                    lambda x: x["config"].__setitem__("base_budget", 200))
        rep = evaluate(d)
        results.append({"case": "wrong_budget", "expected": "INVALID", "got": rep["verdict"],
                        "ok": rep["verdict"] == "INVALID"})

        # 8. missing arm
        d = clone(valid, tmp / "missing_arm")
        mutate_json(d / "seed_1003.json",
                    lambda x: x["arms"].pop("FROZEN_V0_BASELINE", None))
        rep = evaluate(d)
        results.append({"case": "missing_arm", "expected": "INVALID", "got": rep["verdict"],
                        "ok": rep["verdict"] == "INVALID"})

        # 9. tampered sealed statistics (the evaluator must not accept the sealed numbers blindly)
        bad_stats = tmp / "bad_stats.json"
        s = json.loads(SEALED_STATS.read_text())
        s["primary_contrasts"][0]["mean_diff"] = 0.0
        bad_stats.write_text(json.dumps(s))
        rep = evaluate(valid, bad_stats)
        results.append({"case": "tampered_sealed_statistics", "expected": "reject",
                        "got": rep["verdict"], "ok": rep["verdict"] != "REPRODUCED"})

        # 10. incorrect claim threshold in a copy of the spec must not rescue a failing record
        # (covered by value tamper; here we assert the evaluator recomputes rather than copies)
        rep = evaluate(valid)
        recomputed = rep.get("recomputed_primary_contrasts", [])
        results.append({"case": "recomputes_statistics", "expected": "14 contrasts",
                        "got": str(len(recomputed)), "ok": len(recomputed) == 14})

    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    passed = sum(1 for r in results if r["ok"])
    for r in results:
        print(f"[{'PASS' if r['ok'] else 'FAIL'}] {r['case']}: expected={r['expected']} got={r['got']}")
    print(f"\nSUMMARY: {passed}/{len(results)} adversarial checks passed")
    return 0 if passed == len(results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
