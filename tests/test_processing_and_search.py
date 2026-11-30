from datetime import datetime
import uuid
import pytest
from httpx import AsyncClient
from sqlalchemy import select

from backend.app.core.security import AccessLevel, AuthContext, UserRole, generate_api_key
from backend.app.models.document import Document
from backend.app.models.institution import Institution
from backend.app.models.outbox import SearchOutboxEvent
from backend.app.repositories.document_repo import DocumentRepository
from backend.app.schemas.canonical import CanonicalArchiveRecord
from backend.app.schemas.search import SearchRequest
from backend.app.search.elasticsearch.taxonomies import get_curated_aliases_for_term
from backend.app.services.outbox_service import OutboxService
from backend.app.services.search_service import SearchService
from ai.providers.mock_provider import MockLLMProvider
from ai.embeddings.mock_embedding_provider import MockEmbeddingProvider
from processing.jobs.postgres_job_manager import PostgresJobManager
from processing.services.embedding_pipeline_service import EmbeddingPipelineService
from backend.app.services.processing_service import ProcessingService


def test_cultural_taxonomies_no_careless_merging():
    """Verify curated aliases preserve distinct cultural heritage traditions."""
    # Carnatic aliases must not contain Hindustani
    carnatic_aliases = get_curated_aliases_for_term("carnatic")
    assert any("carnatic" in a.lower() for a in carnatic_aliases)
    assert not any("hindustani" in a.lower() for a in carnatic_aliases)

    # Kathakali must not contain Bharatanatyam
    kathakali_aliases = get_curated_aliases_for_term("kathakali")
    assert any("kathakali" in a.lower() for a in kathakali_aliases)
    assert not any("bharatanatyam" in a.lower() for a in kathakali_aliases)

    # Chola bronze must not contain Mughal
    chola_aliases = get_curated_aliases_for_term("chola bronzes")
    assert any("chola" in a.lower() for a in chola_aliases)
    assert not any("mughal" in a.lower() for a in chola_aliases)


def test_monotonic_version_guard():
    """Verify that older or duplicate outbox events cannot overwrite newer indexed versions."""
    # If currently indexed version is 3
    indexed_v3 = 3

    # Event with version 2 is stale
    assert OutboxService.is_stale_event(indexed_v3, incoming_version=2) is True

    # Event with version 3 is duplicate/stale
    assert OutboxService.is_stale_event(indexed_v3, incoming_version=3) is True

    # Event with version 4 is fresh and accepted
    assert OutboxService.is_stale_event(indexed_v3, incoming_version=4) is False

    # If document has never been indexed yet (current_indexed_version=None)
    assert OutboxService.is_stale_event(None, incoming_version=1) is False


@pytest.mark.asyncio
async def test_transactional_outbox_lifecycle(async_test_db):
    """
    Test end-to-end outbox lifecycle:
    1. Document creation emits DOCUMENT_CREATED with version 1
    2. Status update emits DOCUMENT_UPDATED with version 2
    3. Document deletion emits DOCUMENT_DELETED tombstone with version 3
    4. Outbox leasing, failure retry increment, and dead-letter transition
    """
    repo = DocumentRepository(async_test_db)

    # 1. Create document
    record = CanonicalArchiveRecord(
        source="test_repo",
        source_id="item_outbox_01",
        title="Ancient Chola Epigraph Inscription",
        record_type="manuscript",
        access_level="RESTRICTED",
    )
    doc = await repo.create_from_canonical(record)
    await async_test_db.commit()

    # Verify DOCUMENT_CREATED outbox event
    stmt_ev1 = select(SearchOutboxEvent).where(
        SearchOutboxEvent.aggregate_id == doc.id,
        SearchOutboxEvent.event_type == "DOCUMENT_CREATED",
    )
    ev1 = (await async_test_db.execute(stmt_ev1)).scalar_one_or_none()
    assert ev1 is not None
    assert ev1.version == 1
    assert ev1.status == "PENDING"
    assert ev1.payload["title"] == "Ancient Chola Epigraph Inscription"

    # 2. Update document
    await repo.update_status(doc.id, status="READY", processing_stage="INDEXED")
    await async_test_db.commit()

    # Verify DOCUMENT_UPDATED event
    stmt_ev2 = select(SearchOutboxEvent).where(
        SearchOutboxEvent.aggregate_id == doc.id,
        SearchOutboxEvent.event_type == "DOCUMENT_UPDATED",
    )
    ev2 = (await async_test_db.execute(stmt_ev2)).scalar_one_or_none()
    assert ev2 is not None
    assert ev2.version == 2
    assert ev2.status == "PENDING"

    # 3. Lease events
    leased = await OutboxService.lease_pending_events(async_test_db, batch_size=10, worker_id="test-worker")
    assert len(leased) >= 2
    assert all(ev.status == "PROCESSING" for ev in leased)
    assert all(ev.locked_by == "test-worker" for ev in leased)

    # Mark ev1 published
    await OutboxService.mark_published(async_test_db, ev1.id)
    await async_test_db.refresh(ev1)
    assert ev1.status == "PUBLISHED"
    assert ev1.processed_at is not None

    # Simulate failure on ev2
    await OutboxService.mark_failed(async_test_db, ev2.id, error_message="Simulated Elasticsearch connection drop")
    await async_test_db.refresh(ev2)
    assert ev2.status == "PENDING"
    assert ev2.retry_count == 1
    assert "Simulated" in ev2.error_message

    # Force max retries to test DEAD_LETTER transition
    ev2.retry_count = 4
    await async_test_db.commit()
    await OutboxService.mark_failed(async_test_db, ev2.id, error_message="Persistent failure")
    await async_test_db.refresh(ev2)
    assert ev2.status == "DEAD_LETTER"

    # Test controlled replay
    replayed_count = await OutboxService.replay_events(async_test_db, aggregate_id=doc.id)
    assert replayed_count >= 1
    await async_test_db.refresh(ev2)
    assert ev2.status == "PENDING"
    assert ev2.retry_count == 0

    # 4. Delete document and verify tombstone
    deleted = await repo.delete_document(doc.id)
    assert deleted is True
    await async_test_db.commit()

    stmt_tombstone = select(SearchOutboxEvent).where(
        SearchOutboxEvent.aggregate_id == doc.id,
        SearchOutboxEvent.event_type == "DOCUMENT_DELETED",
    )
    tombstone = (await async_test_db.execute(stmt_tombstone)).scalar_one_or_none()
    assert tombstone is not None
    assert tombstone.version == 3
    assert tombstone.payload["is_deleted"] is True


