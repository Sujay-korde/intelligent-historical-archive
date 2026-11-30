from datetime import datetime
import logging
from typing import Any, Dict, List, Optional
import uuid
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from backend.app.core.config import settings
from backend.app.models.chunk import DocumentChunk
from backend.app.models.document import Document
from backend.app.models.metadata import DocumentMetadata
from backend.app.search.elasticsearch.client import get_elasticsearch_client, is_elasticsearch_healthy
from backend.app.search.elasticsearch.index_mappings import (
    CHUNKS_INDEX_ALIAS,
    CHUNKS_INDEX_V1,
    CHUNKS_MAPPING_V1,
    DOCUMENTS_INDEX_ALIAS,
    DOCUMENTS_INDEX_V1,
    DOCUMENTS_MAPPING_V1,
)
from backend.app.services.outbox_service import OutboxService

logger = logging.getLogger(__name__)


class ElasticsearchIndexer:
    """
    Manages indexing synchronization between authoritative PostgreSQL records and Elasticsearch.
    Handles:
    - Schema creation and index aliases (ika_documents -> ika_documents_v1)
    - Document and chunk transformations
    - Idempotent upserts and tombstone deletions
    - Monotonic versioning guards (outbox events cannot overwrite newer data)
    - Full reindexing rebuilds from PostgreSQL source of truth
    """

    def __init__(self):
        self.client = get_elasticsearch_client()

    async def create_indices_if_not_exist(self) -> None:
        """Creates versioned indices and binds alias pointers idempotently."""
        if not await is_elasticsearch_healthy():
            logger.warning("Elasticsearch unavailable. Skipping index creation.")
            return

        # 1. Documents Index
        doc_exists = await self.client.indices.exists(index=DOCUMENTS_INDEX_V1)
        if not doc_exists:
            await self.client.indices.create(
                index=DOCUMENTS_INDEX_V1,
                body=DOCUMENTS_MAPPING_V1,
            )
            await self.client.indices.put_alias(
                index=DOCUMENTS_INDEX_V1,
                name=DOCUMENTS_INDEX_ALIAS,
            )
            logger.info(f"Created index {DOCUMENTS_INDEX_V1} with alias {DOCUMENTS_INDEX_ALIAS}")

        # 2. Chunks Index
        chunk_exists = await self.client.indices.exists(index=CHUNKS_INDEX_V1)
        if not chunk_exists:
            await self.client.indices.create(
                index=CHUNKS_INDEX_V1,
                body=CHUNKS_MAPPING_V1,
            )
            await self.client.indices.put_alias(
                index=CHUNKS_INDEX_V1,
                name=CHUNKS_INDEX_ALIAS,
            )
            logger.info(f"Created index {CHUNKS_INDEX_V1} with alias {CHUNKS_INDEX_ALIAS}")

    def build_document_payload(self, doc: Document) -> Dict[str, Any]:
        """Transforms a PostgreSQL Document and metadata into the Elasticsearch contract."""
        meta: Optional[DocumentMetadata] = doc.doc_metadata
        chunks: List[DocumentChunk] = doc.chunks or []

        # Aggregate full content from chunks
        aggregated_content = " ".join([c.content for c in sorted(chunks, key=lambda x: x.chunk_index) if c.content])

        # Date parsing
        date_start_year = None
        date_end_year = None
        if meta and meta.date_start:
            try:
                date_start_year = meta.date_start.year
            except Exception:
                pass
        if meta and meta.date_end:
            try:
                date_end_year = meta.date_end.year
            except Exception:
                pass

        creators_list = []
        if meta and meta.creators:
            for c in meta.creators:
                if isinstance(c, dict) and "name" in c:
                    creators_list.append(c["name"])
                elif isinstance(c, str):
                    creators_list.append(c)

        subjects_list = meta.subjects if meta and meta.subjects else []
        cultural_tradition = meta.cultural_tradition if meta and hasattr(meta, "cultural_tradition") else None
        artistic_medium = meta.artistic_medium if meta and hasattr(meta, "artistic_medium") else None
        geographical_region = meta.geographical_region if meta and hasattr(meta, "geographical_region") else None

        return {
            "document_id": str(doc.id),
            "institution_id": str(doc.institution_id) if doc.institution_id else None,
            "batch_id": str(doc.batch_id) if doc.batch_id else None,
            "title": doc.title,
            "normalized_title": doc.title.lower(),
            "description": doc.description or "",
            "content": aggregated_content,
            "record_type": doc.record_type,
            "media_type": doc.record_type,
            "source": doc.source,
            "source_id": doc.source_id,
            "language": meta.language if meta and meta.language else "English",
            "script": "Latin" if (meta and meta.language == "English") else "Devanagari",
            "cultural_tradition": cultural_tradition,
            "artistic_medium": artistic_medium,
            "geographical_region": geographical_region,
            "location": meta.locations[0] if meta and meta.locations else None,
            "date_start": date_start_year,
            "date_end": date_end_year,
            "date_raw": meta.date_raw if meta else None,
            "creators": creators_list,
            "subjects": subjects_list,
            "access_level": doc.access_level,
            "license": doc.license,
            "rights_statement": doc.rights_statement,
            "verification_status": doc.verification_status,
            "quality_score": float(doc.quality_score or 0.0),
            "document_version": doc.document_version,
            "status": doc.status,
            "indexed_at": datetime.utcnow().isoformat(),
        }

    async def index_document(self, doc: Document) -> bool:
        """Indexes a single document and its passage chunks into Elasticsearch."""
        if not await is_elasticsearch_healthy():
            return False

        doc_payload = self.build_document_payload(doc)

        # Index document into alias
        await self.client.index(
            index=DOCUMENTS_INDEX_ALIAS,
            id=str(doc.id),
            document=doc_payload,
            refresh=True,
        )

        # Index document chunks
        if doc.chunks:
            for chunk in doc.chunks:
                chunk_payload = {
                    "chunk_id": str(chunk.id),
                    "document_id": str(doc.id),
                    "institution_id": str(doc.institution_id) if doc.institution_id else None,
                    "chunk_index": chunk.chunk_index,
                    "page_number": chunk.page_number,
                    "content": chunk.content,
                    "token_count": chunk.token_count,
                    "access_level": doc.access_level,
                    "indexed_at": datetime.utcnow().isoformat(),
                }
                await self.client.index(
                    index=CHUNKS_INDEX_ALIAS,
                    id=str(chunk.id),
                    document=chunk_payload,
                )

        return True

    async def delete_document(self, document_id: uuid.UUID) -> bool:
        """Deletes a document and its chunks from Elasticsearch."""
        if not await is_elasticsearch_healthy():
            return False

        try:
            await self.client.delete(index=DOCUMENTS_INDEX_ALIAS, id=str(document_id), ignore=[404])
            # Delete associated chunks
            await self.client.delete_by_query(
                index=CHUNKS_INDEX_ALIAS,
                body={"query": {"term": {"document_id": str(document_id)}}},
                ignore=[404],
            )
            return True
        except Exception as e:
            logger.error(f"Failed to delete document {document_id} from Elasticsearch: {e}")
            return False

    async def process_outbox_batch(self, session: AsyncSession, batch_size: int = 50) -> int:
        """
        Consumes a batch of outbox events, checks monotonic versioning,
        and applies updates/deletions to Elasticsearch.
        """
        events = await OutboxService.lease_pending_events(session, batch_size=batch_size)
        if not events:
            return 0

        es_healthy = await is_elasticsearch_healthy()
        processed_count = 0

        for ev in events:
            try:
                if not es_healthy:
                    # Elasticsearch is currently offline; release lease and backoff
                    ev.status = "PENDING"
                    ev.lease_until = None
                    ev.locked_by = None
                    continue

                doc_id = ev.aggregate_id
                event_version = ev.version

                # Check current indexed version in ES (version guard)
                current_indexed_version = None
                try:
                    existing = await self.client.get(index=DOCUMENTS_INDEX_ALIAS, id=str(doc_id))
                    if existing and existing.get("found"):
                        current_indexed_version = existing["_source"].get("document_version")
                except Exception:
                    pass

                # Guard against stale/out-of-order events
                if OutboxService.is_stale_event(current_indexed_version, event_version):
                    logger.info(f"Discarding stale event {ev.id} for doc {doc_id} (event v{event_version} <= indexed v{current_indexed_version})")
                    await OutboxService.mark_published(session, ev.id)
                    processed_count += 1
                    continue

                if ev.event_type == "DOCUMENT_DELETED":
                    await self.delete_document(doc_id)
                    await OutboxService.mark_published(session, ev.id)
                    processed_count += 1
                else:
                    # DOCUMENT_CREATED or DOCUMENT_UPDATED
                    # Fetch fresh document from PostgreSQL
                    stmt = (
                        select(Document)
                        .where(Document.id == doc_id)
                        .options(
                            selectinload(Document.doc_metadata),
                            selectinload(Document.chunks),
                        )
                    )
                    res = await session.execute(stmt)
                    doc = res.scalar_one_or_none()

                    if doc:
                        await self.index_document(doc)
                        doc.indexing_status = "INDEXED"
                        doc.indexed_at = datetime.utcnow()
                        await OutboxService.mark_published(session, ev.id)
                        processed_count += 1
                    else:
                        # Document was deleted before indexing
                        await OutboxService.mark_published(session, ev.id)
                        processed_count += 1

            except Exception as e:
                logger.exception(f"Error processing outbox event {ev.id}: {e}")
                await OutboxService.mark_failed(session, ev.id, str(e))

        await session.commit()
        return processed_count

    async def reindex_all_from_postgres(self, session: AsyncSession) -> Dict[str, Any]:
        """
        Authoritative rebuild of entire Elasticsearch indices from PostgreSQL source of truth.
        """
        await self.create_indices_if_not_exist()
        if not await is_elasticsearch_healthy():
            return {"status": "error", "message": "Elasticsearch cluster is unreachable."}

        stmt = (
            select(Document)
            .options(
                selectinload(Document.doc_metadata),
                selectinload(Document.chunks),
            )
        )
        res = await session.execute(stmt)
        docs = res.scalars().all()

        indexed_count = 0
        errors = []

        for doc in docs:
            try:
                await self.index_document(doc)
                doc.indexing_status = "INDEXED"
                doc.indexed_at = datetime.utcnow()
                indexed_count += 1
            except Exception as e:
                errors.append(f"Document {doc.id}: {str(e)}")
                doc.indexing_status = "FAILED"

        await session.commit()
        return {
            "status": "success" if not errors else "partial",
            "total_documents": len(docs),
            "indexed_count": indexed_count,
            "error_count": len(errors),
            "errors": errors[:10],
        }
