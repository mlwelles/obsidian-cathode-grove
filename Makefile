.PHONY: help check
help:
	@echo 'check  Validate manifest, CSS scope, palette and contrast'
check:
	python3 tests/check_theme.py
