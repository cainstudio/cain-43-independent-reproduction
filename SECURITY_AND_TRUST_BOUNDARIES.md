# Security and trust boundaries

## What is public here, and under which licence

| Part | Path | Licence |
|---|---|---|
| Frozen KSR-81R engine snapshot (6 Python files) | `cain/ksr81r/` | `LICENSE-CODE`: CAIN-43 Research Reproduction License — non-commercial, reproduction and verification only. **Source-available, not OSI open source.** |
| Evaluator, verifiers, runner, tools, docs, sealed record | everything else | The repository's `LICENSE` file is Apache-2.0 (this is what GitHub displays). Older text in `README.md` says documents are CC BY 4.0. **This conflict is unresolved and needs the owner's decision**; until then treat code outside `cain/` as Apache-2.0 and documents as available under at least CC BY 4.0. |

**Second licence conflict (found 18 Dec 2026, internal engine audit):** the same six engine files and the original runner are also public under Apache-2.0 in [`cain42-external-replication-kit-2026-12-14`](https://github.com/cainstudio/cain42-external-replication-kit-2026-12-14) (commit `37fc406`). So `NOTICE.md`'s statement that the engine is released here only under the research licence is out of date. Which licence governs is the owner's decision; neither licence file has been changed.

The six shipped engine files match the source hashes recorded in the preregistration and the private canonical source (checked file by file in the internal audit). `engine/run_frozen.py` replaces the original `run_confirm.py`; it makes the same per-seed call and adds `PYTHONHASHSEED=0`.

## What is not public

- The canonical CAIN-42 engine repository (private `cainstudio/cain-42-ksr81r-autonomous-invention`; its KSR-81R files are the ones shipped here), the current development engine, its operator library and private evaluator.
- **The run code for KSR-143R**, the correction run that decides the equal-compute (second-order) question, was not found in any public repository on 18 Dec 2026. Its numbers can be read but not yet re-run by an outsider.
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
