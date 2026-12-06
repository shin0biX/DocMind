.PHONY: up down test lint eval backup restore storage-reconcile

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

# Storage reconciliation: dry run by default. Pass APPLY=1 to delete orphans.
#   make storage-reconcile             (report only)
#   make storage-reconcile APPLY=1     (drain queue, delete old orphans)
storage-reconcile:
	PYTHONPATH=backend uv run python scripts/storage_reconcile.py $(if $(APPLY),--apply,) $(if $(LIMIT),--limit $(LIMIT),)

# Database + local file storage into ./backups/recto-<stamp>/ (BACKUP_DIR, BACKUP_KEEP).
backup:
	./scripts/backup.sh

# make restore DIR=backups/recto-... TARGET=postgresql://user:pass@host/db
restore:
	@[ -n "$(DIR)" ] || (echo "usage: make restore DIR=backups/recto-... TARGET=postgresql://..." >&2; exit 2)
	@[ -n "$(TARGET)" ] || (echo "usage: make restore DIR=backups/recto-... TARGET=postgresql://..." >&2; exit 2)
	./scripts/restore.sh "$(DIR)" --target "$(TARGET)" --yes $(if $(WITH_STORAGE),--with-storage,)
