"""ocr trust pass

Revision ID: 0004
Revises: 0003
Create Date: 2026-12-01
"""
from __future__ import annotations

import sqlalchemy as sa
from alembic import op

revision = "0004"
down_revision = "0003"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "documents",
        sa.Column("ocr_pages", sa.Integer(), server_default="0", nullable=False),
    )
    op.add_column(
        "documents",
        sa.Column("ocr_failed_pages", sa.Integer(), server_default="0", nullable=False),
    )
    op.add_column(
        "doc_pages",
        sa.Column("ocr_failed", sa.Boolean(), server_default=sa.false(), nullable=False),
    )


def downgrade() -> None:
    op.drop_column("doc_pages", "ocr_failed")
    op.drop_column("documents", "ocr_failed_pages")
    op.drop_column("documents", "ocr_pages")
