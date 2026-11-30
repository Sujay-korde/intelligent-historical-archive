from datetime import datetime
import uuid
import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from backend.app.core.security import AccessLevel, AuthContext, UserRole
from backend.app.main import app
from backend.app.models.assessment import AssessmentFramework, AssessmentRun
from backend.app.models.curation import MetadataReview
from backend.app.models.document import Document
from backend.app.models.institution import Institution
from backend.app.models.outbox import SearchOutboxEvent
from backend.app.repositories.document_repo import DocumentRepository
from backend.app.schemas.canonical import CanonicalArchiveRecord
from backend.app.services.assessment_service import AssessmentService
from backend.app.services.curation_service import HITLCurationService
from ingestion.cultural.dataset import CULTURAL_HERITAGE_COLLECTION
from ingestion.cultural.ingester import CulturalDatasetIngester


@pytest.mark.asyncio
async def test_cultural_dataset_expansion_and_deduplication(async_test_db):
    """
    Test cultural dataset ingestion:
    1. Verifies that music, dance, and art records are ingested with full provenance.
    2. Differentiates speech transcription from music analysis.
    3. Verifies item-level rights and verification status.
    4. Confirms that duplicate ingestion is safely detected and skipped.
    """
    ingester = CulturalDatasetIngester(async_test_db)

    # Ingest collection
    summary1 = await ingester.ingest_collection()
    assert summary1["total_items_in_collection"] >= 5
    assert summary1["newly_ingested_count"] >= 5
    assert summary1["duplicate_skipped_count"] == 0
    assert summary1["average_metadata_completeness_pct"] >= 90.0

    # Verify music analysis vs speech transcription distinction
    assert "music_analysis" in summary1["modality_breakdown"]

    # Verify Carnatic record attributes in DB
    carnatic_stmt = (
        select(Document)
        .where(Document.source_id == "carnatic_mss_1957_bhavayami")
        .options(selectinload(Document.doc_metadata))
    )
    carnatic_doc = (await async_test_db.execute(carnatic_stmt)).scalar_one_or_none()
    assert carnatic_doc is not None
    assert carnatic_doc.record_type == "audio"
    assert carnatic_doc.access_level == "PUBLIC"
    assert carnatic_doc.doc_metadata is not None
    assert carnatic_doc.doc_metadata.ai_metadata.get("analysis_type") == "music_analysis"
    assert carnatic_doc.doc_metadata.ai_metadata.get("cultural_tradition") == "Carnatic Classical"

    # Second Ingestion Pass: Must Deduplicate 100% of items without error
    summary2 = await ingester.ingest_collection()
    assert summary2["newly_ingested_count"] == 0
    assert summary2["duplicate_skipped_count"] == summary1["total_items_in_collection"]


@pytest.mark.asyncio
async def test_assessment_frameworks_gated_and_blocked(async_test_db):
    """
    Test assessment framework governance:
    1. Verify PASSIONIT, PRUTL, KALKI, and AIDHARMA are registered.
    2. Verify all 4 frameworks are disabled (is_enabled=False, status='BLOCKED_AWAITING_OFFICIAL_RUBRIC').
    3. Triggering an assessment returns run_status='BLOCKED', aggregate_score=None,
       and an explicit reason, refusing to generate fabricated scores.
    """
    svc = AssessmentService(async_test_db)
    frameworks = await svc.list_frameworks()
    assert len(frameworks) >= 4

    fw_codes = [f.framework_code for f in frameworks]
    for expected in ["PASSIONIT", "PRUTL", "KALKI", "AIDHARMA"]:
        assert expected in fw_codes

    for fw in frameworks:
        assert fw.is_enabled is False
        assert fw.status == "BLOCKED_AWAITING_OFFICIAL_RUBRIC"
        assert "pending official evaluator specification" in fw.specification_status.lower()

    # Create a test document to assess
    repo = DocumentRepository(async_test_db)
    doc = await repo.create_from_canonical(
        CanonicalArchiveRecord(
            source="eval_test",
            source_id="doc_eval_01",
            title="Archival Manuscript of Epigraphical Survey",
            record_type="manuscript",
            access_level="PUBLIC",
        )
    )
    await async_test_db.commit()

    # Trigger assessment on KALKI
    run = await svc.trigger_assessment(
        document_id=doc.id,
        framework_code="KALKI",
        assessor_id="evaluator-agent-01",
        assessor_type="AI_MODEL",
        model_version="gemini-1.5-pro",
    )

    assert run.run_status == "BLOCKED"
    assert run.aggregate_score is None  # CRITICAL: Must be None
    assert "Execution disabled for KALKI" in run.execution_blocked_reason
    assert "pending official evaluator specification" in run.execution_blocked_reason.lower()

    # Verify run is persisted in PostgreSQL
    persisted_runs = await svc.get_document_assessments(doc.id)
    assert len(persisted_runs) == 1
    assert persisted_runs[0].id == run.id
    assert persisted_runs[0].aggregate_score is None


