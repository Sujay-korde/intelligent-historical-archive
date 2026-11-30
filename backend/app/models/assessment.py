from datetime import datetime
from typing import Any, Dict, List, Optional
import uuid
from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    ForeignKey,
    Numeric,
    String,
    Text,
)
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import relationship

from backend.app.core.database import Base


class AssessmentFramework(Base):
    """
    Registry for analytical assessment frameworks (e.g., PASSIONIT, PRUTL, KALKI, AIDHARMA).
    Execution is strictly disabled by default until official evaluator rubrics and formulas arrive.
    """
    __tablename__ = "assessment_frameworks"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    framework_code = Column(String(32), unique=True, nullable=False, index=True)  # PASSIONIT, PRUTL, KALKI, AIDHARMA
    name = Column(String(128), nullable=False)
    description = Column(Text, nullable=True)

    # Execution gating: STRICTLY FALSE while rubrics are pending from the evaluator
    is_enabled = Column(Boolean, default=False, nullable=False)
    status = Column(
        String(64),
        default="BLOCKED_AWAITING_OFFICIAL_RUBRIC",
        nullable=False,
        index=True,
    )
    specification_status = Column(
        Text,
        default="Pending official formula, weights, and rubric specification from evaluator.",
        nullable=False,
    )

    created_at = Column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    rubrics = relationship("AssessmentRubric", back_populates="framework", cascade="all, delete-orphan")
    runs = relationship("AssessmentRun", back_populates="framework", cascade="all, delete-orphan")


class AssessmentRubric(Base):
    """
    Versioned rubric definitions for an assessment framework.
    Stores dimensions, weights, and scoring rules once officially approved.
    """
    __tablename__ = "assessment_rubrics"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    framework_id = Column(UUID(as_uuid=True), ForeignKey("assessment_frameworks.id", ondelete="CASCADE"), nullable=False, index=True)
    version = Column(String(32), nullable=False)  # e.g., "v0.1.0-draft", "v1.0.0"

    dimensions = Column(JSONB, default=list, nullable=False)  # list of dimension keys/definitions
    weights = Column(JSONB, nullable=True)                     # dimension weights (null until approved)
    scoring_rules = Column(JSONB, nullable=True)               # formula and boundary rules

    is_approved = Column(Boolean, default=False, nullable=False)
    approved_by = Column(String(128), nullable=True)
    approved_at = Column(DateTime(timezone=True), nullable=True)

    created_at = Column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)

    framework = relationship("AssessmentFramework", back_populates="rubrics")
    runs = relationship("AssessmentRun", back_populates="rubric")


class AssessmentRun(Base):
    """
    Instance of an analytical assessment evaluation performed on an archival document.
    """
    __tablename__ = "assessment_runs"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    document_id = Column(UUID(as_uuid=True), ForeignKey("documents.id", ondelete="CASCADE"), nullable=False, index=True)
    framework_id = Column(UUID(as_uuid=True), ForeignKey("assessment_frameworks.id", ondelete="CASCADE"), nullable=False, index=True)
    rubric_id = Column(UUID(as_uuid=True), ForeignKey("assessment_rubrics.id", ondelete="SET NULL"), nullable=True)

    run_status = Column(String(32), default="BLOCKED", nullable=False, index=True)  # BLOCKED, PENDING, RUNNING, COMPLETED, FAILED
    assessor_type = Column(String(32), default="HUMAN", nullable=False)              # HUMAN, AI_MODEL, HYBRID
    assessor_id = Column(String(128), nullable=False)
    model_version = Column(String(64), nullable=True)

    # Aggregate score is strictly NULL while execution is blocked
    aggregate_score = Column(Numeric(5, 2), nullable=True)
    evaluation_summary = Column(Text, nullable=True)
    execution_blocked_reason = Column(Text, nullable=True)

    created_at = Column(DateTime(timezone=True), default=datetime.utcnow, nullable=False, index=True)
    completed_at = Column(DateTime(timezone=True), nullable=True)

    framework = relationship("AssessmentFramework", back_populates="runs")
    rubric = relationship("AssessmentRubric", back_populates="runs")
    document = relationship("Document", backref="assessment_runs")
    dimension_results = relationship("AssessmentDimensionResult", back_populates="assessment_run", cascade="all, delete-orphan")
    reviews = relationship("AssessmentReview", back_populates="assessment_run", cascade="all, delete-orphan")


class AssessmentDimensionResult(Base):
    """
    Fine-grained evaluation per dimension within an assessment run.
    """
    __tablename__ = "assessment_dimension_results"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    assessment_run_id = Column(UUID(as_uuid=True), ForeignKey("assessment_runs.id", ondelete="CASCADE"), nullable=False, index=True)
    dimension_name = Column(String(128), nullable=False)
    dimension_score = Column(Numeric(5, 2), nullable=True)
    confidence = Column(Numeric(4, 3), nullable=True)
    evidence_snippets = Column(JSONB, default=list, nullable=False)
    notes = Column(Text, nullable=True)

    assessment_run = relationship("AssessmentRun", back_populates="dimension_results")


class AssessmentReview(Base):
    """
    Human-in-the-loop audit review on assessment outcomes.
    """
    __tablename__ = "assessment_reviews"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    assessment_run_id = Column(UUID(as_uuid=True), ForeignKey("assessment_runs.id", ondelete="CASCADE"), nullable=False, index=True)
    reviewer_id = Column(String(128), nullable=False)
    review_action = Column(String(32), nullable=False)  # APPROVED, CORRECTED, REJECTED, FLAGGED
    corrections = Column(JSONB, default=dict, nullable=False)
    comments = Column(Text, nullable=True)
    reviewed_at = Column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)

    assessment_run = relationship("AssessmentRun", back_populates="reviews")
