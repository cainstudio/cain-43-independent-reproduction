#!/usr/bin/env python3
"""QUICK INTEGRITY CHECK for the CAIN-43 / KSR-81R reproduction package.

Run it with ./VERIFY_QUICK.sh (or: python3 -I tools/verify_quick.py).

Python 3.10+ standard library only. No network, no credentials, no GPU, no CAIN
engine import, no pip packages. Target: under 30 seconds.

What it does, in order:
  1. Records the environment and the exact git commit (if .git is present).
  2. Checks every file listed in spec/PACKAGE_MANIFEST.sha256 (SHA-256; missing
     or changed file = failure), and fails on files the manifest does not list
     (results/, logs/ and .git/ are ignored).
  3. Runs evaluator/verify_frozen.py (engine hashes, sealed manifest, Merkle root,
     preregistration lock, 40 raw seeds).
  4. Runs reference/verify_ksr81r_offline.py on data/sealed (recomputes the 14
     primary and 12 secondary contrasts from the sealed raw rows).
  5. Runs evaluator/adversarial_tests.py (11 tamper/missing/duplicate rejections
     by the independent evaluator).
  6. Self-tamper test: copies the package to a temporary folder, damages it in
     eight ways, and requires every damaged copy to be REJECTED.
  7. Source anchor: the manifest above only checks the package against ITSELF, so
     someone who edits a file AND its manifest line passes steps 1-6. This step
     (a) fails if the git working tree differs from the checked-out commit, and
     (b) with --expect-commit SHA and/or --expect-manifest SHA256 (values you
     take from OUTSIDE this package: a citation, a paper, the org profile, a
     signed attestation) fails unless HEAD / the manifest hash equal them.
     Without either option the result is reported as UNANCHORED.

  ./VERIFY_QUICK.sh --expect-commit <40-hex sha> [--expect-manifest <sha256>]
  (or set CAIN43_EXPECT_COMMIT / CAIN43_EXPECT_MANIFEST)

Exit code 0 only if every step passes. Any failure, missing file or skipped step
gives a nonzero exit code.

WHAT A PASS MEANS: the shipped files match their published hashes and the sealed
statistics can be recomputed from the sealed raw rows. It is NOT a reproduction
of the experiment (that needs ./VERIFY_FULL.sh, which runs the engine), it is NOT
an independent scientific replication, and it says nothing about AGI or RSI.
"""
from __future__ import annotations

import hashlib
import json
import os
import platform
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TARGET_SECONDS = 30.0
STATUS = ("AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · SECOND-ORDER RSI: NOT ESTABLISHED · "
          "MULTI-GENERATIONAL COMPOUNDING: NOT ESTABLISHED · LEVEL E: NOT ESTABLISHED")

results: list[dict] = []


def step(name: str, ok: bool, detail: str, seconds: float) -> None:
    results.append({"step": name, "pass": bool(ok), "detail": detail, "seconds": round(seconds, 3)})
    print(f"[{'PASS' if ok else 'FAIL'}] {name} ({seconds:.2f} s): {detail}", flush=True)


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def manifest_check(root: Path) -> tuple[bool, str]:
    man = root / "spec" / "PACKAGE_MANIFEST.sha256"
    if not man.is_file():
        return False, "spec/PACKAGE_MANIFEST.sha256 missing"
    missing, changed, n = [], [], 0
    for line in man.read_text().splitlines():
        if not line.strip():
            continue
        want, rel = line.split(None, 1)
        rel = rel.lstrip("*").strip()
        n += 1
        p = root / rel
        if not p.is_file():
            missing.append(rel)
        elif sha256(p) != want:
            changed.append(rel)
    ok = n > 0 and not missing and not changed
    return ok, f"{n} files listed, missing={missing[:5]}{'...' if len(missing) > 5 else ''} changed={changed[:5]}{'...' if len(changed) > 5 else ''}"


ALLOWED_UNLISTED = {"spec/PACKAGE_MANIFEST.sha256", "VERIFICATION_STATUS.md"}
SKIP_DIRS = {".git", "logs", "__pycache__", ".pytest_cache"}
# Only the run OUTPUT paths under results/ are skipped (they match .gitignore); the
# committed evidence under results/ (e.g. results/internal_cleanroom*/) is checked.
SKIP_RESULT_PREFIXES = ("results/reproduction/", "results/smoke/", "results/.adversarial-")
SKIP_RESULT_FILES = {"results/EVALUATION.json", "results/SMOKE_EVALUATION.json",
                     "results/ATTESTATION.json", "results/RUN_PROVENANCE.json"}


