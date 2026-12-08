# Blocker matrix — why independent live reproduction was stuck at 0

**Investigated:** 2026-12-08, across `cainstudio/Cain-42`, the external review
ledger, `cain42-ksr81r-evidence`, `cain42-ksr81r-engine-replay`,
`cain-42-algorithmic-rsi-evidence`, `cain42-ksr92`, `cain42-ksr95`,
`cain42-ksr96`, `cain42-ksr107`, the KSR campaign repositories, the independent
review kit, the OMEGA registry, and the Hugging Face CAIN-42 Space.

The blocker was **not documentation alone**. It was a stack of source, licence,
packaging, determinism and participation blockers. The first four are now removed
for KSR-81R. The last one cannot be removed by engineering.

| # | Blocker | Evidence found | Effect on live reproduction | Status in this package | Residual risk |
|---|---|---|---|---|---|
| 1 | **Engine source withheld** | `IP_POLICY.md` rule 2 forbids `cain/ksr*` on any public repo. Public `cain42-ksr81r-evidence` states "implementation / engine source is proprietary and is not published here". Public `cain42-ksr81r-engine-replay` imports `cain.ksr81r` but does not ship it, so a clean clone cannot replay anything. | Decisive. An outsider could verify the record but could not execute the engine. This is why **live engine reproductions = 0**. | **Removed for KSR-81R.** Frozen snapshot shipped in `cain/ksr81r/` under a non-commercial Research Reproduction License. Canonical engine stays private. | The licence is not open source; redistribution is restricted to verbatim copies of this repository. |
| 2 | **Missing private evaluator / hidden scoring** | `KSR81R_REPRODUCE.md` says "Full End-to-End Re-Execution" but points at `cain/ksr81r/run_confirm.py` and an absolute `/root/cain-studio-platform` path. The original statistics and scoring live in the private platform. | An outsider could not independently score a rerun; they would have to trust vendor statistics. | **Removed.** `evaluator/independent_evaluator.py` is a separate implementation (own paired-t, CI, effect size, Holm) that imports no engine code. `verify_frozen.py` statically enforces that isolation. | The vendor statistics are still a comparison target, not an independent oracle. |
| 3 | **Missing standalone experiment configuration** | The confirmatory config (40 seeds, 16 arms, 10 gens, budget 260, hash seed) is scattered across `run_confirm.py`, `engine.py`, `KSR81R_PREREGISTRATION.json` and prose. | A researcher would have to reverse-engineer the exact run. | **Removed.** `spec/EXPERIMENT_SPEC.json` is the single machine-readable contract with seeds, arms, gens, budget, claims, effect floors, Holm rule, tolerances and compute. | The spec is derived from the sealed record; it is not itself externally timestamped. |
| 4 | **Environment incompatibility / undocumented setup** | Public evidence is verify-only; no lockfile, no container, no ARM/Termux path for the engine. | Setup friction and silent version drift. | **Removed.** Standard library only, Python 3.10+, no network. `environment/` has a Dockerfile, manifest and zero-package requirements. Docs cover x86_64, ARM64, Termux and containers. | Python versions above 3.13 were not in the original run; determinism is checked, but a future interpreter change is a real risk. |
| 5 | **Non-deterministic execution** | `SHUFFLED_FAILURE_MEMORY` picks a memory key with `(hash(key)+1) % len(keys)`. CPython randomises string hashes per process. The sealed run therefore does not match a replay on `eval_ops_total` for that arm. | A naive full-field comparison would always "fail", producing a false negative. | **Mitigated and disclosed.** Runner forces `PYTHONHASHSEED=0`. The contract compares 15 arms exactly and the 16th only on scientific fields with a stated tolerance; `eval_ops_total` is excluded for that arm. | The arm still varies across interpreters/hash seeds; it is a secondary null control and is not used in any primary claim. |
| 6 | **Public evidence artifact drift** | A clean clone of `cain42-ksr81r-evidence` fails its own verifier: `[FAIL] manifest_sha256_all_match: entries=66, bad=['mismatch:README.md']`, `14/15 -> FAILED`. Commit `15ef69c` changed `README.md` after sealing. | An external reviewer hitting this first would reasonably conclude the record is broken. | **Contained.** This package ships the sealed bytes (README hash `145df60b…`), not the drifted public README. `docs/BLOCKER_MATRIX.md` records the incident; the public repo should be re-sealed or restored. | The public evidence repo remains drifted until fixed. |
| 7 | **Missing datasets / weights** | None required: tasks are generated deterministically in `domains.py`; the experiment makes zero model calls. | Not a blocker. | **Documented as N/A.** | Generator is internal code; held-out status is only as good as the generator's construction. |
| 8 | **API credentials / proprietary services** | None used (`$0`, 0 model calls). | Not a blocker. | **N/A by design.** | None. |
| 9 | **Compute cost / duration** | Serial engine cost measured at ~33.6 s per seed for 16 arms; 40 seeds with 4 workers ≈ 6 min. | Low, but undisclosed. | **Documented.** 6-12 min on 4 workers; <50 MB disk; $0. | Slow ARM devices may take 22-30 min with one worker. |
| 10 | **Insufficient reproduction instructions** | Existing `KSR81R_REPRODUCE.md` gives two commands, one of which cannot work from a public clone, and marks external reproduction `PENDING`. | A competent outsider could not complete the loop without asking CAIN. | **Removed.** README quickstart, `docs/EXECUTION.md`, `docs/EXTERNAL_SUBMISSION.md`, `scripts/quickstart.sh`, CI smoke workflow. | Documentation can still rot; hashes and CI reduce that risk. |
| 11 | **Lack of external participation** | 0 live reproductions; only one scoped attestation (offline/statistical). No invitation had been accepted. | **This is the binding blocker now.** No amount of packaging creates an unaffiliated human execution. | **Open.** `INVITATION.md` and submission process published; no acceptance is claimed. Counters stay at 0. | Depends on a real outsider choosing to run it. Cannot be solved internally. |
| 12 | **No pre-run external timestamp of historical preregistration** | Ordering of original freeze vs run is operator-asserted. Review-time package and pinned keys are RFC 3161 anchored (DigiCert + Sectigo), but the historical run is not. | Raises provenance doubt about preregistration ordering. | **Not solved.** Disclosed in `docs/KNOWN_LIMITATIONS.md`; the new package can be externally timestamped by any researcher on clone. | Remains a provenance limitation of the original record. |
| 13 | **Internal-only novelty judgment** | KSR-83 novelty is exact but judged internally; the blinded external novelty review is pending. | Limits the "invention is novel" interpretation. | **Out of scope for KSR-81R replication.** The reproduction tests the behavioral/statistical claims, not external novelty. | Remains open for the novelty claim. |
| 14 | **Self-consistent forgery accepted by record-level verifier** | Documented in the independent review kit (`T6`): a fully re-hashed forgery passes a record-level verifier. | Integrity checks cannot prove truth. | **Disclosed.** Live execution plus independent evaluation is the mitigation. | Cryptographic limit; never claim otherwise. |
| 15 | **One host / one programme / selection risk** | Original run on one host and one programme. | Common-mode and selection risk. | **Partially mitigated by design:** deterministic engine makes cross-host equality testable; this package invites multi-host runs. | Only actual independent runs reduce it. |

