.PHONY: install run test lint types arch up down

# mongo (motor) is a core dep — no extra needed. rag pulls Qdrant by default.
install:
	pip install -e ".[dev,openai,anthropic,rag,mcp]"

run:
	uvicorn framework.api.main:app --reload

up:
	docker compose up

down:
	docker compose down

test:
	pytest -q

lint:
	ruff check framework tests

types:
	mypy framework

arch:  ## enforce layering: core has no upward deps
	lint-imports

# No SQL migrations in V1 — MongoDB indexes are created idempotently at startup
# via framework.storage.mongo.client.ensure_indexes().

ci: lint types arch test
