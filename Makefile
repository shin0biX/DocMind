.PHONY: up down test lint

up:
	docker compose up -d --build

down:
	docker compose down

test:
	cd backend && uv run pytest -q

lint:
	cd backend && uv run ruff check . && cd ../frontend && npm run lint

eval:
	PYTHONPATH=backend uv run python evals/run_evals.py