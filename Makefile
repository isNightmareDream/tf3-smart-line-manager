.DEFAULT_GOAL := test

TESTS := $(CURDIR)/tests
RUN := PYTHONPATH="$(TESTS)" uv run --no-project --with-requirements "$(TESTS)/requirements.txt"
RUFF := uvx ruff@0.17.8

.PHONY: help test functional release-tests benchmark lint typecheck check

help: ## Show available commands
	@echo 'Smart Line Manager'
	@awk -F ':.*## ' '/^[a-z-]+:.*## / {printf "  make %-13s %s\n", $$1, $$2}' $(MAKEFILE_LIST)
	@printf '\nExample: make test args="scenarios/groups/filters/"\n'

test: functional ## Run functional tests (default)

functional: ## Run Vedro scenarios, optionally filtered with args
	@$(RUN) --directory tests/functional vedro run $(args)

release-tests: ## Check versioning and packaging
	@$(RUN) python -m unittest discover -s tests/release

benchmark: ## Measure Lua execution time and heap growth, enforce API call limits
	@$(RUN) python tests/benchmark/benchmark.py

lint: ## Check Python imports, code and formatting
	@$(RUFF) check scripts tests
	@$(RUFF) format --check scripts tests

typecheck: ## Check Teal files against the game installed at TF3_DIR
	@$(RUN) python scripts/typecheck.py $(TEAL_FLAGS)

check: lint test release-tests typecheck ## Run lint, functional tests, release tests and Teal checks
