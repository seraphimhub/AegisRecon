.PHONY: install test lint format docker

install:
	python -m pip install -e ".[dev]"

test:
	pytest

lint:
	ruff check aegis tests

format:
	ruff format aegis tests

docker:
	docker build -t aegisrecon:latest .
