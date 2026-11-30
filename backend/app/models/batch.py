import uuid
from datetime import datetime
from sqlalchemy import Column, DateTime, ForeignKey, Integer, String
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import relationship

from backend.app.core.database import Base


class CollectionBatch(Base):
    __tablename__ = "collection_batches"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    institution_id = Column(UUID(as_uuid=True), ForeignKey("institutions.id", ondelete="CASCADE"), nullable=False, index=True)
    batch_name = Column(String(255), nullable=False)
    batch_reference = Column(String(128), nullable=True)
    package_format = Column(String(64), nullable=False, default="bagit")
    status = Column(String(32), nullable=False, default="RECEIVED", index=True)  # RECEIVED, VALIDATING, QUEUED, PROCESSING, INDEXING_PENDING, READY, FAILED, REVIEW_REQUIRED, PARTIAL_SUCCESS
    total_records = Column(Integer, nullable=False, default=0)
    processed_records = Column(Integer, nullable=False, default=0)
    failed_records = Column(Integer, nullable=False, default=0)
    error_summary = Column(JSONB, nullable=False, default=dict)
    storage_path = Column(String(1024), nullable=True)
    created_by = Column(UUID(as_uuid=True), nullable=True)
    created_at = Column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Relationships
    institution = relationship("Institution", back_populates="batches")
    documents = relationship("Document", back_populates="batch")
    jobs = relationship("ProcessingJob", back_populates="batch", cascade="all, delete-orphan")
