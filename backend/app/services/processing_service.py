from datetime import datetime
import logging
from pathlib import Path
from typing import Any, Dict, List, Optional
import uuid
from sqlalchemy.ext.asyncio import AsyncSession

from ai.base import EmbeddingProvider, ExtractedEnrichment, LLMProvider
from ai.services.enrichment_service import EnrichmentService
from backend.app.core.config import settings
from backend.app.models.document import Document
from backend.app.models.metadata import DocumentMetadata
from backend.app.repositories.chunk_repo import ChunkRepository
from backend.app.repositories.document_repo import DocumentRepository
from backend.app.repositories.entity_repo import EntityRepository
from processing.base import BaseProcessor, ExtractedContent, ExtractedPage
from processing.chunking.base import BaseChunker
from processing.chunking.text_chunker import TextChunker
from processing.jobs.base import JobManager
from processing.registry import ProcessorRegistry, get_default_registry
from processing.services.embedding_pipeline_service import EmbeddingPipelineService
from storage.base import StorageProvider
from storage.local_storage import LocalStorageProvider

logger = logging.getLogger(__name__)


class ProcessingService:
    """
    Decoupled, observable document processing pipeline orchestrator.
    Stages:
    1. Text Extraction & OCR (`extract_content_stage`)
    2. Optional AI Enrichment & NER (`enrich_stage`)
    3. Structural Sliding-Window Chunking (`chunking_stage`)
    4. Neural Embeddings (`embeddings_stage`)
    5. Quality Scoring & Indexing State Synchronization

    Resilience Guarantees:
    - Independent execution: Every stage can run standalone.
    - Graceful degradation: Ingestion completes even if optional AI/embedding models fail or timeout.
    - Provenance capture: Source references, page numbers, timestamps, and model versions are recorded.
    """

    def __init__(
        self,
        session: AsyncSession,
        storage_provider: StorageProvider,
        llm_provider: LLMProvider,
        embedding_provider: EmbeddingProvider,
        job_manager: JobManager,
        chunker: Optional[BaseChunker] = None,
    ):
        self.session = session
        self.storage_provider = storage_provider
        self.llm_provider = llm_provider
        self.embedding_provider = embedding_provider
        self.job_manager = job_manager
        self.chunker: BaseChunker = chunker or TextChunker()
        self.registry: ProcessorRegistry = get_default_registry()
        self.enrichment_service = EnrichmentService(provider=self.llm_provider)
        self.embedding_pipeline = EmbeddingPipelineService(
            session=self.session,
            embedding_provider=self.embedding_provider,
            chunker=self.chunker,
        )

    def _select_processor(self, mime_type: str, file_name: str) -> BaseProcessor:
        try:
            return self.registry.get_processor(mime_type=mime_type, file_path=file_name)
        except Exception:
            return self.registry.get_processor(extension="pdf")

    async def extract_content_stage(self, doc: Document) -> ExtractedContent:
        """Stage 1: Extract master text via format processor or Tesseract OCR."""
        file_found = False
        extracted_content = None

        if doc.media_assets:
            asset = doc.media_assets[0]
            if isinstance(self.storage_provider, LocalStorageProvider):
                local_path = self.storage_provider.get_local_path(asset.storage_key)
                if local_path.exists():
                    processor = self._select_processor(asset.mime_type, local_path.name)
                    extracted_content = await processor.extract_content(local_path)
                    file_found = True

        if file_found and extracted_content and (extracted_content.full_text or "").strip():
            # Prepend canonical title/creator/description header to chunk 0 for cross-lingual & metadata recall
            header_parts = [f"Title: {doc.title}"]
            if doc.doc_metadata and doc.doc_metadata.creators:
                c_str = ", ".join(c.get("name", "") for c in doc.doc_metadata.creators if isinstance(c, dict) and c.get("name"))
                if c_str:
                    header_parts.append(f"Creator: {c_str}")
            if doc.description:
                header_parts.append(f"Description: {doc.description}")
            header = "\n".join(header_parts)
            if doc.title.lower() not in extracted_content.full_text[:400].lower():
                extracted_content.full_text = f"{header}\n\n{extracted_content.full_text}"
                if extracted_content.pages:
                    extracted_content.pages[0].text = f"{header}\n\n{extracted_content.pages[0].text}"
        elif not file_found or not extracted_content or not (extracted_content.full_text or "").strip():
            # Fallback to structured title, creator, and metadata text
            desc = doc.description or f"Archival document on {doc.title}"
            creator_str = ""
            if doc.doc_metadata and doc.doc_metadata.creators:
                creator_str = ", ".join([c.get("name", "") for c in doc.doc_metadata.creators if isinstance(c, dict) and c.get("name")])
            date_str = doc.doc_metadata.date_raw if (doc.doc_metadata and doc.doc_metadata.date_raw) else ""
            subj_str = ", ".join(doc.doc_metadata.subjects) if (doc.doc_metadata and doc.doc_metadata.subjects) else ""
            full_text = f"Title: {doc.title}\nCreator: {creator_str}\nDate: {date_str}\nSubjects: {subj_str}\nDescription: {desc}\nArchival Format: {doc.record_type}\nSource: {doc.source} ({doc.source_id})"
            extracted_content = ExtractedContent(
                pages=[ExtractedPage(page_number=1, text=full_text)],
                total_pages=1,
                full_text=full_text,
            )

        return extracted_content

    async def enrich_stage(
        self,
        document_id: uuid.UUID,
        title: str,
        text: str,
    ) -> Optional[ExtractedEnrichment]:
        """Stage 2: AI metadata enrichment and Named Entity Recognition (non-fatal if degraded)."""
        try:
            ai_resp = await self.enrichment_service.enrich_and_persist(
                session=self.session,
                document_id=document_id,
                text=text,
                context={"title": title},
            )
            return ai_resp.data
        except Exception as e:
            logger.warning(f"AI enrichment failed for document {document_id}: {e}")
            # Record degradation in metadata provenance
            doc_repo = DocumentRepository(self.session)
            doc = await doc_repo.get_by_id(document_id)
            if doc and doc.doc_metadata:
                prov = list(doc.doc_metadata.provenance or [])
                prov.append({
                    "step": "ai_enrichment",
                    "status": "DEGRADED",
                    "error": str(e),
                    "model_name": getattr(settings, "GEMINI_MODEL", "gemini-flash-lite"),
                    "timestamp": datetime.utcnow().isoformat(),
                })
                doc.doc_metadata.provenance = prov
            return None

    async def chunking_stage(self, extracted_content: ExtractedContent) -> List[Any]:
        """Stage 3: Sliding window chunking with token constraints and page boundaries."""
        return self.embedding_pipeline.create_chunks(
            extracted_content,
            max_tokens=settings.MAX_CHUNK_TOKENS,
            overlap=settings.CHUNK_OVERLAP_TOKENS,
        )

    async def embeddings_stage(
        self,
        document_id: uuid.UUID,
        chunks: List[Any],
    ) -> List[Any]:
        """Stage 4: Generate dense 768-dim embeddings and persist into pgvector."""
        try:
            embeddings = await self.embedding_pipeline.generate_embeddings(chunks)
            embedded_chunks = await self.embedding_pipeline.store_in_pgvector(
                document_id=document_id,
                chunks=chunks,
                embeddings=embeddings,
            )
            return embedded_chunks
        except Exception as e:
            logger.warning(f"Embedding generation failed for document {document_id}: {e}")
            # Save chunks without embeddings so keyword & full-text indexing can proceed
            empty_embeddings = [[0.0] * settings.EMBEDDING_DIMENSION for _ in chunks]
            try:
                await self.embedding_pipeline.store_in_pgvector(
                    document_id=document_id,
                    chunks=chunks,
                    embeddings=empty_embeddings,
                )
            except Exception:
                pass
            return []

    async def process_document(
        self,
        document_id: uuid.UUID,
        job_id: Optional[str] = None,
    ) -> None:
        """
        Coordinates full document processing lifecycle:
        Extraction -> [AI Enrichment] -> Chunking -> [Embeddings] -> Ready
        Ensures partial AI failure does NOT abort document ingestion.
        """
        doc_repo = DocumentRepository(self.session)

        try:
            doc = await doc_repo.get_by_id(document_id)
            if not doc:
                raise ValueError(f"Document not found: {document_id}")

            has_creators = bool(doc.doc_metadata and doc.doc_metadata.creators)
            has_date = bool(doc.doc_metadata and doc.doc_metadata.date_raw)

            # 1. Update status to PROCESSING: EXTRACTING_TEXT
            await doc_repo.update_status(document_id, status="PROCESSING", processing_stage="EXTRACTING_TEXT")
            if job_id:
                await self.job_manager.update_progress(job_id, step="EXTRACTING_TEXT", progress_pct=15)
            await self.session.commit()

            # 2. Extract content
            extracted_content = await self.extract_content_stage(doc)

            # 3. AI Enrichment (non-blocking failure tolerance)
            if job_id:
                await self.job_manager.update_progress(job_id, step="AI_ENRICHMENT", progress_pct=40)
            await doc_repo.update_status(document_id, status="PROCESSING", processing_stage="AI_ENRICHMENT")
            await self.session.commit()

            enrichment_data = await self.enrich_stage(document_id, doc.title, extracted_content.full_text)
            saved_entities = enrichment_data.entities if enrichment_data else []

            # 4. Chunking
            if job_id:
                await self.job_manager.update_progress(job_id, step="CHUNKING", progress_pct=65)
            await doc_repo.update_status(document_id, status="PROCESSING", processing_stage="CHUNKING")
            await self.session.commit()

            chunks = await self.chunking_stage(extracted_content)

            # 5. Embeddings (non-blocking failure tolerance)
            if job_id:
                await self.job_manager.update_progress(job_id, step="GENERATING_EMBEDDINGS", progress_pct=80)
            await doc_repo.update_status(document_id, status="PROCESSING", processing_stage="EMBEDDING")
            await self.session.commit()

            await self.embeddings_stage(document_id, chunks)

            # 6. Calibrated Quality Score (reflects extraction, metadata completeness, and verification)
            quality = 62.0
            if len(chunks) > 0:
                quality += 10.0
            if enrichment_data:
                quality += 6.0
            if has_creators:
                quality += 4.0
            if has_date:
                quality += 4.0
            if len(saved_entities) >= 3:
                quality += 4.0
            if (doc.verification_status or "").upper() == "VERIFIED":
                quality += 10.0

            # 7. Final status transition to READY
            await doc_repo.update_status(
                document_id,
                status="READY",
                processing_stage="INDEXED",
                quality_score=min(100.0, quality),
            )

            if job_id:
                await self.job_manager.complete_job(
                    job_id,
                    result={
                        "chunks_count": len(chunks),
                        "entities_count": len(saved_entities),
                        "quality_score": quality,
                    },
                )

            await self.session.commit()
            logger.info(f"Successfully processed document {document_id}: {len(chunks)} chunks persisted.")

        except Exception as e:
            logger.exception(f"Fatal error processing document {document_id}: {e}")
            await self.session.rollback()
            await doc_repo.update_status(document_id, status="FAILED", processing_stage="ERROR")
            if job_id:
                await self.job_manager.fail_job(job_id, error_message=str(e))
            await self.session.commit()
            raise