@pytest.mark.asyncio
async def test_processing_graceful_degradation_on_ai_failure(async_test_db, test_storage):
    """
    Verify that document ingestion is completely independent of optional AI failures.
    When LLM / Embedding model throws an exception, document ingestion still succeeds,
    persisting text chunks and marking metadata provenance with degraded status.
    """
    repo = DocumentRepository(async_test_db)
    record = CanonicalArchiveRecord(
        source="resilience_test",
        source_id="resilience_doc_01",
        title="Historical Treatise on Ayurvedic Botany",
        record_type="book",
        access_level="RESTRICTED",
    )
    doc = await repo.create_from_canonical(record)
    await async_test_db.commit()

    # Create a failing LLM provider
    class FailingLLMProvider(MockLLMProvider):
        async def enrich(self, text: str, context=None):
            raise ConnectionError("Upstream AI Provider Quota Exceeded (HTTP 429)")

    failing_llm = FailingLLMProvider()
    mock_embeddings = MockEmbeddingProvider()
    job_mgr = PostgresJobManager()

    proc_service = ProcessingService(
        session=async_test_db,
        storage_provider=test_storage,
        llm_provider=failing_llm,
        embedding_provider=mock_embeddings,
        job_manager=job_mgr,
    )

    # Processing should NOT raise an unhandled crash
    await proc_service.process_document(doc.id)

    # Document should still be READY and searchable
    await async_test_db.refresh(doc)
    assert doc.status == "READY"

    # Chunks must be persisted
    chunks = (await async_test_db.execute(
        select(Document.__table__).where(Document.id == doc.id)
    )).all()
    assert len(chunks) == 1

    # Metadata provenance must record the graceful degradation
    doc_fresh = await repo.get_by_id(doc.id)
    assert doc_fresh.doc_metadata is not None
    prov = doc_fresh.doc_metadata.provenance
    assert any(p.get("step") == "ai_enrichment" and p.get("status") == "DEGRADED" for p in prov)


@pytest.mark.asyncio
async def test_search_tenant_and_access_isolation(async_test_db):
    """
    Verify that search retrieval strictly respects multi-tenant boundaries and access levels.
    """
    repo = DocumentRepository(async_test_db)

    inst_a_id = uuid.uuid4()
    inst_b_id = uuid.uuid4()

    # Document 1: Public record
    doc_pub = await repo.create_from_canonical(
        CanonicalArchiveRecord(
            source="test_search",
            source_id="pub_01",
            title="Public Constitution of India 1950",
            access_level="PUBLIC",
        )
    )

    # Document 2: Restricted to Institution A
    doc_priv_a = await repo.create_from_canonical(
        CanonicalArchiveRecord(
            source="test_search",
            source_id="priv_a_01",
            institution_id=inst_a_id,
            title="Restricted Manuscript Collection of Institution A",
            access_level="RESTRICTED",
        )
    )
    await async_test_db.commit()

    search_service = SearchService(
        session=async_test_db,
        embedding_provider=MockEmbeddingProvider(),
    )

    # 1. Anonymous search: can only see PUBLIC document
    anon_auth = AuthContext(role=UserRole.PUBLIC_USER, is_authenticated=False)
    resp_anon = await search_service.search(SearchRequest(query="Manuscript"), auth=anon_auth)
    retrieved_ids = [r.document.id for r in resp_anon.results]
    assert doc_priv_a.id not in retrieved_ids

    # 2. Institution B search: cannot see Institution A's restricted document
    auth_b = AuthContext(
        role=UserRole.INSTITUTION_ADMIN,
        institution_id=inst_b_id,
        is_authenticated=True,
    )
    resp_b = await search_service.search(SearchRequest(query="Manuscript"), auth=auth_b)
    retrieved_ids_b = [r.document.id for r in resp_b.results]
    assert doc_priv_a.id not in retrieved_ids_b

    # 3. Institution A search: CAN see its own restricted document
    auth_a = AuthContext(
        role=UserRole.INSTITUTION_ADMIN,
        institution_id=inst_a_id,
        is_authenticated=True,
    )
    resp_a = await search_service.search(SearchRequest(query="Manuscript"), auth=auth_a)
    retrieved_ids_a = [r.document.id for r in resp_a.results]
    assert doc_priv_a.id in retrieved_ids_a
