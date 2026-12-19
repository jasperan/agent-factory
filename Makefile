test:
	uv run pytest

lint:
	uv run ruff check .

check: test lint

.PHONY: test lint check
