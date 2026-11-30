from datetime import datetime
from typing import Any, Dict, Optional
import uuid
from sqlalchemy import (
    Column,
    DateTime,
    ForeignKey,
    String,
    Text,
)
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import relationship

from backend.app.core.database import Base


class MetadataReview(Base):
    """
    Human-in-the-Loop (HITL) Curation Record.
    Tracks human curator approvals, corrections, and rejections of AI-extracted metadata.
    Preserves original values, reviewer identity, rationale, and timestamps.
    """
    __tablename__ = "metadata_reviews"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    document_id = Column(UUID(as_uuid=True), ForeignKey("documents.id", ondelete="CASCADE"), nullable=False, index=True)

    reviewer_id = Column(String(128), nullable=False)
    reviewer_role = Column(String(64), nullable=False)  # INSTITUTION_ADMIN, CURATOR, ARCHIVIST
    target_field = Column(String(64), nullable=False, index=True)  # title, creators, date_raw, subjects, entities, cultural_tradition

    original_value = Column(JSONB, nullable=True)
    reviewed_value = Column(JSONB, nullable=True)  # Proposed or corrected value
    action = Column(String(32), nullable=False, index=True)  # APPROVE, CORRECT, REJECT

    rationale = Column(Text, nullable=True)
    status = Column(String(32), default="PENDING", nullable=False, index=True)  # PENDING, APPLIED, REJECTED

    created_at = Column(DateTime(timezone=True), default=datetime.utcnow, nullable=False, index=True)
    applied_at = Column(DateTime(timezone=True), nullable=True)

    document = relationship("Document", backref="metadata_reviews")
