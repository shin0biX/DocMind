.PHONY: up down test lint eval backup restore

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

# Database + local file storage into ./backups/docmind-<stamp>/ (BACKUP_DIR, BACKUP_KEEP).
backup:
	./scripts/backup.sh

# make restore DIR=backups/docmind-... TARGET=postgresql://user:pass@host/db
restore:
	@[ -n "$(DIR)" ] || (echo "usage: make restore DIR=backups/docmind-... TARGET=postgresql://..." >&2; exit 2)
	@[ -n "$(TARGET)" ] || (echo "usage: make restore DIR=backups/docmind-... TARGET=postgresql://..." >&2; exit 2)
	./scripts/restore.sh "$(DIR)" --target "$(TARGET)" --yes $(if $(WITH_STORAGE),--with-storage,)
