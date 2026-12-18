# CAIN-42 public engine audit and clean-room build test

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · SECOND-ORDER RSI: NOT ESTABLISHED · MULTI-GENERATIONAL COMPOUNDING: NOT ESTABLISHED · LEVEL E: NOT ESTABLISHED**

External verification so far: **Amanda** (signed, paid offline review: 165 checks across 100 repositories; a review, not a re-run) · **Darla Brown** (signed reproduction of the frozen KSR-81R engine, 14 of 14 main checks, attestation 11/11; independence self-declared). **Independent scientific replication of RSI: not obtained.**

Audit date: 18 December 2026 (UTC). Written by a CAIN team agent session (b1993f). **This is an internal audit, not an independent one.**

Three separate things should not be confused:

* Source code you can read is not an independent scientific replication.
* An engine reproduction is not evidence that RSI works.
* A passing test suite is not proof of AGI.

---

## 1. Which CAIN engine is public?

There is no single public "CAIN engine". There are three kinds of code:

| What | Where | Public? | Licence |
|---|---|---|---|
| **CAIN-42 production runtime** (Byzantine trust fabric, governed execution runtime, governed memory) | `cainstudio/Cain-42` | **No (private)** | n/a |
| **KSR-81R research engine** (the 16-arm invention / meta-improvement engine behind the KSR-81R result) | `cainstudio/cain-43-independent-reproduction` → `cain/ksr81r/` (6 modules + `cain/__init__.py`) | **Yes** | Research Reproduction License v1.0: non-commercial use, reproduction only. **Not an open-source licence.** |
| Same KSR-81R engine **plus its original runner and analysis** (`run_confirm.py`, `analyze.py`, `preregister.py`, `pilot.py`, …) | `cainstudio/cain42-external-replication-kit-2026-12-14` → `cain/ksr81r/` (commit `37fc406`; files added in `6e3a01a`, 14 Dec 2026) | **Yes** | **Apache-2.0** (repository LICENSE and NOTICE; no per-file override) |
| Per-study research code (HDA-1/Stream V2, SELFMOD-1, INF-1, V10–V14, SEQREC, SCI-1, PROOFOPT-1, …) | one repository per study; 933 of 956 public repositories contain Python | Mostly yes | Mixed: Apache-2.0, unlicensed, or a study-specific licence |

**Canonical public engine for independent verification:** `cainstudio/cain-43-independent-reproduction`, commit **`c65c37afa1ba1fd5d9639f6cc711c63335f06b90`** (main, 16 Dec 2026). Engine directory `cain/ksr81r/`; engine snapshot first committed in `55dc3ea` (8 Dec 2026) and unchanged since.

### Licence conflict (needs an owner decision)
The six KSR-81R engine files are **byte-identical** in two public repositories under two different licences: a non-commercial licence in `cain-43-independent-reproduction`, and Apache-2.0 in `cain42-external-replication-kit-2026-12-14`. `NOTICE.md` in the first repository also says "the canonical engine … remain[s] private", but the canonical files, including the original runner, are public in the second. This audit changes neither licence. Which licence applies is a legal question for FIRME AI CORPORATION.

## 2. Source-to-preregistration identity (KSR-81R)

SHA-256 of each engine file, compared across four places:

| File | Preregistration `source_sha256` (sealed) | `cain-43-independent-reproduction` | `cain42-external-replication-kit` | `cain42-hda1-stream-v2-rsi-evidence` | Private canonical `cain-42-ksr81r-autonomous-invention@0307315` |
|---|---|---|---|---|---|
| `__init__.py` | d0ee5c4b… | MATCH | MATCH | absent | MATCH |
| `diagnosis.py` | 5062323e… | MATCH | MATCH | MATCH | MATCH |
| `domains.py` | 043b0ac2… | MATCH | MATCH | MATCH | MATCH |
| `engine.py` | 662e4725… | MATCH | MATCH | MATCH | MATCH |
| `meta.py` | a4c2b4ef… | MATCH | MATCH | MATCH | MATCH |
| `micro_ir.py` | f370e652… | MATCH | MATCH | MATCH | MATCH |
| `run_confirm.py` (original runner) | 6368d1b9… | **not shipped** (replaced by `engine/run_frozen.py`) | MATCH | absent | MATCH |

**Conclusion:** the public engine is the exact code the preregistration pinned. That code produced the sealed KSR-81R record.

**Documented difference:** `cain-43-independent-reproduction` runs the engine through a new 205-line runner, `engine/run_frozen.py`, not the original 856-line `run_confirm.py`. Both call the same entry point, `engine.run_arm_for_seed(seed, arm, gens, base_budget)`, for every arm in `engine.ARMS`. The new runner also forces `PYTHONHASHSEED=0`, which the original did not. That is why the `SHUFFLED_FAILURE_MEMORY` arm differs on seeds 1001 and 1016 (section 4). Statistics are recomputed by a separate `evaluator/independent_evaluator.py`, not by the original `analyze.py`/`run_confirm.py` code.

