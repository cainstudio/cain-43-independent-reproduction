# Install and run — clean container

A container is the recommended way to produce an attestable environment.

## Docker

```bash
git clone https://github.com/cainstudio/cain-43-independent-reproduction
cd cain-43-independent-reproduction
docker build -f environment/Dockerfile -t cain43-ksr81r:$(git rev-parse --short HEAD) .
docker run --rm --network=none \
  -v "$PWD/results:/work/results" \
  cain43-ksr81r:$(git rev-parse --short HEAD) \
  bash -lc 'python evaluator/verify_frozen.py && \
            python engine/run_frozen.py --workers 4 --out results/reproduction && \
            python evaluator/independent_evaluator.py --out results/EVALUATION.json && \
            python evaluator/adversarial_tests.py'
```

`--network=none` is deliberate: the experiment must not need the network.

## Podman

Replace `docker` with `podman`; no other change.

## Record for the attestation

- image digest (`docker image inspect --format '{{.Id}}' cain43-ksr81r:<tag>`);
- base image digest;
- `python --version` inside the container;
- `git rev-parse HEAD`;
- the full evaluator JSON.

Do not publish an image that contains your private signing key.
