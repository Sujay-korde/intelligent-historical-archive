"""003_foundation_sec_ingest

Revision ID: 003_foundation_sec_ingest
Revises: 002_vector_768_dim
Create Date: 2026-11-23 00:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


# revision identifiers, used by Alembic.
revision: str = "003_foundation_sec_ingest"
down_revision: Union[str, None] = "002_vector_768_dim"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # 1. Institutions table
    op.create_table(
        "institutions",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("slug", sa.String(length=64), nullable=False),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("institution_type", sa.String(length=64), nullable=False, server_default="national_archive"),
        sa.Column("country_code", sa.String(length=3), nullable=False, server_default="IND"),
        sa.Column("contact_email", sa.String(length=255), nullable=True),
        sa.Column("metadata", postgresql.JSONB(astext_type=sa.Text()), nullable=False, server_default="{}"),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default="true"),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.UniqueConstraint("slug", name="uq_institutions_slug"),
    )
    op.create_index("ix_institutions_slug", "institutions", ["slug"])
    op.create_index("ix_institutions_is_active", "institutions", ["is_active"])

    # Seed default system institution for backward compatibility
    op.execute(
        """
        INSERT INTO institutions (id, slug, name, institution_type, country_code, contact_email, metadata, is_active)
        VALUES (
            'a0000000-0000-0000-0000-000000000001',
            'national-cultural-archive',
            'National Cultural & Historical Archive',
            'national_archive',
            'IND',
            'custodian@archive.vit.ac.in',
            '{"description": "Primary custodian institution for public historical and cultural records."}',
            true
        )
        ON CONFLICT (slug) DO NOTHING;
        """
    )

    # 2. Collection Batches table
    op.create_table(
        "collection_batches",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("institution_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("institutions.id", ondelete="CASCADE"), nullable=False),
        sa.Column("batch_name", sa.String(length=255), nullable=False),
        sa.Column("batch_reference", sa.String(length=128), nullable=True),
        sa.Column("package_format", sa.String(length=64), nullable=False, server_default="bagit"),
        sa.Column("status", sa.String(length=32), nullable=False, server_default="RECEIVED"),
        sa.Column("total_records", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("processed_records", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("failed_records", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("error_summary", postgresql.JSONB(astext_type=sa.Text()), nullable=False, server_default="{}"),
        sa.Column("storage_path", sa.String(length=1024), nullable=True),
        sa.Column("created_by", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_collection_batches_institution_id", "collection_batches", ["institution_id"])
    op.create_index("ix_collection_batches_status", "collection_batches", ["status"])

    # 3. API Keys / Auth table
    op.create_table(
        "api_keys",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("key_hash", sa.String(length=128), nullable=False),
        sa.Column("key_prefix", sa.String(length=16), nullable=False),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("institution_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("institutions.id", ondelete="CASCADE"), nullable=True),
        sa.Column("role", sa.String(length=32), nullable=False, server_default="RESEARCHER"),
        sa.Column("permissions", postgresql.JSONB(astext_type=sa.Text()), nullable=False, server_default="[]"),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default="true"),
        sa.Column("rate_limit_rpm", sa.Integer(), nullable=False, server_default="60"),
        sa.Column("last_used_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.UniqueConstraint("key_hash", name="uq_api_keys_key_hash"),
    )
    op.create_index("ix_api_keys_key_hash", "api_keys", ["key_hash"])
    op.create_index("ix_api_keys_key_prefix", "api_keys", ["key_prefix"])
    op.create_index("ix_api_keys_institution_id", "api_keys", ["institution_id"])

    # 4. Alter Documents table for tenancy, security, and access control
    # Crucial security rule: NEVER default unknown rights or access classifications to public!
    op.add_column("documents", sa.Column("institution_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("institutions.id", ondelete="SET NULL"), nullable=True))
    op.add_column("documents", sa.Column("batch_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("collection_batches.id", ondelete="SET NULL"), nullable=True))
    op.add_column("documents", sa.Column("access_level", sa.String(length=32), nullable=False, server_default="RESTRICTED"))
    op.add_column("documents", sa.Column("license", sa.String(length=128), nullable=False, server_default="RESTRICTED_RIGHTS_RESERVED"))
    op.add_column("documents", sa.Column("rights_statement", sa.String(length=255), nullable=True))
    op.add_column("documents", sa.Column("verification_status", sa.String(length=32), nullable=False, server_default="UNVERIFIED"))
    op.add_column("documents", sa.Column("embargo_until", sa.DateTime(timezone=True), nullable=True))

    op.create_index("ix_documents_institution_id", "documents", ["institution_id"])
    op.create_index("ix_documents_batch_id", "documents", ["batch_id"])
    op.create_index("ix_documents_access_level", "documents", ["access_level"])
    op.create_index("ix_documents_verification_status", "documents", ["verification_status"])

    # Assign existing 52 records to the default national cultural archive institution with PUBLIC access
    op.execute(
        """
        UPDATE documents
        SET institution_id = 'a0000000-0000-0000-0000-000000000001',
            access_level = 'PUBLIC',
            license = 'Public Domain',
            verification_status = 'VERIFIED'
        WHERE institution_id IS NULL;
        """
    )

    # 5. Alter ProcessingJobs table for batch tracking and error classification
    op.add_column("processing_jobs", sa.Column("batch_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("collection_batches.id", ondelete="CASCADE"), nullable=True))
    op.add_column("processing_jobs", sa.Column("error_type", sa.String(length=64), nullable=True))
    op.create_index("ix_processing_jobs_batch_id", "processing_jobs", ["batch_id"])


def downgrade() -> None:
    op.drop_index("ix_processing_jobs_batch_id", table_name="processing_jobs")
    op.drop_column("processing_jobs", "error_type")
    op.drop_column("processing_jobs", "batch_id")

    op.drop_index("ix_documents_verification_status", table_name="documents")
    op.drop_index("ix_documents_access_level", table_name="documents")
    op.drop_index("ix_documents_batch_id", table_name="documents")
    op.drop_index("ix_documents_institution_id", table_name="documents")

    op.drop_column("documents", "embargo_until")
    op.drop_column("documents", "verification_status")
    op.drop_column("documents", "rights_statement")
    op.drop_column("documents", "license")
    op.drop_column("documents", "access_level")
    op.drop_column("documents", "batch_id")
    op.drop_column("documents", "institution_id")

    op.drop_table("api_keys")
    op.drop_table("collection_batches")
    op.drop_table("institutions")
