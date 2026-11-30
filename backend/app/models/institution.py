import uuid
from datetime import datetime
from sqlalchemy import Boolean, Column, DateTime, String
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import relationship

from backend.app.core.database import Base


class Institution(Base):
    __tablename__ = "institutions"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    slug = Column(String(64), nullable=False, unique=True, index=True)
    name = Column(String(255), nullable=False)
    institution_type = Column(String(64), nullable=False, default="national_archive")
    country_code = Column(String(3), nullable=False, default="IND")
    contact_email = Column(String(255), nullable=True)
    metadata_ = Column("metadata", JSONB, nullable=False, default=dict)
    is_active = Column(Boolean, nullable=False, default=True, index=True)
    created_at = Column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Relationships
    documents = relationship("Document", back_populates="institution", cascade="all, delete-orphan")
    batches = relationship("CollectionBatch", back_populates="institution", cascade="all, delete-orphan")
    api_keys = relationship("ApiKey", back_populates="institution", cascade="all, delete-orphan")
