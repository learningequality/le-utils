.PHONY: clean clean-test clean-pyc clean-build test release build-labels

clean: clean-build clean-pyc clean-test

clean-build: ## remove build artifacts
	rm -fr build/
	rm -fr dist/
	rm -fr .eggs/
	find . -name '*.egg-info' -exec rm -fr {} +
	find . -name '*.egg' -exec rm -f {} +

clean-pyc: ## remove Python file artifacts
	find . -name '*.pyc' -exec rm -f {} +
	find . -name '*.pyo' -exec rm -f {} +
	find . -name '*~' -exec rm -f {} +
	find . -name '__pycache__' -exec rm -fr {} +

clean-test: ## remove test and coverage artifacts
	rm -f .coverage
	rm -fr htmlcov/

test:
	uv run pytest -s

build:
	uv sync --group dev
	uv run python scripts/generate_from_specs.py

dist: clean build
	uv build

release: dist
	uv publish

release-npm: clean build
	uv run python scripts/set_npm_version.py
	cd js && npm publish

add-language:
	uv run --with 'langcodes[data]' --with pycountry python scripts/add_language.py
	uv run python scripts/generate_from_specs.py
