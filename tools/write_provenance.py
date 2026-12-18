#!/usr/bin/env python3
"""Write results/RUN_PROVENANCE.json for a VERIFY_FULL.sh run (stdlib only, offline).

Called by VERIFY_FULL.sh on exit, success or failure:
  python3 -I tools/write_provenance.py --start EPOCH --exit-status N --workers W

Records: repository URL, exact commit, whether the tree was clean, SHA-256 of the
engine, evaluator and verifier sources, OS, Python, dependencies (stdlib only:
the interpreter is recorded), hardware, seed set and configuration (from the run's
own RUN_MANIFEST.json), timestamps, runtime, a SHA-256 manifest of every output
file, the verdict and the exit status. The file is a record, not a verdict: it is
not trusted by any check in this package.
"""
from __future__ import annotations

import argparse, hashlib, json, os, platform, subprocess, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCE_GLOBS = ["cain/**/*.py", "engine/*.py", "evaluator/*.py", "reference/*.py", "tools/*.py",
                "VERIFY_QUICK.sh", "VERIFY_FULL.sh", "spec/*.json", "spec/PACKAGE_MANIFEST.sha256"]


def sha(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def git(*a: str) -> str:
    try:
        return subprocess.run(["git", "-C", str(ROOT), *a], capture_output=True, text=True,
                              timeout=20).stdout.strip()
    except Exception:  # noqa: BLE001
        return ""


def hardware() -> dict:
    hw = {"machine": platform.machine(), "cpu_count": os.cpu_count()}
    try:
        for line in Path("/proc/cpuinfo").read_text().splitlines():
            if line.startswith("model name"):
                hw["cpu_model"] = line.split(":", 1)[1].strip(); break
        for line in Path("/proc/meminfo").read_text().splitlines():
            if line.startswith("MemTotal"):
                hw["mem_total"] = line.split(":", 1)[1].strip(); break
    except OSError:
        pass
    return hw


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--start", type=int, required=True)
    ap.add_argument("--exit-status", type=int, required=True)
    ap.add_argument("--workers", default="")
    ap.add_argument("--out", default="results/RUN_PROVENANCE.json")
    a = ap.parse_args()
    end = int(time.time())
    srcs = sorted({p for g in SOURCE_GLOBS for p in ROOT.glob(g) if p.is_file()})
    out_dir = ROOT / "results" / "reproduction"
    outputs = {p.relative_to(ROOT).as_posix(): sha(p)
               for p in sorted(out_dir.rglob("*")) if p.is_file()} if out_dir.is_dir() else {}
    ev = ROOT / "results" / "EVALUATION.json"
    if ev.is_file():
        outputs["results/EVALUATION.json"] = sha(ev)
    run_manifest = {}
    rm = out_dir / "RUN_MANIFEST.json"
    if rm.is_file():
        try:
            d = json.loads(rm.read_text())
            run_manifest = {k: d.get(k) for k in ("experiment_id", "config", "seeds_written",
                                                  "failures", "complete", "hashseed")}
        except ValueError:
            run_manifest = {"error": "RUN_MANIFEST.json unreadable"}
    verdict = None
    if ev.is_file():
        try:
            verdict = json.loads(ev.read_text()).get("verdict")
        except ValueError:
            verdict = "UNREADABLE"
    rec = {
        "schema": "cain43.run_provenance.v1",
        "kind": "VERIFY_FULL.sh run record (engine reproduction of KSR-81R; not a scientific replication of RSI)",
        "repository_url": git("config", "--get", "remote.origin.url") or None,
        "commit": git("rev-parse", "HEAD") or None,
        "tree_clean_at_end": (git("status", "--porcelain", "--untracked-files=no") == "") if git("rev-parse", "HEAD") else None,
        "verifier_version": {"tools/verify_quick.py": sha(ROOT / "tools/verify_quick.py"),
                             "evaluator/independent_evaluator.py": sha(ROOT / "evaluator/independent_evaluator.py")},
        "source_sha256": {p.relative_to(ROOT).as_posix(): sha(p) for p in srcs},
        "os": platform.platform(), "python": platform.python_version(),
        "python_implementation": platform.python_implementation(), "python_executable": sys.executable,
        "dependencies": "Python standard library only (no pip packages)",
        "hardware": hardware(), "workers": a.workers,
        "run_manifest": run_manifest,
        "started_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(a.start)),
        "finished_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(end)),
        "runtime_s": end - a.start,
        "output_sha256": outputs, "output_files": len(outputs),
        "verdict": verdict, "exit_status": a.exit_status,
    }
    out = ROOT / a.out
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(rec, indent=2, sort_keys=True) + "\n")
    print(f"provenance: {a.out} (commit {rec['commit']}, exit {a.exit_status}, {len(outputs)} output files)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
