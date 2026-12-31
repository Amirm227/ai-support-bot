.PHONY: install run test lint typecheck check docker
install:
	pip install -e ".[dev]"
run:
	python -m support_bot
test:
	pytest -q
lint:
	ruff check src tests
typecheck:
	mypy src
check: lint typecheck test
docker:
	docker compose up --build
