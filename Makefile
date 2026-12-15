# The one command. Tool versions are pinned; uvx and npx fetch them on first use.
RUFF = uvx ruff@0.17.7
VULTURE = uvx vulture@2.16
JSCPD = npx --yes jscpd@5.4.2
SKILL = skills/proof-driven-development

.PHONY: verify
verify:
	python3 -m unittest discover -s $(SKILL)/scripts
	python3 -m unittest discover -s hooks
	python3 -m unittest discover -s evals
	$(RUFF) check .
	$(RUFF) format --check .
	$(VULTURE) skills hooks tools evals/run.py evals/test_run.py --min-confidence 60
	$(JSCPD) --min-tokens 50 --threshold 0 --exit-code 1 --reporters silent \
		--format python,markdown --ignore '**/__pycache__/**' skills hooks tools evals/run.py
	python3 tools/check_docs.py
	claude plugin validate --strict .
	agy plugin validate .

# Live agent sessions: costs model usage, so it is not part of verify.
.PHONY: eval
eval:
	-python3 evals/run.py $(SCENARIOS)
	python3 $(SKILL)/scripts/trace_behaviors.py evals/behaviors.md \
		--junit eval=evals/results/latest/junit.xml