## What the existing Amanda attestation does and does not verify

It verifies, with a detached Ed25519 signature over `cain42.external-review.v1`:

- 3/3 packaging and licence unit tests;
- 34/34 standalone offline bundle verifiers (SHA-256 manifests, Merkle roots,
  Ed25519 seals, raw row statistics `H4`/`H8`/`H9`);
- a 10/12 active 1-byte tamper test (the `REPORT.md` edit was caught);
- 10/10 KSR-84R seal and statistical checks over seeds `1000–1007`;
- 15/16 deterministic arms bit-identical in the published replay; `inventions={19}`, `solve={0.7667}`.

It does **not** verify:

- that the CAIN engine source was executed by the reviewer;
- that any seed outside `1000–1007` was replayed;
- that the engine on the reviewer's machine reproduces the sealed record;
- KSR-96, KSR-100, KSR-107 or any later campaign;
- external novelty, AGI, Level E, or general RSI.

That is why the correct counters are:

```
INDEPENDENT REPLICATIONS ............ 0
INDEPENDENT LIVE ENGINE REPRODUCTIONS 0
EXTERNAL REVIEWER ATTESTATIONS ...... 1 (scoped)
```

## Blockers removed vs. blockers that remain

**Removed for KSR-81R by this package:** source (#1), evaluator (#2), config (#3),
environment (#4), determinism handling (#5), packaging drift (#6), compute
disclosure (#9), instructions (#10).

**Remain:** external participation (#11), historical preregistration timestamp
(#12), external novelty (#13), cryptographic truth limit (#14), single-programme
selection risk (#15).
