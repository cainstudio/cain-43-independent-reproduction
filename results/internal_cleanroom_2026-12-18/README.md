# Internal full runs of KSR-81R, 18 Dec 2026 — raw outputs

**INTERNAL.** Both runs were made by CAIN's own sessions on CAIN's server. They are engine reproductions, not independent checks and not scientific replications. **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · SECOND-ORDER RSI: NOT ESTABLISHED.**

| | Run A | Run B |
|---|---|---|
| Commit | `c65c37afa1ba1fd5d9639f6cc711c63335f06b90` | `1d1687404092962f86d522d36379aa30c1796fcd` |
| How | `python engine/run_frozen.py --workers 2`, then the evaluator and the tamper suite (clean-room engine audit) | `./VERIFY_FULL.sh` end to end |
| Container | `environment/Dockerfile` (`python:3.12.7-slim-bookworm`), `--network none`, 2 CPUs, 700 MB | same Dockerfile with the `/work` permission fix |
| Verdict | `REPRODUCED`: 14/14 primary, 2/2 structural, 0 mismatches over 40 seeds | `REPRODUCED`: 14/14 primary, 2/2 structural, 0 mismatches over 40 seeds |
| Disclosed deviations | 6, on `SHUFFLED_FAILURE_MEMORY` (seeds 1001, 1016) | 6, the same |
| Time | engine 839.9 s | engine 706.6 s, whole script 727 s |
| Files here | `reproduction/` — all 40 raw seed files + `RUN_MANIFEST.json`; `EVALUATION.json` | `EVALUATION.json`, `run_logs/` (the raw seed files of this run were not kept) |

Run A's seed files match the per-file SHA-256 sums published beforehand in [`docs/engine-audit-2026-12-18/cleanroom_logs/RAW_OUTPUT_SHA256SUMS.txt`](../../docs/engine-audit-2026-12-18/cleanroom_logs/RAW_OUTPUT_SHA256SUMS.txt). The seed files are not byte-identical to the sealed ones, because they record wall times; the evaluator compares the science fields, and those match on the 15 deterministic arms.

Check them yourself:

```bash
python3 -I evaluator/independent_evaluator.py \
  --reproduction results/internal_cleanroom_2026-12-18/run_a_c65c37a/reproduction \
  --out /tmp/EVALUATION_check.json        # expect: verdict: REPRODUCED
```

Your own run on your own machine is worth more than these files: `./VERIFY_FULL.sh`.
