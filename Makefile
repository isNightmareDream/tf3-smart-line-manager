.PHONY: test
test:
	cd tests && uv run --no-project --with-requirements requirements.txt vedro run $(args)
