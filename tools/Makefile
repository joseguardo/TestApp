.PHONY: install install-dev test clean

install:
	pip install --upgrade --force-reinstall --no-cache-dir .

install-dev:
	pip install --upgrade --force-reinstall --no-cache-dir -e ".[dev]"

test:
	pytest

clean:
	rm -rf build dist *.egg-info
	find . -type d -name __pycache__ -exec rm -rf {} +
