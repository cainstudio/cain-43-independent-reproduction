# Install and run — Android Termux (aarch64)

## Requirements

- Termux from F-Droid (not the outdated Play Store build)
- ~200 MB free storage
- No root

## Steps

```bash
pkg update -y && pkg install -y git python
python --version         # need 3.10+
git clone https://github.com/cainstudio/cain-43-independent-reproduction
cd cain-43-independent-reproduction
python evaluator/verify_frozen.py
# A phone is slow: one worker is usually fastest and avoids thermal throttling.
python engine/run_frozen.py --workers 1 --out results/reproduction
python evaluator/independent_evaluator.py --out results/EVALUATION.json
```

Termux may kill long foreground jobs when the screen sleeps. Run inside `tmux`:

```bash
pkg install -y tmux
tmux new -s cain
# run the commands above inside tmux
```

Expected wall time: 25–60 minutes depending on the device. Do not reduce
generations or seeds; a partial run cannot be reported as a reproduction. Use
`--quick` only as a packaging smoke test and label it as such.
