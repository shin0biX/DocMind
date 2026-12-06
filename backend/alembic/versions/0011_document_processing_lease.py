"""document processing lease and update timestamp

Revision ID: 0011_document_processing_lease
Revises: 0010_storage_gc
Create Date: 2026-12-07

The ingest worker needs (a) a way to refuse a second concurrent delivery of the
same document and (b) a timestamp to tell a live run from an abandoned one.
`processing_token` is owned by exactly one run; `updated_at` advances on every
guarded write so operators can find documents stuck in a processing state.
"""

import sqlalchemy as sa
from alembic import op

revision = "0011"
down_revision = "0010"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("documents", sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False))
    op.add_column("documents", sa.Column("processing_token", sa.String(), nullable=True))
    op.add_column("documents", sa.Column("processing_started_at", sa.DateTime(timezone=True), nullable=True))
    op.create_index(
        "ix_documents_processing_started_at", "documents", ["processing_started_at"], unique=False
    )


def downgrade() -> None:
    op.drop_index("ix_documents_processing_started_at", table_name="documents")
    op.drop_column("documents", "processing_started_at")
    op.drop_column("documents", "processing_token")
    op.drop_column("documents", "updated_at")
