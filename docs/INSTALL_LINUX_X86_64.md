# Install and run — Linux x86_64

## Requirements

- Python 3.10 or newer (3.11/3.12 recommended; record your version)
- `git`, `bash`
- 2 GB RAM, 50 MB free disk
- No network access is needed after cloning
- No pip packages

## Steps

```bash
sudo apt-get update && sudo apt-get install -y git python3   # Debian/Ubuntu
git clone https://github.com/cainstudio/cain-43-independent-reproduction
cd cain-43-independent-reproduction
python3 --version
git rev-parse HEAD
python3 evaluator/verify_frozen.py
python3 engine/run_frozen.py --workers 4 --out results/reproduction
python3 evaluator/independent_evaluator.py --out results/EVALUATION.json
python3 evaluator/adversarial_tests.py
```

Expected: `10/10` frozen checks, `REPRODUCED`, `11/11` adversarial checks.

Record `git rev-parse HEAD`, `python3 --version`, `uname -a` and the evaluator
output in your attestation.
