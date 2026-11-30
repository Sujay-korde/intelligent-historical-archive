from datetime import datetime
import logging
from typing import Any, Dict
from fastapi import APIRouter, Depends, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.api.deps import get_db
from backend.app.models.batch import CollectionBatch
from backend.app.models.document import Document
from backend.app.models.job import ProcessingJob
from backend.app.models.outbox import SearchOutboxEvent
from backend.app.search.elasticsearch.client import is_elasticsearch_healthy

logger = logging.getLogger(__name__)

router = APIRouter()


@router.get(
    "/metrics",
    summary="System Operational & Queue Observability Metrics",
    description=(
        "Returns comprehensive real-time observability metrics: document processing counts, "
        "transactional search outbox queue depth, dead-letter count, batch ingestion success rates, "
        "and derived Elasticsearch cluster health."
    ),
)
async def get_observability_metrics(
    db: AsyncSession = Depends(get_db),
) -> Dict[str, Any]:
    # 1. Document Processing Status Breakdown
    doc_status_stmt = select(Document.status, func.count(Document.id)).group_by(Document.status)
    doc_status_rows = (await db.execute(doc_status_stmt)).all()
    doc_status_counts = {row[0]: row[1] for row in doc_status_rows}
    total_docs = sum(doc_status_counts.values())

    # 2. Search Outbox Queue Depths & Retries
    outbox_status_stmt = select(SearchOutboxEvent.status, func.count(SearchOutboxEvent.id)).group_by(SearchOutboxEvent.status)
    outbox_rows = (await db.execute(outbox_status_stmt)).all()
    outbox_counts = {row[0]: row[1] for row in outbox_rows}

    # Dead letter count
    dead_letter_count = outbox_counts.get("DEAD_LETTER", 0)
    pending_outbox = outbox_counts.get("PENDING", 0)
    processing_outbox = outbox_counts.get("PROCESSING", 0)
    published_outbox = outbox_counts.get("PUBLISHED", 0)

    # 3. Batch Ingestion Reliability
    batch_stmt = select(CollectionBatch.status, func.count(CollectionBatch.id)).group_by(CollectionBatch.status)
    batch_rows = (await db.execute(batch_stmt)).all()
    batch_counts = {row[0]: row[1] for row in batch_rows}

    # 4. Processing Job Queues
    job_stmt = select(ProcessingJob.status, func.count(ProcessingJob.id)).group_by(ProcessingJob.status)
    job_rows = (await db.execute(job_stmt)).all()
    job_counts = {row[0]: row[1] for row in job_rows}

    # 5. Elasticsearch Derived Index Health
    es_alive = await is_elasticsearch_healthy()

    # Success rate calculation
    ready_docs = doc_status_counts.get("READY", 0)
    failed_docs = doc_status_counts.get("FAILED", 0)
    ingestion_success_rate = (
        round((ready_docs / (ready_docs + failed_docs)) * 100, 2)
        if (ready_docs + failed_docs) > 0
        else 100.0
    )

    return {
        "timestamp": datetime.utcnow().isoformat(),
        "documents": {
            "total": total_docs,
            "by_status": doc_status_counts,
            "success_rate_pct": ingestion_success_rate,
        },
        "search_outbox_queue": {
            "pending_events": pending_outbox,
            "in_flight_processing": processing_outbox,
            "published_events": published_outbox,
            "dead_letter_quarantined": dead_letter_count,
            "queue_healthy": dead_letter_count == 0,
        },
        "collection_batches": {
            "total": sum(batch_counts.values()),
            "by_status": batch_counts,
        },
        "background_jobs": {
            "total": sum(job_counts.values()),
            "by_status": job_counts,
        },
        "elasticsearch_cluster": {
            "is_connected": es_alive,
            "status": "ONLINE" if es_alive else "OFFLINE_FALLBACK_TO_POSTGRES",
        },
    }
