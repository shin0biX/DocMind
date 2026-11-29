"""question bank tables

Revision ID: 0003
Revises: 0002
Create Date: 2026-11-29
"""
from __future__ import annotations

import sqlalchemy as sa
from alembic import op

revision = "0003"
down_revision = "0002"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "question_banks",
        sa.Column("id", sa.String(), primary_key=True),
        sa.Column("document_id", sa.String(), nullable=False),
        sa.Column("user_id", sa.String(), nullable=False),
        sa.Column("name", sa.String(), nullable=False),
        sa.Column("source", sa.String(), nullable=False),
        sa.Column("status", sa.String(), default="processing", nullable=False),
        sa.Column("item_count", sa.Integer(), default=0, nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_question_banks_document_id", "question_banks", ["document_id"])
    op.create_index("ix_question_banks_user_id", "question_banks", ["user_id"])
    op.create_table(
        "question_bank_items",
        sa.Column("id", sa.String(), primary_key=True),
        sa.Column("bank_id", sa.String(), nullable=False),
        sa.Column("ordinal", sa.Integer(), nullable=False),
        sa.Column("question", sa.String(), nullable=False),
        sa.Column("answer", sa.String(), nullable=True),
        sa.Column("headline", sa.String(), nullable=True),
        sa.Column("citations", sa.JSON(), nullable=False),
        sa.Column("grounding", sa.JSON(), nullable=True),
        sa.Column("status", sa.String(), default="pending", nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_question_bank_items_bank_id", "question_bank_items", ["bank_id"])


def downgrade() -> None:
    op.drop_index("ix_question_bank_items_bank_id", table_name="question_bank_items")
    op.drop_table("question_bank_items")
    op.drop_index("ix_question_banks_user_id", table_name="question_banks")
    op.drop_index("ix_question_banks_document_id", table_name="question_banks")
    op.drop_table("question_banks")
