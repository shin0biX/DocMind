"""storage gc intents

Revision ID: 0010
Revises: 0009
Create Date: 2026-12-06
"""
from __future__ import annotations

import sqlalchemy as sa
from alembic import op

revision = "0010"
down_revision = "0009"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "storage_gc",
        sa.Column("id", sa.String(), primary_key=True),
        sa.Column("storage_key", sa.String(), nullable=False, unique=True),
        sa.Column("reason", sa.String(), nullable=False),
        sa.Column("not_before", sa.DateTime(timezone=True), nullable=False),
        sa.Column("attempts", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("last_error", sa.Text(), nullable=True),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
    )
    op.create_index("ix_storage_gc_not_before", "storage_gc", ["not_before"])

    # Two concurrent uploads of the same bytes used to insert two rows. Queue the
    # storage keys of any existing duplicates for deletion before enforcing
    # uniqueness, so the cleanup is tracked instead of silently leaking files.
    op.execute(
        """
        INSERT INTO storage_gc (id, storage_key, reason, not_before, attempts, created_at)
        SELECT md5(random()::text), d.storage_key, 'duplicate-upload', now(), 0, now()
        FROM documents d
        JOIN documents keep
          ON keep.user_id = d.user_id AND keep.file_hash = d.file_hash
         AND (keep.created_at < d.created_at
              OR (keep.created_at = d.created_at AND keep.id < d.id))
        WHERE d.file_hash IS NOT NULL
        ON CONFLICT (storage_key) DO NOTHING
        """
    )
    op.execute(
        """
        DELETE FROM documents d
        USING documents keep
        WHERE keep.user_id = d.user_id AND keep.file_hash = d.file_hash
          AND (keep.created_at < d.created_at
               OR (keep.created_at = d.created_at AND keep.id < d.id))
          AND d.file_hash IS NOT NULL
        """
    )
    op.create_index(
        "uq_documents_user_file_hash",
        "documents",
        ["user_id", "file_hash"],
        unique=True,
        postgresql_where=sa.text("file_hash IS NOT NULL"),
    )


def downgrade() -> None:
    op.drop_index("uq_documents_user_file_hash", table_name="documents")
    op.drop_index("ix_storage_gc_not_before", table_name="storage_gc")
    op.drop_table("storage_gc")
