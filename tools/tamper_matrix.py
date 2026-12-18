#!/usr/bin/env python3
"""TAMPER MATRIX: damage git clones of this package and require the quick check to reject each.

  python3 -I tools/tamper_matrix.py            # about 2 minutes, offline after clone, stdlib only

The expected commit is HEAD of the clone you start from, and the expected manifest
hash is its spec/PACKAGE_MANIFEST.sha256. In real use these two values must come from
OUTSIDE the package (a citation, the org profile, a signed attestation).

A case counts as REJECTED only if VERIFY_QUICK exits nonzero AND the step that is
supposed to catch it is reported FAIL in the receipt. A clean control clone must PASS
first, or the whole matrix fails (a checker that rejects everything proves nothing).
Writes logs/TAMPER_MATRIX.json. Exit 0 only if the control passes and every case is rejected.
"""
from __future__ import annotations

import hashlib, json, subprocess, sys, tempfile, time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GIT = ["git", "-c", "user.name=tamper", "-c", "user.email=tamper@invalid", "-c", "commit.gpgsign=false"]


def sh(cwd: Path, *cmd: str) -> None:
    subprocess.run(list(cmd), cwd=cwd, check=True, capture_output=True)


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def reman(d: Path, rel: str) -> None:
    """Make the manifest agree with an edited file (the 'coordinated' attacker)."""
    mp = d / "spec/PACKAGE_MANIFEST.sha256"
    lines = []
    for l in mp.read_text().splitlines():
        if l.strip() and l.split(None, 1)[1].strip() == rel:
            l = f"{sha(d / rel)}  {rel}"
        lines.append(l)
    mp.write_text("\n".join(lines) + "\n")


def edit(d: Path, rel: str, old: str, new: str) -> None:
    p = d / rel
    t = p.read_text()
    assert old in t, (rel, old)
    p.write_text(t.replace(old, new, 1))


def commit(d: Path) -> None:
    sh(d, *GIT, "commit", "-qam", "tamper")


SEED = "data/sealed/KSR81R_RAW_RESULTS/seed_1017.json"
RUNMAN = "results/internal_cleanroom/reproduction/RUN_MANIFEST.json"
CASES = {
    # name: (mutation, steps that must FAIL (any of))
    "modified_source_file": (lambda d: edit(d, "cain/ksr81r/engine.py", "\n", "\n# x\n"),
                             {"package_manifest_sha256", "verify_frozen", "source_anchor"}),
    "modified_result_file": (lambda d: edit(d, SEED, "0", "1"),
                             {"package_manifest_sha256", "verify_frozen", "source_anchor"}),
    "modified_status_file": (lambda d: edit(d, "STATUS.json", "NOT ESTABLISHED", "ESTABLISHED"),
                             {"package_manifest_sha256", "source_anchor"}),
    "status_file_and_manifest_coordinated": (
        lambda d: (edit(d, "STATUS.json", "NOT ESTABLISHED", "ESTABLISHED"), reman(d, "STATUS.json")),
        {"source_anchor"}),
    "modified_manifest_line": (lambda d: edit(d, "spec/PACKAGE_MANIFEST.sha256", "a", "b"),
                               {"package_manifest_sha256", "source_anchor"}),
    "missing_evidence_file": (lambda d: (d / SEED).unlink(),
                              {"package_manifest_sha256", "verify_frozen", "source_anchor"}),
    "unexpected_extra_file": (lambda d: (d / "results/internal_cleanroom/extra.json").write_text("{}\n"),
                              {"no_unlisted_files", "source_anchor"}),
    "verifier_script_and_manifest_coordinated": (
        lambda d: (edit(d, "evaluator/adversarial_tests.py", "\n", "\n# weakened\n"),
                   reman(d, "evaluator/adversarial_tests.py")),
        {"source_anchor"}),
    "incorrect_run_metadata_committed": (
        lambda d: (edit(d, RUNMAN, '"seeds_written":40', '"seeds_written":41'), reman(d, RUNMAN), commit(d)),
        {"source_anchor"}),
    "wrong_source_commit": (lambda d: sh(d, *GIT, "commit", "-q", "--allow-empty", "-m", "other"),
                            {"source_anchor"}),
}


def quick(d: Path, commit_sha: str, man: str) -> tuple[int, dict]:
    p = subprocess.run([sys.executable, "-I", "tools/verify_quick.py", "--expect-commit", commit_sha,
                        "--expect-manifest", man], cwd=d, capture_output=True, text=True, timeout=300)
    try:
        rec = json.loads((d / "logs/QUICK_VERIFY.json").read_text())
    except (OSError, ValueError):
        rec = {}
    return p.returncode, rec


def main() -> int:
    t0 = time.time()
    head = subprocess.run(["git", "-C", str(ROOT), "rev-parse", "HEAD"], capture_output=True,
                          text=True).stdout.strip()
    man = sha(ROOT / "spec/PACKAGE_MANIFEST.sha256")
    rows, ok_all = [], True
    with tempfile.TemporaryDirectory(prefix="cain43-matrix-") as td:
        def clone(name: str) -> Path:
            d = Path(td) / name
            sh(Path(td), "git", "clone", "-q", "--no-hardlinks", str(ROOT), str(d))
            sh(d, "git", "checkout", "-q", head)
            return d
        d = clone("control")
        rc, rec = quick(d, head, man)
        control_ok = rc == 0 and rec.get("verdict") == "PASS"
        rows.append({"case": "CONTROL_clean_clone", "expect": "PASS", "rc": rc,
                     "result": "PASS" if control_ok else "FAIL", "ok": control_ok})
        ok_all &= control_ok
        print(f"{'ok ' if control_ok else 'BAD'} CONTROL_clean_clone rc={rc} -> {'PASS' if control_ok else 'FAIL'}")
        for name, (mutate, must) in CASES.items():
            d = clone(name)
            mutate(d)
            rc, rec = quick(d, head, man)
            failed = {s["step"] for s in rec.get("steps", []) if not s["pass"]}
            rejected = rc != 0 and rec.get("verdict") == "FAIL" and bool(failed & must)
            ok_all &= rejected
            rows.append({"case": name, "expect": "REJECTED", "rc": rc, "failed_steps": sorted(failed),
                         "must_fail_one_of": sorted(must), "ok": rejected})
            print(f"{'ok ' if rejected else 'BAD'} {name}: rc={rc} failed={sorted(failed)}")
    out = {"schema": "cain43.tamper_matrix.v1", "commit": head, "manifest_sha256": man,
           "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "seconds": round(time.time() - t0, 1),
           "rows": rows, "verdict": "PASS" if ok_all else "FAIL"}
    (ROOT / "logs").mkdir(exist_ok=True)
    (ROOT / "logs/TAMPER_MATRIX.json").write_text(json.dumps(out, indent=2) + "\n")
    n = sum(r["ok"] for r in rows)
    print(f"TAMPER MATRIX: {out['verdict']} ({n}/{len(rows)} rows as expected, {out['seconds']} s); logs/TAMPER_MATRIX.json")
    return 0 if ok_all else 1


if __name__ == "__main__":
    raise SystemExit(main())
