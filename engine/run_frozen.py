#!/usr/bin/env python3
"""Frozen KSR-81R execution runner for the CAIN-43 independent reproduction package.

This script executes the *frozen* engine snapshot in ../cain/ksr81r and writes one
JSON file per seed in the same shape as the sealed reference record, so that the
independent evaluator can compare like with like.

Design rules:
  * no network, no API keys, no model weights, no third-party packages;
  * PYTHONHASHSEED is forced to 0 and the process re-executes itself if needed;
  * every worker writes only its own seed file (atomic);
  * the runner records the engine, Python and platform identities in the output.

Usage:
  python3 engine/run_frozen.py --seeds 1000-1039 --workers 4 --out results/reproduction
  python3 engine/run_frozen.py --seeds 1000,1001,1002 --out results/smoke
  python3 engine/run_frozen.py --quick
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ENGINE_DIR = ROOT / "cain" / "ksr81r"
SCHEMA = "cain43.ksr81r.reproduction.v1"
ARMS_EXPECTED = 16


def _now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def engine_hashes() -> dict[str, str]:
    files = [ROOT / "cain" / "__init__.py"] + sorted(ENGINE_DIR.glob("*.py"))
    return {p.relative_to(ROOT).as_posix(): _sha256(p) for p in files if p.is_file()}


def parse_seeds(text: str) -> list[int]:
    seeds: list[int] = []
    for part in text.split(","):
        part = part.strip()
        if not part:
            continue
        if "-" in part:
            lo, hi = part.split("-", 1)
            seeds.extend(range(int(lo), int(hi) + 1))
        else:
            seeds.append(int(part))
    return sorted(dict.fromkeys(seeds))


def _run_one(args: tuple[int, int, int]) -> dict:
    seed, gens, budget = args
    # Import inside the worker so the frozen engine is the only heavy import.
    sys.path.insert(0, str(ROOT))
    from cain.ksr81r import engine as E  # noqa: E402

    t0 = time.perf_counter()
    arms: dict[str, dict] = {}
    for arm in E.ARMS:
        arms[arm] = E.run_arm_for_seed(seed, arm, gens=gens, base_budget=budget)
    return {
        "schema": SCHEMA,
        "seed": seed,
        "gens": gens,
        "base_budget": budget,
        "wall_s_all_arms": round(time.perf_counter() - t0, 3),
        "arms": arms,
    }


def _write_atomic(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=str(path.parent), prefix=path.name + ".", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            json.dump(payload, fh, separators=(",", ":"), sort_keys=True)
            fh.write("\n")
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)


def _ensure_hashseed() -> None:
    """Re-exec with PYTHONHASHSEED=0 so the disclosed hash-dependent arm is stable."""
    if os.environ.get("PYTHONHASHSEED") == "0":
        return
    env = dict(os.environ)
    env["PYTHONHASHSEED"] = "0"
    os.execve(sys.executable, [sys.executable, str(Path(__file__).resolve()), *sys.argv[1:]], env)


def main(argv: list[str] | None = None) -> int:
    _ensure_hashseed()
    ap = argparse.ArgumentParser(description="Run the frozen KSR-81R confirmatory experiment.")
    ap.add_argument("--seeds", default=None, help="comma list or range, e.g. 1000-1039")
    ap.add_argument("--quick", action="store_true", help="run seeds 1000-1002 only")
    ap.add_argument("--workers", type=int, default=max(1, min(8, os.cpu_count() or 1)))
    ap.add_argument("--gens", type=int, default=10)
    ap.add_argument("--base-budget", type=int, default=260)
    ap.add_argument("--out", default=str(ROOT / "results" / "reproduction"))
    args = ap.parse_args(argv)

    if args.quick:
        seeds = [1000, 1001, 1002]
    elif args.seeds:
        seeds = parse_seeds(args.seeds)
    else:
        seeds = list(range(1000, 1040))
    if not seeds:
        ap.error("no seeds selected")

    out = Path(args.out).resolve()
    out.mkdir(parents=True, exist_ok=True)

    manifest = {
        "schema": SCHEMA,
        "experiment_id": "KSR-81R",
        "status_line": "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED",
        "started_utc": _now(),
        "python": sys.version.split()[0],
        "python_implementation": platform.python_implementation(),
        "platform": platform.platform(),
        "machine": platform.machine(),
        "processor": platform.processor(),
        "cpu_count": os.cpu_count(),
        "hashseed": os.environ.get("PYTHONHASHSEED"),
        "config": {"seeds": seeds, "gens": args.gens, "base_budget": args.base_budget, "arms": ARMS_EXPECTED},
        "engine_sha256": engine_hashes(),
        "git_commit": _git_commit(),
        "command": " ".join([Path(sys.executable).name, *sys.argv]),
    }
    _write_atomic(out / "RUN_MANIFEST.json", manifest)

    print(f"KSR-81R frozen run: {len(seeds)} seed(s), {ARMS_EXPECTED} arms, "
          f"{args.gens} gens, budget {args.base_budget}, workers {args.workers}", flush=True)
    t0 = time.time()
    failures: list[dict] = []
    done = 0
    with ProcessPoolExecutor(max_workers=max(1, args.workers)) as ex:
        futures = {ex.submit(_run_one, (s, args.gens, args.base_budget)): s for s in seeds}
        for fut in futures:
            seed = futures[fut]
            try:
                payload = fut.result()
            except Exception as exc:  # noqa: BLE001 - report, do not hide
                failures.append({"seed": seed, "error": f"{type(exc).__name__}: {exc}"})
                print(f"  seed {seed}: ERROR {type(exc).__name__}: {exc}", flush=True)
                continue
            _write_atomic(out / f"seed_{seed}.json", payload)
            done += 1
            summary = payload["arms"]["FULL_RECURSIVE_META"]["summary"]
            print(f"  seed {seed}: all={summary['final_all_solve_rate']:.4f} "
                  f"inv={summary['inventor_only_solve_rate']:.4f} "
                  f"xfer={summary['transfer_dynamic_rate']:.4f} "
                  f"inventions={summary['inventions_admitted']} "
                  f"ops={summary['eval_ops_total']} wall={payload['wall_s_all_arms']:.1f}s", flush=True)

    manifest["finished_utc"] = _now()
    manifest["wall_s_total"] = round(time.time() - t0, 1)
    manifest["seeds_written"] = done
    manifest["failures"] = failures
    manifest["complete"] = (done == len(seeds) and not failures)
    _write_atomic(out / "RUN_MANIFEST.json", manifest)

    print(f"\nwrote {done}/{len(seeds)} seed files to {out} in {manifest['wall_s_total']}s")
    if failures:
        print("FAILURES:")
        for f in failures:
            print(" ", f)
        return 2
    return 0


def _git_commit() -> str | None:
    try:
        return subprocess.check_output(
            ["git", "-C", str(ROOT), "rev-parse", "HEAD"], stderr=subprocess.DEVNULL, text=True
        ).strip()
    except Exception:  # noqa: BLE001
        return None


if __name__ == "__main__":
    raise SystemExit(main())
