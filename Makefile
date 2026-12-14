.PHONY: up down test lint eval eval-gate eval-rerank eval-live backup restore storage-reconcile recover-stale smoke

up:
	docker compose up -d --build

down:
	docker compose down

test:
	uv run pytest -q

lint:
	uv run ruff check backend evals scripts benchmarks/recto-vs-chatgpt/scripts/grade_m12.py benchmarks/recto-vs-chatgpt/scripts/acceptance_report.py benchmarks/recto-vs-chatgpt/tests && cd frontend && npm run lint

# One-prompt provider check (exit 0 = answered; 2 = rate-limited, 3 = policy-blocked, 4 = auth).
# Run before any live benchmark to catch a blocked provider in seconds.
smoke:
	PYTHONPATH=backend uv run python scripts/provider_smoke.py

eval:
	PYTHONPATH=backend uv run python evals/run_evals.py --mode offline --out-dir evals/reports --out-stem m7-offline-report

eval-gate:
	PYTHONPATH=backend uv run python evals/run_evals.py --mode offline --gate --baseline-json evals/baseline-m7-offline.json --out-dir /tmp --out-stem ci-eval

eval-rerank:
	PYTHONPATH=backend uv run python evals/run_evals.py --mode offline --reranker local --out-dir evals/reports --out-stem m7-offline-crossencoder

eval-live:
	PYTHONPATH=backend uv run python evals/run_evals.py --mode offline --stratified 60 --with-llm --out-dir evals/reports --out-stem m7-live-report

# Storage reconciliation: dry run by default. Pass APPLY=1 to delete orphans.
#   make storage-reconcile             (report only)
#   make storage-reconcile APPLY=1     (drain queue, delete old orphans)
storage-reconcile:
	PYTHONPATH=backend uv run python scripts/storage_reconcile.py $(if $(APPLY),--apply,) $(if $(LIMIT),--limit $(LIMIT),)

# Documents stranded by a crashed/lost ingest job. Dry run by default:
#   make recover-stale             (report only)
#   make recover-stale APPLY=1     (clear stale leases and re-enqueue)
recover-stale:
	PYTHONPATH=backend uv run python scripts/recover_stale_jobs.py $(if $(APPLY),--apply,) $(if $(STALE_SECONDS),--stale-seconds $(STALE_SECONDS),)

# Database + local file storage into ./backups/recto-<stamp>/ (BACKUP_DIR, BACKUP_KEEP).
backup:
	./scripts/backup.sh

# make restore DIR=backups/recto-... TARGET=postgresql://user:pass@host/db
restore:
	@[ -n "$(DIR)" ] || (echo "usage: make restore DIR=backups/recto-... TARGET=postgresql://..." >&2; exit 2)
	@[ -n "$(TARGET)" ] || (echo "usage: make restore DIR=backups/recto-... TARGET=postgresql://..." >&2; exit 2)
	./scripts/restore.sh "$(DIR)" --target "$(TARGET)" --yes $(if $(WITH_STORAGE),--with-storage,)
