import logging
from typing import Any, Dict, Optional
import uuid
from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.api.deps import get_current_auth, get_db
from backend.app.core.security import AuthContext, UserRole
from backend.app.models.outbox import SearchOutboxEvent
from backend.app.search.elasticsearch.client import is_elasticsearch_healthy
from backend.app.search.elasticsearch.indexer import ElasticsearchIndexer
from backend.app.services.outbox_service import OutboxService

logger = logging.getLogger(__name__)

router = APIRouter()


class OutboxProcessResponse(BaseModel):
    processed_count: int
    elasticsearch_healthy: bool


class ReindexResponse(BaseModel):
    status: str
    total_documents: int
    indexed_count: int
    error_count: int
    errors: list[str]


class IndexingStatusResponse(BaseModel):
    elasticsearch_healthy: bool
    pending_events: int
    processing_events: int
    published_events: int
    dead_letter_events: int


@router.post("/process-outbox", response_model=OutboxProcessResponse)
async def process_outbox_events(
    batch_size: int = Query(50, ge=1, le=200),
    db: AsyncSession = Depends(get_db),
    auth: AuthContext = Depends(get_current_auth),
) -> OutboxProcessResponse:
    """
    Triggers execution of leased transactional outbox events to synchronize
    PostgreSQL mutations into Elasticsearch.
    """
    indexer = ElasticsearchIndexer()
    processed = await indexer.process_outbox_batch(session=db, batch_size=batch_size)
    es_alive = await is_elasticsearch_healthy()
    return OutboxProcessResponse(
        processed_count=processed,
        elasticsearch_healthy=es_alive,
    )


@router.post("/reindex", response_model=ReindexResponse)
async def trigger_full_reindex(
    db: AsyncSession = Depends(get_db),
    auth: AuthContext = Depends(get_current_auth),
) -> ReindexResponse:
    """
    Authoritative rebuild of Elasticsearch index directly from PostgreSQL source of truth.
    Requires SUPERADMIN or INSTITUTION_ADMIN privileges.
    """
    if not auth.is_superadmin() and auth.role != UserRole.INSTITUTION_ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only administrators can trigger full Elasticsearch reindexing.",
        )

    indexer = ElasticsearchIndexer()
    result = await indexer.reindex_all_from_postgres(session=db)
    if result.get("status") == "error":
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=result.get("message", "Reindexing failed."),
        )

    return ReindexResponse(
        status=result["status"],
        total_documents=result.get("total_documents", 0),
        indexed_count=result.get("indexed_count", 0),
        error_count=result.get("error_count", 0),
        errors=result.get("errors", []),
    )


@router.get("/status", response_model=IndexingStatusResponse)
async def get_indexing_status(
    db: AsyncSession = Depends(get_db),
    auth: AuthContext = Depends(get_current_auth),
) -> IndexingStatusResponse:
    """
    Returns Elasticsearch cluster health and transactional outbox queue statistics.
    """
    es_alive = await is_elasticsearch_healthy()

    async def get_count(status_val: str) -> int:
        stmt = select(func.count(SearchOutboxEvent.id)).where(SearchOutboxEvent.status == status_val)
        return (await db.execute(stmt)).scalar() or 0

    pending = await get_count("PENDING")
    processing = await get_count("PROCESSING")
    published = await get_count("PUBLISHED")
    dead_letter = await get_count("DEAD_LETTER")

    return IndexingStatusResponse(
        elasticsearch_healthy=es_alive,
        pending_events=pending,
        processing_events=processing,
        published_events=published,
        dead_letter_events=dead_letter,
    )


@router.post("/replay")
async def replay_outbox_events(
    aggregate_id: Optional[uuid.UUID] = Query(None),
    db: AsyncSession = Depends(get_db),
    auth: AuthContext = Depends(get_current_auth),
):
    """
    Controlled replay: resets published or dead-letter outbox events back to PENDING.
    """
    if not auth.is_superadmin():
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Superadmin privilege required.")

    count = await OutboxService.replay_events(session=db, aggregate_id=aggregate_id)
    return {"status": "success", "replayed_count": count}
