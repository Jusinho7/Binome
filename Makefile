NAME    := pac-man.py
CONFIG  := config.json

.PHONY: install run debug clean lint lint-strict

install:
	uv sync

run:
	uv run python3 $(NAME) $(CONFIG)

debug:
	uv run python3 -m pdb $(NAME) $(CONFIG)

clean:
	@rm -rf __pycache__ .mypy_cache .pytest_cache
	@find . -type d -name "__pycache__" -exec rm -rf {} +
	@find . -type f -name "*.pyc" -delete

lint:
	uv run flake8 .
	uv run mypy . --warn-return-any --warn-unused-ignores --ignore-missing-imports --disallow-untyped-defs --check-untyped-defs

lint-strict:
	uv run flake8 .
	uv run mypy . --strict