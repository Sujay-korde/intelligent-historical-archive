"""005_cultural_assessments

Revision ID: 005_cultural_assessments
Revises: 004_outbox_search
Create Date: 2026-11-23 12:00:00.000000

"""
from typing import Sequence, Union
import uuid

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


# revision identifiers, used by Alembic.
revision: str = "005_cultural_assessments"
down_revision: Union[str, None] = "004_outbox_search"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # 1. Assessment Frameworks Registry
    op.create_table(
        "assessment_frameworks",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("framework_code", sa.String(length=32), nullable=False),
        sa.Column("name", sa.String(length=128), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("is_enabled", sa.Boolean(), nullable=False, server_default=sa.text("false")),
        sa.Column("status", sa.String(length=64), nullable=False, server_default="BLOCKED_AWAITING_OFFICIAL_RUBRIC"),
        sa.Column(
            "specification_status",
            sa.Text(),
            nullable=False,
            server_default="Pending official formula, weights, and rubric specification from evaluator.",
        ),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.UniqueConstraint("framework_code", name="uq_assessment_frameworks_code"),
    )
    op.create_index("ix_assessment_frameworks_code", "assessment_frameworks", ["framework_code"])
    op.create_index("ix_assessment_frameworks_status", "assessment_frameworks", ["status"])

    # 2. Assessment Rubrics
    op.create_table(
        "assessment_rubrics",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column(
            "framework_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("assessment_frameworks.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("version", sa.String(length=32), nullable=False),
        sa.Column("dimensions", postgresql.JSONB(astext_type=sa.Text()), nullable=False, server_default="[]"),
        sa.Column("weights", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column("scoring_rules", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column("is_approved", sa.Boolean(), nullable=False, server_default=sa.text("false")),
        sa.Column("approved_by", sa.String(length=128), nullable=True),
        sa.Column("approved_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_assessment_rubrics_framework", "assessment_rubrics", ["framework_id"])

    # 3. Assessment Runs
    op.create_table(
        "assessment_runs",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column(
            "document_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("documents.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "framework_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("assessment_frameworks.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "rubric_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("assessment_rubrics.id", ondelete="SET NULL"),
            nullable=True,
        ),
        sa.Column("run_status", sa.String(length=32), nullable=False, server_default="BLOCKED"),
        sa.Column("assessor_type", sa.String(length=32), nullable=False, server_default="HUMAN"),
        sa.Column("assessor_id", sa.String(length=128), nullable=False),
        sa.Column("model_version", sa.String(length=64), nullable=True),
        sa.Column("aggregate_score", sa.Numeric(precision=5, scale=2), nullable=True),
        sa.Column("evaluation_summary", sa.Text(), nullable=True),
        sa.Column("execution_blocked_reason", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("completed_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.create_index("ix_assessment_runs_doc", "assessment_runs", ["document_id"])
    op.create_index("ix_assessment_runs_framework", "assessment_runs", ["framework_id"])
    op.create_index("ix_assessment_runs_status", "assessment_runs", ["run_status"])

    # 4. Dimension Results
    op.create_table(
        "assessment_dimension_results",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column(
            "assessment_run_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("assessment_runs.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("dimension_name", sa.String(length=128), nullable=False),
        sa.Column("dimension_score", sa.Numeric(precision=5, scale=2), nullable=True),
        sa.Column("confidence", sa.Numeric(precision=4, scale=3), nullable=True),
        sa.Column("evidence_snippets", postgresql.JSONB(astext_type=sa.Text()), nullable=False, server_default="[]"),
        sa.Column("notes", sa.Text(), nullable=True),
    )
    op.create_index("ix_dim_results_run", "assessment_dimension_results", ["assessment_run_id"])

    # 5. Assessment Reviews
    op.create_table(
        "assessment_reviews",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column(
            "assessment_run_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("assessment_runs.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("reviewer_id", sa.String(length=128), nullable=False),
        sa.Column("review_action", sa.String(length=32), nullable=False),
        sa.Column("corrections", postgresql.JSONB(astext_type=sa.Text()), nullable=False, server_default="{}"),
        sa.Column("comments", sa.Text(), nullable=True),
        sa.Column("reviewed_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_assessment_reviews_run", "assessment_reviews", ["assessment_run_id"])

    # 6. Metadata HITL Reviews
    op.create_table(
        "metadata_reviews",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column(
            "document_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("documents.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("reviewer_id", sa.String(length=128), nullable=False),
        sa.Column("reviewer_role", sa.String(length=64), nullable=False),
        sa.Column("target_field", sa.String(length=64), nullable=False),
        sa.Column("original_value", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column("reviewed_value", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column("action", sa.String(length=32), nullable=False),
        sa.Column("rationale", sa.Text(), nullable=True),
        sa.Column("status", sa.String(length=32), nullable=False, server_default="PENDING"),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("applied_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.create_index("ix_metadata_reviews_doc", "metadata_reviews", ["document_id"])
    op.create_index("ix_metadata_reviews_field", "metadata_reviews", ["target_field"])
    op.create_index("ix_metadata_reviews_status", "metadata_reviews", ["status"])

    # 7. Seed Initial Assessment Frameworks (Explicitly Blocked and Disabled)
    frameworks_table = sa.table(
        "assessment_frameworks",
        sa.column("id", postgresql.UUID(as_uuid=True)),
        sa.column("framework_code", sa.String),
        sa.column("name", sa.String),
        sa.column("description", sa.Text),
        sa.column("is_enabled", sa.Boolean),
        sa.column("status", sa.String),
        sa.column("specification_status", sa.Text),
    )

    framework_seeds = [
        {
            "id": uuid.uuid4(),
            "framework_code": "PASSIONIT",
            "name": "PASSIONIT Archival Assessment Framework",
            "description": "Evaluation framework assessing emotional resonance, cultural passion, institutional stewardship, and narrative impact.",
            "is_enabled": False,
            "status": "BLOCKED_AWAITING_OFFICIAL_RUBRIC",
            "specification_status": "Execution disabled. Scoring dimensions, weights, and formulas pending official evaluator specification.",
        },
        {
            "id": uuid.uuid4(),
            "framework_code": "PRUTL",
            "name": "PRUTL Provenance & Reliability Assessment Framework",
            "description": "Critical reliability assessment evaluating primary source authenticity, utility, lineage fidelity, and archival trust.",
            "is_enabled": False,
            "status": "BLOCKED_AWAITING_OFFICIAL_RUBRIC",
            "specification_status": "Execution disabled. Scoring dimensions, weights, and formulas pending official evaluator specification.",
        },
        {
            "id": uuid.uuid4(),
            "framework_code": "KALKI",
            "name": "KALKI Temporal Significance & Transformation Assessment Framework",
            "description": "Longitudinal historical impact framework assessing epochal transition, paradigm shifts, and transformative legacy.",
            "is_enabled": False,
            "status": "BLOCKED_AWAITING_OFFICIAL_RUBRIC",
            "specification_status": "Execution disabled. Scoring dimensions, weights, and formulas pending official evaluator specification.",
        },
        {
            "id": uuid.uuid4(),
            "framework_code": "AIDHARMA",
            "name": "AIDHARMA Archival Integrity & Ethical Stewardship Framework",
            "description": "Ethical and cultural integrity framework governing respectful representation, rights attribution, and cultural dharma.",
            "is_enabled": False,
            "status": "BLOCKED_AWAITING_OFFICIAL_RUBRIC",
            "specification_status": "Execution disabled. Scoring dimensions, weights, and formulas pending official evaluator specification.",
        },
    ]

    op.bulk_insert(frameworks_table, framework_seeds)


def downgrade() -> None:
    op.drop_table("metadata_reviews")
    op.drop_table("assessment_reviews")
    op.drop_table("assessment_dimension_results")
    op.drop_table("assessment_runs")
    op.drop_table("assessment_rubrics")
    op.drop_table("assessment_frameworks")