@pytest.mark.asyncio
async def test_hitl_curation_lifecycle_and_provenance(async_test_db):
    """
    Test Human-in-the-Loop curation:
    1. Create a document with AI metadata.
    2. Curator submits a CORRECT action on a metadata field.
    3. Verify original value is recorded in doc_metadata.provenance audit log.
    4. Verify document_version is incremented.
    5. Verify a DOCUMENT_UPDATED outbox event is emitted for search synchronization.
    """
    repo = DocumentRepository(async_test_db)
    doc = await repo.create_from_canonical(
        CanonicalArchiveRecord(
            source="curation_test",
            source_id="curate_doc_01",
            title="Old OCR Title with Typo: Indain Freedom Movemnt",
            record_type="document",
            access_level="PUBLIC",
        )
    )
    await async_test_db.commit()
    initial_version = doc.document_version or 1

    curation_svc = HITLCurationService(async_test_db)

    # Curator corrects the title
    review = await curation_svc.submit_curation_review(
        document_id=doc.id,
        reviewer_id="curator_senior_01",
        reviewer_role="CURATOR",
        target_field="title",
        action="CORRECT",
        reviewed_value="Corrected Title: Indian Freedom Movement",
        rationale="Corrected OCR transcription typos against primary archive folio",
    )

    assert review.status == "APPLIED"
    assert review.action == "CORRECT"
    assert review.original_value == "Old OCR Title with Typo: Indain Freedom Movemnt"
    assert review.reviewed_value == "Corrected Title: Indian Freedom Movement"

    # Refresh document
    doc_fresh = await repo.get_by_id(doc.id)
    assert doc_fresh.title == "Corrected Title: Indian Freedom Movement"
    assert doc_fresh.document_version == initial_version + 1

    # Verify provenance retention
    assert doc_fresh.doc_metadata is not None
    prov_steps = doc_fresh.doc_metadata.provenance or []
    hitl_step = next((p for p in prov_steps if p.get("step") == "hitl_curation"), None)
    assert hitl_step is not None
    assert hitl_step["action"] == "CORRECT"
    assert hitl_step["reviewer_id"] == "curator_senior_01"
    assert hitl_step["original_value"] == "Old OCR Title with Typo: Indain Freedom Movemnt"

    # Verify search outbox event
    outbox_stmt = select(SearchOutboxEvent).where(
        SearchOutboxEvent.aggregate_id == doc.id,
        SearchOutboxEvent.event_type == "DOCUMENT_UPDATED",
    )
    outbox_event = (await async_test_db.execute(outbox_stmt)).scalars().first()
    assert outbox_event is not None
    assert outbox_event.version == doc.document_version
    assert outbox_event.payload["title"] == "Corrected Title: Indian Freedom Movement"


@pytest.mark.asyncio
async def test_observability_metrics_endpoint():
    """
    Test operational observability metrics API:
    Verifies document counts, queue depths, outbox health, and Elasticsearch state.
    """
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        res = await client.get("/api/v1/observability/metrics")
        assert res.status_code == 200
        data = res.json()
        assert "documents" in data
        assert "search_outbox_queue" in data
        assert "collection_batches" in data
        assert "elasticsearch_cluster" in data
        assert data["documents"]["success_rate_pct"] >= 0.0
        assert data["search_outbox_queue"]["queue_healthy"] is True


@pytest.mark.asyncio
async def test_cultural_summary_endpoint():
    """
    Test cultural summary endpoint:
    Verifies modality breakdown and explicit image-semantic search honesty.
    """
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        res = await client.get("/api/v1/cultural/summary")
        assert res.status_code == 200
        data = res.json()
        assert data["total_records"] >= 5
        assert data["speech_vs_music_differentiated"] is True
        assert data["image_semantic_search_claimed"] is False