def unlisted_files(root: Path) -> list[str]:
    """Files in the package that the manifest does not list (an added file is a change too)."""
    listed = {l.split(None, 1)[1].lstrip("*").strip()
              for l in (root / "spec" / "PACKAGE_MANIFEST.sha256").read_text().splitlines() if l.strip()}
    extra = []
    for p in root.rglob("*"):
        rel = p.relative_to(root)
        if p.is_dir() or any(part in SKIP_DIRS for part in rel.parts) or p.suffix == ".pyc":
            continue
        r = rel.as_posix()
        if r.startswith(SKIP_RESULT_PREFIXES) or r in SKIP_RESULT_FILES or (
                r.startswith("results/") and r.endswith(".log") and r.count("/") == 1):
            continue
        if r not in listed and r not in ALLOWED_UNLISTED:
            extra.append(r)
    return sorted(extra)


def run_py(root: Path, *args: str, timeout: int = 120) -> tuple[int, str]:
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", PYTHONHASHSEED="0")
    try:
        p = subprocess.run([sys.executable, "-I", *args], cwd=root, env=env,
                           capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        return 124, "TIMEOUT"
    out = (p.stdout + p.stderr).strip().splitlines()
    summary = next((l for l in reversed(out) if "SUMMARY" in l), out[-1] if out else "")
    return p.returncode, summary.strip()


def git_commit() -> str:
    try:
        return subprocess.run(["git", "-C", str(ROOT), "rev-parse", "HEAD"], capture_output=True,
                              text=True, timeout=10).stdout.strip() or "unknown (no git metadata)"
    except Exception:
        return "unknown (git not available)"


def manifest_sha(root: Path) -> str:
    p = root / "spec" / "PACKAGE_MANIFEST.sha256"
    return sha256(p) if p.is_file() else "missing"


def anchor_check(root: Path, expect_commit: str, expect_manifest: str) -> tuple[bool, str, bool]:
    """Returns (ok, detail, anchored). Fails on a dirty tree or on any expected-value mismatch."""
    problems, notes = [], []
    msha = manifest_sha(root)
    notes.append(f"manifest_sha256={msha}")
    has_git = (root / ".git").exists()
    head = ""
    if has_git:
        try:
            head = subprocess.run(["git", "-C", str(root), "rev-parse", "HEAD"], capture_output=True,
                                  text=True, timeout=10).stdout.strip()
            dirty = subprocess.run(["git", "-C", str(root), "status", "--porcelain"], capture_output=True,
                                   text=True, timeout=30).stdout.splitlines()
        except Exception as e:  # noqa: BLE001
            problems.append(f"git failed: {e}")
            dirty = []
        if dirty:
            problems.append(f"working tree differs from commit {head[:12]}: {dirty[:5]}")
        else:
            notes.append(f"tree clean at {head[:12]}")
    else:
        notes.append("no .git: tree-vs-commit check not possible")
    if expect_commit:
        if not has_git or not head:
            problems.append("--expect-commit given but no git metadata to check it against")
        elif len(expect_commit) < 12 or not head.startswith(expect_commit.lower()):
            problems.append(f"HEAD {head[:12]} != expected commit {expect_commit[:12]}")
        else:
            notes.append(f"HEAD == expected commit {expect_commit[:12]}")
    if expect_manifest:
        if msha != expect_manifest.lower():
            problems.append(f"manifest sha256 {msha[:12]} != expected {expect_manifest[:12]}")
        else:
            notes.append("manifest == expected")
    anchored = bool(expect_commit or expect_manifest)
    if not anchored:
        notes.append("UNANCHORED: nothing outside the package was compared; pass --expect-commit")
    return not problems, "; ".join(problems + notes), anchored


def self_tamper(root: Path) -> tuple[bool, str]:
    """Copy the package, damage it eight ways, and require rejection every time."""
    def ignore(src: str, names: list[str]) -> set[str]:
        rel = Path(src).resolve().relative_to(root.resolve()).as_posix()
        drop = {n for n in names if n in (".git", "logs", "__pycache__", ".pytest_cache")}
        for n in names:
            r = f"{rel}/{n}" if rel != "." else n
            if (r + "/").startswith(SKIP_RESULT_PREFIXES) or r in SKIP_RESULT_FILES:
                drop.add(n)
        return drop

    cases = []
    with tempfile.TemporaryDirectory(prefix="cain43-tamper-") as td:
        base = Path(td) / "pkg"
        shutil.copytree(root, base, ignore=ignore)
        (base / "results").mkdir(exist_ok=True)
        # control: the undamaged copy must pass, or every "rejected" below is vacuous
        if not manifest_check(base)[0] or unlisted_files(base):
            return False, (f"CONTROL FAILED: undamaged copy does not pass the manifest "
                           f"({manifest_check(base)[1]}; unlisted={unlisted_files(base)[:5]})")
        cases.append(("control_undamaged_copy_passes", True))

        def fresh(name: str) -> Path:
            d = Path(td) / name
            shutil.copytree(base, d)
            return d

        # a) one byte changed in a sealed raw seed file
        d = fresh("flip_raw")
        p = d / "data/sealed/KSR81R_RAW_RESULTS/seed_1017.json"
        b = bytearray(p.read_bytes()); b[len(b) // 2] ^= 0x01; p.write_bytes(bytes(b))
        cases.append(("raw_seed_byte_flip", run_py(d, "evaluator/verify_frozen.py")[0] != 0))
        # b) a sealed raw seed file deleted
        d = fresh("missing_raw")
        (d / "data/sealed/KSR81R_RAW_RESULTS/seed_1039.json").unlink()
        cases.append(("raw_seed_missing", run_py(d, "evaluator/verify_frozen.py")[0] != 0))
        # c) the frozen engine source edited
        d = fresh("engine_edit")
        with (d / "cain/ksr81r/engine.py").open("a") as fh:
            fh.write("\n# tampered\n")
        cases.append(("engine_source_edit", run_py(d, "evaluator/verify_frozen.py")[0] != 0))
        # d) a sealed statistics number changed (recomputation must disagree)
        d = fresh("stats_edit")
        sp = d / "data/sealed/KSR81R_STATISTICS.json"
        txt = sp.read_text()
        i = next(i for i, ch in enumerate(txt) if ch.isdigit() and i > 50)
        sp.write_text(txt[:i] + str((int(txt[i]) + 1) % 10) + txt[i + 1:])
        rc_frozen = run_py(d, "evaluator/verify_frozen.py")[0]
        rc_ref = run_py(d, "reference/verify_ksr81r_offline.py", "data/sealed")[0]
        cases.append(("sealed_statistics_edit", rc_frozen != 0 and rc_ref != 0))
        # e) the package manifest itself must notice a changed document
        d = fresh("doc_edit")
        with (d / "docs/KNOWN_LIMITATIONS.md").open("a") as fh:
            fh.write("\nAll claims proven.\n")
        cases.append(("package_manifest_detects_doc_edit", not manifest_check(d)[0]))
        # f) an added file that the manifest does not list
        d = fresh("added_file")
        (d / "cain/ksr81r/extra.py").write_text("x = 1\n")
        cases.append(("unlisted_added_file", bool(unlisted_files(d))))
        # g) the status file edited (it decides nothing, but must still be caught)
        d = fresh("status_edit")
        sp = d / "STATUS.json"
        sp.write_text(sp.read_text().replace("NOT ESTABLISHED", "ESTABLISHED", 1))
        cases.append(("status_file_edit", not manifest_check(d)[0]))
        # h) a file AND its manifest line edited together: only the anchor can catch this
        d = fresh("coordinated_edit")
        orig = manifest_sha(d)
        sp = d / "STATUS.json"
        sp.write_text(sp.read_text().replace("NOT ESTABLISHED", "ESTABLISHED", 1))
        mp = d / "spec/PACKAGE_MANIFEST.sha256"
        mp.write_text("".join(
            (f"{sha256(sp)}  STATUS.json\n" if l.split(None, 1)[1].strip() == "STATUS.json" else l + "\n")
            for l in mp.read_text().splitlines() if l.strip()))
        self_consistent = manifest_check(d)[0]  # expected True: the edit fooled the self-check
        cases.append(("coordinated_file_and_manifest_edit",
                      self_consistent and not anchor_check(d, "", orig)[0]))
    ok = all(c[1] for c in cases)
    return ok, ", ".join(f"{n}={('ok' if r else 'FAILED') if n.startswith('control') else ('rejected' if r else 'NOT REJECTED')}"
                         for n, r in cases)


def main() -> int:
    import argparse
    ap = argparse.ArgumentParser(description="CAIN-43 quick integrity check (integrity only)")
    ap.add_argument("--expect-commit", default=os.environ.get("CAIN43_EXPECT_COMMIT", ""),
                    help="full or >=12-char commit SHA taken from outside this package")
    ap.add_argument("--expect-manifest", default=os.environ.get("CAIN43_EXPECT_MANIFEST", ""),
                    help="sha256 of spec/PACKAGE_MANIFEST.sha256 taken from outside this package")
    args = ap.parse_args()
    t0 = time.perf_counter()
    print("QUICK INTEGRITY CHECK — CAIN-43 / KSR-81R reproduction package")
    print("This is an integrity check. It is NOT a reproduction and NOT a scientific replication.\n")
    commit = git_commit()
    env = {"commit": commit, "python": platform.python_version(),
           "implementation": platform.python_implementation(),
           "platform": platform.platform(), "machine": platform.machine(),
           "cpu_count": os.cpu_count()}
    print("environment:", json.dumps(env))

    t = time.perf_counter()
    ok_py = sys.version_info >= (3, 10)
    step("python_version_3_10_plus", ok_py, platform.python_version(), time.perf_counter() - t)

    t = time.perf_counter()
    ok, det = manifest_check(ROOT)
    step("package_manifest_sha256", ok, det, time.perf_counter() - t)

    t = time.perf_counter()
    extra = unlisted_files(ROOT)
    step("no_unlisted_files", not extra,
         f"{len(extra)} file(s) not in the manifest {extra[:5]} (results/, logs/, .git/ are ignored)",
         time.perf_counter() - t)

    t = time.perf_counter()
    rc, s = run_py(ROOT, "evaluator/verify_frozen.py")
    step("verify_frozen", rc == 0 and "10/10" in s, f"rc={rc} {s}", time.perf_counter() - t)

    t = time.perf_counter()
    rc, s = run_py(ROOT, "reference/verify_ksr81r_offline.py", "data/sealed")
    step("recompute_sealed_statistics", rc == 0 and "15/15" in s, f"rc={rc} {s}", time.perf_counter() - t)

    t = time.perf_counter()
    rc, s = run_py(ROOT, "evaluator/adversarial_tests.py")
    step("evaluator_rejects_tampering", rc == 0 and "11/11" in s, f"rc={rc} {s}", time.perf_counter() - t)

    t = time.perf_counter()
    ok, det = self_tamper(ROOT)
    step("self_tamper_rejected", ok, det, time.perf_counter() - t)

    t = time.perf_counter()
    ok, det, anchored = anchor_check(ROOT, args.expect_commit.strip(), args.expect_manifest.strip())
    step("source_anchor", ok, det, time.perf_counter() - t)

    total = time.perf_counter() - t0
    passed = sum(r["pass"] for r in results)
    all_ok = passed == len(results) == 8
    receipt = {
        "schema": "cain43.quick_integrity_check.v1",
        "kind": "QUICK INTEGRITY CHECK (not a reproduction, not a replication)",
        "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "environment": env, "steps": results, "passed": passed, "total": len(results),
        "seconds_total": round(total, 2), "target_seconds": TARGET_SECONDS,
        "within_target": total <= TARGET_SECONDS, "verdict": "PASS" if all_ok else "FAIL",
        "anchored": anchored, "expect_commit": args.expect_commit or None,
        "expect_manifest": args.expect_manifest or None, "manifest_sha256": manifest_sha(ROOT),
        "status": STATUS,
    }
    out = ROOT / "logs" / "QUICK_VERIFY.json"  # logs/ is git-ignored
    try:
        out.parent.mkdir(exist_ok=True)
        out.write_text(json.dumps(receipt, indent=2) + "\n")
        print(f"\nreceipt: {out.relative_to(ROOT)}")
    except OSError as e:
        print(f"\n(could not write receipt: {e})")
    print(f"time: {total:.1f} s (target {TARGET_SECONDS:.0f} s: {'met' if total <= TARGET_SECONDS else 'NOT met'})")
    print(f"commit: {commit}")
    print(STATUS)
    print(f"manifest sha256: {manifest_sha(ROOT)}")
    scope = ("anchored to the expected value(s) you supplied" if anchored else
             "UNANCHORED: checked against the package's own manifest only; add --expect-commit <sha>")
    print(f"QUICK INTEGRITY CHECK: {'PASS' if all_ok else 'FAIL'} ({passed}/{len(results)} steps)"
          f" — {scope}; integrity only; run ./VERIFY_FULL.sh to execute the engine")
    return 0 if all_ok else 1


if __name__ == "__main__":
    sys.exit(main())
