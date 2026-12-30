NAME     := pac-man.py
CONFIG   := config.json

FONT_DIR := $(HOME)/.local/share/fonts
FONT_URL := https://github.com/notofonts/noto-cjk/raw/main/Sans/OTC
FONTS    := $(FONT_DIR)/NotoSansCJK-Regular.ttc $(FONT_DIR)/NotoSansCJK-Bold.ttc

.PHONY: install fonts run debug clean lint lint-strict

install: fonts
	uv sync

fonts: $(FONTS)

$(FONT_DIR)/%.ttc:
	@echo "Installing font $*..."
	@mkdir -p $(FONT_DIR)
	@wget -q -O $@.tmp $(FONT_URL)/$*.ttc
	@mv $@.tmp $@
	@fc-cache -f $(FONT_DIR)
	@echo "Font $* installed."

run: fonts
	uv run python3 $(NAME) $(CONFIG)

debug: fonts
	uv run python3 -m pdb $(NAME) $(CONFIG)

clean:
	@rm -rf __pycache__ .mypy_cache .pytest_cache
	@find . -type d -name "__pycache__" -exec rm -rf {} +
	@find . -type f -name "*.pyc" -delete

lint:
	uv run flake8 . --exclude=.venv,mazegenerator
	uv run mypy . --exclude='(\.venv|mazegenerator)' \
		--warn-return-any --warn-unused-ignores \
		--ignore-missing-imports --disallow-untyped-defs \
		--check-untyped-defs

lint-strict:
	uv run flake8 . --exclude=.venv,mazegenerator
	uv run mypy . --strict --exclude='(\.venv|mazegenerator)'