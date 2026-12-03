.PHONY: up down test lint eval

up:
	docker compose up -d --build

down:
	docker compose down

test:
	uv run pytest -q

lint:
	uv run ruff check backend evals scripts && cd frontend && npm run lint

eval:
	PYTHONPATH=backend uv run python evals/run_evals.py --mode offline