## 3. Build and dependency inventory

* Language: Python ≥ 3.10, **standard library only** (`environment/requirements.txt` lists no packages; `cryptography>=42` is optional, used only to sign or verify an attestation).
* No GPU, no network at run time, no API key, no model weights, no dataset download. Task generators are inside `domains.py`.
* There is nothing to compile: "build" means building the documented container, `environment/Dockerfile` (`python:3.12.7-slim-bookworm`, non-root user `researcher`, `PYTHONHASHSEED=0`).
* Build instructions are in `docs/INSTALL_LINUX_X86_64.md`, `INSTALL_ARM64.md`, `INSTALL_TERMUX.md` and `INSTALL_CONTAINER.md`, plus `Makefile` (`verify`, `verify-package`, `smoke`, `full`, `test`).

## 4. Clean-room build test (measured, 18 Dec 2026)

**Environment.** Fresh `git clone` of commit `c65c37a` (no local changes). Image built from the repository's own Dockerfile: `sha256:f7558eedb72bc8c6fc7076ba94de2eb2ead95ab31668250b8d6d68da2d7ff395`. Inside it: Python 3.12.7, x86_64, uid 10001 with an empty home, 3 pip packages (pip/setuptools/wheel only), no credential environment variables. The container ran with **`--network none`**, 700 MB memory and 2 CPUs. The host was an Intel Xeon (Skylake), 2 vCPU, 3.3 GB RAM, Linux 7.0.0, shared with other services.

| Step | Command | Result | Time |
|---|---|---|---|
| Image build | `docker build -f environment/Dockerfile .` | OK | 10.4 s (base image already cached) |
| Frozen-artifact integrity | `python evaluator/verify_frozen.py` | **10/10 PASS**: engine hashes, sealed manifest (66 entries), Merkle root `b1b436f131f69e78`, prereg lock, 40 raw seeds | 1.06 s |
| Package integrity | `sha256sum -c spec/PACKAGE_MANIFEST.sha256` | **PASS** | 0.53 s |
| **Full run** | `python engine/run_frozen.py --workers 2` (40 seeds × 16 arms × 10 generations) | 40/40 seeds written, no failures | **14 min 01 s** (engine wall 839.9 s) |
| Independent evaluator | `python evaluator/independent_evaluator.py` | **REPRODUCED**: primary claims 14/14, structural 2/2, sealed statistics MATCH, determinism 0 mismatches over 40 seeds on the 15 deterministic arms | 2.0 s |
| Adversarial suite | `python evaluator/adversarial_tests.py` | **11/11 PASS** | 7.2 s |
| `verify_cain42_external.py` (the "60-second" check in the README banner) | `python -I verify_cain42_external.py` | **FAIL offline**: `URLError … name resolution`. It downloads from GitHub, so it is not an offline verifier. | 1.1 s |

**Disclosed deviation, as documented beforehand:** the `SHUFFLED_FAILURE_MEMORY` arm (a secondary null control) shows 6 deviations on seeds 1001 and 1016. For example, `final_all_solve_rate` was 0.7333 reproduced against 0.6000 sealed, which is outside its 0.1 tolerance. The sealed record was produced without a fixed hash seed. That arm is in no primary claim, and the same 6 deviations appear in the internal clean-room test of 8 Dec and in Darla Brown's run.

**Outside the container (host, `python3 -I`):** a fresh clone took 0.79 s, then `verify_frozen.py` plus `sha256sum -c` took **0.47 s** (wall clock, measured). **The 30-second target is met for the integrity check.** This is an integrity check only. It is not a reproduction.

**Commit recording defect:** `RUN_MANIFEST.json` records `"git_commit": null` for runs inside the container, because the slim image has no `git` binary. Container users must record the commit themselves; fix by passing it in as an environment variable or label.

### Tamper tests (run separately from the shipped suite)
| Tamper | `verify_frozen.py` | `sha256sum -c PACKAGE_MANIFEST` |
|---|---|---|
| One byte appended to `cain/ksr81r/meta.py` | REJECT (rc 1) | REJECT |
| Raw seed file `seed_1017.json` deleted | REJECT (manifest, Merkle, 39/40) | REJECT |
| One number changed in `KSR81R_STATISTICS.json` | REJECT | REJECT |
| `STATUS.json` counter raised to 1 | **accepted (rc 0)**: `STATUS.json` is not checked | REJECT |
| An extra, unlisted file added | accepted | **accepted**: checksum lists cannot see added files |

**Conclusion:** the quick check must run **both** commands; `verify_frozen.py` alone misses edits to `STATUS.json` and the documentation. Neither command detects added files.

Raw outputs: SHA-256 of the evaluation file `ece7e3da…ba247c`; of all 40 seed files concatenated in name order, `ba618e97…b233e` (per-file sums in `cleanroom_logs/RAW_OUTPUT_SHA256SUMS.txt`).

## 5. Source → evidence traceability

