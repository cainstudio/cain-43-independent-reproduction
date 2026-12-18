# Security and trust boundaries

## What is public here, and under which licence

| Part | Path | Licence |
|---|---|---|
| Frozen KSR-81R engine snapshot (6 Python files) | `cain/ksr81r/` | **Apache-2.0** (since 18 Dec 2026; before that a non-commercial research licence) |
| Evaluator, verifiers, runner, tools, docs, sealed record | everything else | **Apache-2.0** (`LICENSE`) |

**Licence decision (18 Dec 2026):** the owner chose Apache-2.0 for everything in this repository. This resolves two earlier conflicts: the non-commercial `LICENSE-CODE` versus the Apache-2.0 `LICENSE` and the CC BY 4.0 statement in the README, and this repository versus `cain42-external-replication-kit-2026-12-14`, which already published the same engine files under Apache-2.0. History: [NOTICE.md](NOTICE.md).

The six shipped engine files match the source hashes recorded in the preregistration and the private canonical source (checked file by file in the internal audit). `engine/run_frozen.py` replaces the original `run_confirm.py`; it makes the same per-seed call and adds `PYTHONHASHSEED=0`.

## What is not public

- The canonical CAIN-42 engine repository (private `cainstudio/cain-42-ksr81r-autonomous-invention`; its KSR-81R files are the ones shipped here), the current development engine, its operator library and private evaluator.
- ~~KSR-143R run code~~ — **published 18 Dec 2026** in the [evidence atlas](https://github.com/cainstudio/cain42-rsi-evidence-atlas/tree/ff4b528/research/KSR-143R) (code, seeds, rows regenerated with the original runner; the original 8 Dec rows were not kept). Experiment A of that report (KSR-20) used a private engine and remains report-only.
- Product code (MCPGate, trust fabric) and production infrastructure.
- Signing keys for CAIN's own seals. Only public keys are published.

Nothing in this package needs any of these. The quick check and the full reproduction run entirely from this repository, offline.

## What you are trusting, and what you are not

| You do not need to trust | Because |
|---|---|
| That the shipped engine is the one that made the sealed record | The engine is pinned by `spec/ENGINE_SHA256.json`, and a live run regenerates the sealed raw rows bit-for-bit on 15 deterministic arms |
| CAIN's statistics | Both `reference/verify_ksr81r_offline.py` and `evaluator/independent_evaluator.py` recompute them from raw rows, and you can write your own |
| CAIN's verdict wording | The registry gives expected numbers; compare them yourself |

| You still have to trust, or check separately | |
|---|---|
| That the experiment was frozen before it was run | Operator-asserted; not externally timestamped |
| That the design measures what it claims | It partly did not: see the 15 Dec correction (library-reset controls) |
| The evaluator's correctness | Written by CAIN, separate from the engine; read it or replace it |

## Safe handling

- The engine (`cain/ksr81r/`) imports only standard-library modules (`random`, `json`, `hashlib`, `statistics`, `copy`, `math`, `time`, `collections`, `typing`) and does no network, file or subprocess calls (checked with grep on 18 Dec 2026; check it yourself). The runner `engine/run_frozen.py` writes only to its `--out` folder and calls `git rev-parse HEAD` once. Still, run it in a container or a throwaway account if you prefer: `docker build -t cain43 -f environment/Dockerfile . && docker run --rm --network none cain43 ./VERIFY_QUICK.sh`.
- Do not pipe remote scripts into Python. (`verify_cain42_external.py` at the top level downloads a different bundle from the web; it is not part of this package's offline checks.)
- Sign attestations only with your own key. The attestation verifier rejects keys pinned as CAIN's.

## Reporting a vulnerability

See [SECURITY.md](SECURITY.md).
