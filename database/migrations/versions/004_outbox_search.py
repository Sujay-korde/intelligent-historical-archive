"""004_outbox_search

Revision ID: 004_outbox_search
Revises: 003_foundation_sec_ingest
Create Date: 2026-11-23 00:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


# revision identifiers, used by Alembic.
revision: str = "004_outbox_search"
down_revision: Union[str, None] = "003_foundation_sec_ingest"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # 1. Search Outbox table
    op.create_table(
        "search_outbox",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("aggregate_type", sa.String(length=64), nullable=False, server_default="document"),
        sa.Column("aggregate_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("event_type", sa.String(length=32), nullable=False),
        sa.Column("payload", postgresql.JSONB(astext_type=sa.Text()), nullable=False, server_default="{}"),
        sa.Column("version", sa.Integer(), nullable=False, server_default="1"),
        sa.Column("status", sa.String(length=32), nullable=False, server_default="PENDING"),
        sa.Column("retry_count", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("max_retries", sa.Integer(), nullable=False, server_default="5"),
        sa.Column("lease_until", sa.DateTime(timezone=True), nullable=True),
        sa.Column("locked_by", sa.String(length=128), nullable=True),
        sa.Column("error_message", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("processed_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.create_index("ix_search_outbox_status", "search_outbox", ["status"])
    op.create_index("ix_search_outbox_aggregate", "search_outbox", ["aggregate_type", "aggregate_id"])
    op.create_index("ix_search_outbox_created_at", "search_outbox", ["created_at"])

    # 2. Add indexing columns to documents
    op.add_column(
        "documents",
        sa.Column("indexing_status", sa.String(length=32), nullable=False, server_default="PENDING"),
    )
    op.add_column(
        "documents",
        sa.Column("document_version", sa.Integer(), nullable=False, server_default="1"),
    )
    op.add_column(
        "documents",
        sa.Column("indexed_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.create_index("ix_documents_indexing_status", "documents", ["indexing_status"])

    # 3. Seed outbox events for all existing documents so they are queued for Elasticsearch
    op.execute(
        """
        INSERT INTO search_outbox (aggregate_type, aggregate_id, event_type, version, status, payload)
        SELECT 
            'document',
            id,
            'DOCUMENT_CREATED',
            1,
            'PENDING',
            jsonb_build_object(
                'document_id', id,
                'title', title,
                'source', source,
                'source_id', source_id,
                'record_type', record_type,
                'status', status,
                'institution_id', institution_id,
                'access_level', access_level,
                'verification_status', verification_status,
                'version', 1
            )
        FROM documents;
        """
    )


def downgrade() -> None:
    op.drop_index("ix_documents_indexing_status", table_name="documents")
    op.drop_column("documents", "indexed_at")
    op.drop_column("documents", "document_version")
    op.drop_column("documents", "indexing_status")

    op.drop_index("ix_search_outbox_created_at", table_name="search_outbox")
    op.drop_index("ix_search_outbox_aggregate", table_name="search_outbox")
    op.drop_index("ix_search_outbox_status", table_name="search_outbox")
    op.drop_table("search_outbox")
