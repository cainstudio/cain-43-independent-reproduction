.PHONY: verify verify-package smoke full test clean

verify:
	python3 evaluator/verify_frozen.py

verify-package:
	sha256sum -c spec/PACKAGE_MANIFEST.sha256

smoke:
	python3 engine/run_frozen.py --quick --workers $${WORKERS:-2} --out results/smoke
	python3 evaluator/independent_evaluator.py --reproduction results/smoke --allow-partial \
		--out results/SMOKE_EVALUATION.json

full:
	WORKERS=$${WORKERS:-4} bash scripts/run_all.sh

test:
	python3 evaluator/adversarial_tests.py

clean:
	rm -rf results/reproduction results/smoke results/EVALUATION.json results/SMOKE_EVALUATION.json
	find . -name __pycache__ -type d -prune -exec rm -rf {} +
