import uuid
from datetime import datetime
from sqlalchemy import BigInteger, Column, DateTime, ForeignKey, Integer, Numeric, String, Text, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from backend.app.core.database import Base


class Document(Base):
    __tablename__ = "documents"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    institution_id = Column(UUID(as_uuid=True), ForeignKey("institutions.id", ondelete="SET NULL"), nullable=True, index=True)
    batch_id = Column(UUID(as_uuid=True), ForeignKey("collection_batches.id", ondelete="SET NULL"), nullable=True, index=True)
    source = Column(String(64), nullable=False, index=True)
    source_id = Column(String(255), nullable=False)
    title = Column(Text, nullable=False)
    description = Column(Text, nullable=True)
    record_type = Column(String(64), nullable=False, default="document")
    source_url = Column(String(2048), nullable=True)
    status = Column(String(32), nullable=False, default="INGESTED", index=True)
    processing_stage = Column(String(64), nullable=False, default="INITIAL", index=True)
    quality_score = Column(Numeric(5, 2), default=0.0)

    # Security, tenancy and rights governance
    # CRITICAL: Never default unknown rights or access classifications to public.
    access_level = Column(String(32), nullable=False, default="RESTRICTED", index=True)  # PUBLIC, RESTRICTED, CONFIDENTIAL, EMBARGOED
    license = Column(String(128), nullable=False, default="RESTRICTED_RIGHTS_RESERVED")
    rights_statement = Column(String(255), nullable=True)
    verification_status = Column(String(32), nullable=False, default="UNVERIFIED", index=True)  # UNVERIFIED, VERIFIED, DISPUTED, RESTRICTED
    embargo_until = Column(DateTime(timezone=True), nullable=True)

    # Indexing Lifecycle & Outbox Versioning
    indexing_status = Column(String(32), nullable=False, default="PENDING", index=True)  # PENDING, INDEXING, INDEXED, FAILED, OUTDATED
    document_version = Column(Integer, nullable=False, default=1)
    indexed_at = Column(DateTime(timezone=True), nullable=True)

    created_by = Column(UUID(as_uuid=True), nullable=True)
    created_at = Column(DateTime(timezone=True), default=datetime.utcnow, nullable=False, index=True)
    updated_at = Column(DateTime(timezone=True), default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    __table_args__ = (
        UniqueConstraint("source", "source_id", name="uq_documents_source_source_id"),
    )

    # Relationships
    institution = relationship("Institution", back_populates="documents")
    batch = relationship("CollectionBatch", back_populates="documents")
    media_assets = relationship("DocumentMediaAsset", back_populates="document", cascade="all, delete-orphan")
    doc_metadata = relationship("DocumentMetadata", back_populates="document", uselist=False, cascade="all, delete-orphan")
    chunks = relationship("DocumentChunk", back_populates="document", cascade="all, delete-orphan")
    entities = relationship("DocumentEntity", back_populates="document", cascade="all, delete-orphan")
    jobs = relationship("ProcessingJob", back_populates="document", cascade="all, delete-orphan")
