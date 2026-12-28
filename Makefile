PYTHON := .venv/bin/python

.PHONY: setup build test live
setup:
	uv venv --allow-existing --python 3.13 .venv
	uv pip sync --python $(PYTHON) --require-hashes requirements.lock

build:
	blood check
	blood build --opt 1

test: build
	blood test
	$(PYTHON) -m unittest
	$(PYTHON) -m unittest discover -s examples/mentra-events
	$(PYTHON) smoke.py

live: test
	$(PYTHON) smoke.py --live
