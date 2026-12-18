# Proposed CI (not active)

`verify-quick.yml` runs `./VERIFY_QUICK.sh` and `tools/build_claims_matrix.py --check` on Linux and macOS with Python 3.10 and 3.12. It is kept here, not in `.github/workflows/`, because the account that prepared it cannot push workflow files (missing `workflow` token scope). Until an owner moves it, the only active workflow is `.github/workflows/clean-room.yml` (frozen-artifact check, tamper suite and a 3-seed smoke run; the smoke run can never report `REPRODUCED`).

No badge is shown for this workflow until it actually runs.