| Result | Source that produced it | Public? | Pinned by hash before the run? | Re-executed from a clean clone? |
|---|---|---|---|---|
| **KSR-81R** confirmatory (14/14 primary) | `cain/ksr81r` @ prereg `source_sha256` | Yes (two repos, section 1) | **Yes** (preregistration, sealed) | **Yes**: this audit (40/40, REPRODUCED); Darla Brown (signed); internal 8 Dec |
| **KSR-81R correction / KSR-143R** (+0.0433, below the 0.05 bar) | reported in `cain42-agi-rsi-superorganism-evidence-2026-12-14/corrections-2026-12-15/README.md` §3 | **Report public; this audit found no public run code** (GitHub code search for `KSR-143R` / `ksr143` across cainstudio returned only reports and registries) | Not found | **No.** This is the result that decides the second-order claim, and it cannot be re-run from public files today. |
| KSR-84R engine replay (8 seeds) | `cain42-ksr81r-engine-replay` | Runner public; the **engine directory is not in that repository** and its README calls the private repository "published" | Same engine hashes | Not runnable from a clean clone of that repository alone |
| HDA-1 / Stream V2 | `cain42-hda1-stream-v2-rsi-evidence@b18e5ba` | Yes (uses the same KSR-81R engine files: MATCH) | Frozen (8 files, RFC 3161) | Stream V2: 90/90 rows identical (internal, 17 Dec, atlas R-03; `reproduce.sh` points at a wrong path) |
| SELFMOD-1, INF-1 | `CAIN-42-PROJECT-GENESIS-INFINITY` (`selfmod/`, `inf1/`) | Yes (no LICENSE file) | Per atlas R-07/R-08 | Scored from raw rows (internal); engines not re-run by this audit |
| IMPROVER-1 | `cain42-improver-1-self-improvement-test@e3a298f` | 6 Python files | Per atlas R-05 | Not re-run by this audit |

The full claim-by-claim map is in the evidence atlas (`cain42-rsi-evidence-atlas`, `research/RSI_EVIDENCE_REGISTER.md`, rows R-01 to R-14). This audit re-executed **only KSR-81R**.

## 6. What remains private or external

* The CAIN-42 production runtime (`Cain-42`) and its cluster/consensus code: private.
* The private canonical KSR-81R repository (`cain-42-ksr81r-autonomous-invention`): private, but its `src/` engine files are byte-identical to the public copies.
* Signing keys behind the OMEGA seals: private, correctly. Seals prove who sealed a file, not that its result is true.
* Darla Brown's raw bundle (zip, seed JSONs, `EVALUATION.json`, logs, Termux patch) is **not yet on Zenodo**. Only `ATTESTATION.json` and the digest are there.
* No component of the KSR-81R run depends on an external service.

## 7. What an unaffiliated engineer can verify today

| Can verify | How | Measured |
|---|---|---|
| Integrity of the frozen engine and sealed record | `python3 -I evaluator/verify_frozen.py && sha256sum -c spec/PACKAGE_MANIFEST.sha256` (on macOS: `shasum -a 256 -c`) | 0.47 s after the clone |
| That the public engine is the preregistered engine | compare `spec/ENGINE_SHA256.json` with `data/sealed/KSR81R_PREREGISTRATION.json → source_sha256` | section 2 |
| Re-run KSR-81R end to end, offline, without GPU or credentials | `make full` or the four Quickstart commands | 14 min on 2 vCPU |
| That the evaluator rejects tampering | `python3 evaluator/adversarial_tests.py` | 11/11, 7 s |

## 8. What remains unverified

* **Any independent scientific replication of RSI.** Not obtained. Re-running this engine is not one.
* The second-order claim. After the 15 Dec correction it is **NOT ESTABLISHED** (+0.0433 at equal compute, below the 0.05 bar). A successful engine reproduction confirms the numbers, including that shortfall.
* The KSR-143R correction run itself: its code was not found publicly, so it was not re-executed.
* Every study other than KSR-81R, from a clean clone (not re-executed here).
* Independence of the one signed engine reproduction is **self-declared** only.

## 9. Work still required

1. **Licence:** settle which licence governs `cain/ksr81r/*`, and correct `NOTICE.md` ("canonical engine remains private") and the KSR-84R README ("published engine" pointing at a private repository). Owner decision.
2. Replace or relabel `verify_cain42_external.py`: it needs network access and must not be presented as the offline quick check.
3. Make the quick check one script that runs both integrity commands and fails on any non-zero exit (for example `VERIFY_QUICK.sh`). Consider listing unexpected files as well.
4. Record the commit inside container runs (install git or pass `GIT_COMMIT`).
5. `STATUS.json` still says `independent_live_engine_reproductions: 0` while the README counts 1 signed. Reconcile the two without editing frozen files.
6. **Publish the KSR-143R run code, seeds and raw rows** with a clean-clone runner. KSR-143R is the correction that decides the second-order claim, and it cannot be re-run from public files today.
7. Invite an outside group to re-implement the experiment from the preregistration alone, without using `cain/ksr81r`. That would be a scientific replication.
