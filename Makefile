.PHONY: data-small data-medium data-large test lint check

data-small:
	python3 src/generate_data.py --scale small

data-medium:
	python3 src/generate_data.py --scale medium

data-large:
	python3 src/generate_data.py --scale large

test:
	python -m pytest -q

lint:
	ruff check .
	ruff format --check src tests

check: lint test
