"""add cascading foreign keys below documents, conversations, and users

Revision ID: 0005
Revises: 0004
Create Date: 2026-12-04
"""
from __future__ import annotations

from alembic import op

revision = "0005"
down_revision = "0004"
branch_labels = None
depends_on = None

_CONSTRAINTS = [
    ("fk_doc_pages_document_id", "doc_pages", "documents", ["document_id"], ["id"]),
    ("fk_chunks_document_id", "chunks", "documents", ["document_id"], ["id"]),
    ("fk_summaries_document_id", "summaries", "documents", ["document_id"], ["id"]),
    ("fk_extractions_document_id", "extractions", "documents", ["document_id"], ["id"]),
    ("fk_question_banks_document_id", "question_banks", "documents", ["document_id"], ["id"]),
    (
        "fk_question_bank_items_bank_id",
        "question_bank_items",
        "question_banks",
        ["bank_id"],
        ["id"],
    ),
    (
        "fk_conversation_documents_document_id",
        "conversation_documents",
        "documents",
        ["document_id"],
        ["id"],
    ),
    (
        "fk_conversation_documents_conversation_id",
        "conversation_documents",
        "conversations",
        ["conversation_id"],
        ["id"],
    ),
    ("fk_messages_conversation_id", "messages", "conversations", ["conversation_id"], ["id"]),
    ("fk_api_keys_user_id", "api_keys", "users", ["user_id"], ["id"]),
]


def upgrade() -> None:
    op.execute("DELETE FROM question_banks WHERE document_id NOT IN (SELECT id FROM documents)")
    op.execute(
        "DELETE FROM question_bank_items WHERE bank_id NOT IN (SELECT id FROM question_banks)"
    )
    op.execute(
        "DELETE FROM conversation_documents "
        "WHERE document_id NOT IN (SELECT id FROM documents) "
        "OR conversation_id NOT IN (SELECT id FROM conversations)"
    )
    op.execute("DELETE FROM messages WHERE conversation_id NOT IN (SELECT id FROM conversations)")
    op.execute("DELETE FROM doc_pages WHERE document_id NOT IN (SELECT id FROM documents)")
    op.execute("DELETE FROM chunks WHERE document_id NOT IN (SELECT id FROM documents)")
    op.execute("DELETE FROM summaries WHERE document_id NOT IN (SELECT id FROM documents)")
    op.execute("DELETE FROM extractions WHERE document_id NOT IN (SELECT id FROM documents)")
    op.execute("DELETE FROM api_keys WHERE user_id NOT IN (SELECT id FROM users)")

    for name, src_table, ref_table, local_cols, remote_cols in _CONSTRAINTS:
        op.create_foreign_key(
            name,
            src_table,
            ref_table,
            local_cols,
            remote_cols,
            ondelete="CASCADE",
            deferrable=True,
            initially="DEFERRED",
        )


def downgrade() -> None:
    for name, src_table, *_ in reversed(_CONSTRAINTS):
        op.drop_constraint(name, src_table, type_="foreignkey")
