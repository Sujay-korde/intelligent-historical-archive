import uuid
from datetime import datetime
from sqlalchemy import Column, DateTime, Integer, String, Text
from sqlalchemy.dialects.postgresql import JSONB, UUID

from backend.app.core.database import Base


class SearchOutboxEvent(Base):
    """
    Transactional Outbox for reliable, versioned event publishing.
    Decouples primary transactional writes in PostgreSQL from asynchronous indexing into Elasticsearch.
    Guarantees:
    - At-least-once durable delivery
    - Monotonic versioning (older events cannot overwrite newer indexed versions)
    - Tombstone preservation for safe deletions
    - Resumable leasing and dead-letter queueing
    """
    __tablename__ = "search_outbox"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    aggregate_type = Column(String(64), nullable=False, default="document", index=True)
    aggregate_id = Column(UUID(as_uuid=True), nullable=False, index=True)
    event_type = Column(String(32), nullable=False, index=True)  # DOCUMENT_CREATED, DOCUMENT_UPDATED, DOCUMENT_DELETED
    payload = Column(JSONB, nullable=False, default=dict)
    version = Column(Integer, nullable=False, default=1)
    status = Column(String(32), nullable=False, default="PENDING", index=True)  # PENDING, PROCESSING, PUBLISHED, FAILED, DEAD_LETTER
    retry_count = Column(Integer, nullable=False, default=0)
    max_retries = Column(Integer, nullable=False, default=5)
    lease_until = Column(DateTime(timezone=True), nullable=True)
    locked_by = Column(String(128), nullable=True)
    error_message = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=datetime.utcnow, nullable=False, index=True)
    processed_at = Column(DateTime(timezone=True), nullable=True)
