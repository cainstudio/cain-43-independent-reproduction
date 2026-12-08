# Attestation

- `SCHEMA.json` — machine-readable format.
- `TEMPLATE.json` — fill-in example.
- `make_attestation.py` — **run by the researcher**, signs with the researcher's key.
- `verify_attestation.py` — anyone can verify the detached Ed25519 signature.

CAIN does not generate signatures for external researchers and does not sign an
external researcher's claims with a CAIN key. The verifier rejects known CAIN pinned
keys as a guard against self-attestation.

Minimal flow:

```bash
python3 -m pip install "cryptography>=42"
python3 attestation/make_attestation.py --generate-key --key-out my-ed25519.pem
# ... run the experiment ...
python3 attestation/make_attestation.py \
  --evaluation results/EVALUATION.json \
  --run-manifest results/reproduction/RUN_MANIFEST.json \
  --name "Your Name" --private-key my-ed25519.pem \
  --out results/ATTESTATION.json
python3 attestation/verify_attestation.py results/ATTESTATION.json
```

Publish the public key and `ATTESTATION.json`. Never publish the private key.

A valid signature proves **who signed this record**. It does not prove the scientific
claim, and it is not an OMEGA seal.
