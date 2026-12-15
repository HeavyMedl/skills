TRACE = python3 scripts/trace_behaviors.py docs/behavior-catalog.md \
	--tests unit='tests/*.py' --code 'src/**/*.py' \
	--module 'catalog=src/shop/catalog/*' --module 'orders=src/shop/orders/*'

.PHONY: verify
verify:
	PYTHONPATH=src python3 -m unittest discover -s tests
	python3 scripts/check_imports.py
	$(TRACE)
	uvx ruff@0.17.7 check src tests scripts/check_imports.py
	uvx vulture@2.16 src tests vulture_allow.py --min-confidence 60
	npx --yes jscpd@5.4.2 --min-tokens 30 --threshold 0 --exit-code 1 \
		--reporters silent --format python src
