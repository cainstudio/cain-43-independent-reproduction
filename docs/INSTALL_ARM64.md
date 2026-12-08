# Install and run — Linux ARM64 (aarch64)

## Requirements

- Python 3.10+ for aarch64 (distribution package or python.org build)
- `git`, `bash`
- 2 GB RAM
- No pip packages, no compilation, no native extensions

## Steps

```bash
sudo apt-get update && sudo apt-get install -y git python3   # Debian/Ubuntu ARM64
git clone https://github.com/cainstudio/cain-43-independent-reproduction
cd cain-43-independent-reproduction
uname -m          # expect aarch64
python3 --version
python3 evaluator/verify_frozen.py
python3 engine/run_frozen.py --workers 4 --out results/reproduction
python3 evaluator/independent_evaluator.py --out results/EVALUATION.json
```

If `--workers 4` is too much for a small board, use `--workers 1`; expect 22–30
minutes. The result must be identical; only wall time changes.

A previous external reviewer (Amanda, Termux aarch64, Python 3.14) executed the
*offline* verifier set. That is not a live engine run. Your run is the evidence
that matters for the live counter.
