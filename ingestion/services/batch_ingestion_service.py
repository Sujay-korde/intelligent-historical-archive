import aiofiles
import logging
from pathlib import Path
import shutil
import tempfile
from typing import Any, Dict, List, Optional, Tuple, Union
import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.models.batch import CollectionBatch
from backend.app.models.document import Document
from backend.app.models.job import ProcessingJob
from backend.app.repositories.document_repo import DocumentRepository
from ingestion.adapters.bagit_adapter import BagItAdapter
from ingestion.adapters.manifest_adapter import ManifestBatchAdapter
from ingestion.canonical.normalizer import CanonicalMetadataNormalizer
from ingestion.models.canonical import CanonicalArchiveRecord
from ingestion.packages.archive_extractor import SafeArchiveExtractor
from storage.base import StorageProvider

logger = logging.getLogger(__name__)


class BatchIngestionService:
    """
    Coordinates end-to-end ingestion lifecycle for institutional collection batches:
    1. Safe archive extraction (Zip-Slip, decompression bomb protections)
    2. Package detection (BagIt RFC 8493 vs. Manifest JSON/CSV)
    3. Checksum verification & canonical normalization
    4. Permanent storage migration (tenant-isolated storage keys)
    5. Document and job creation in PostgreSQL
    6. Partial-failure isolation and status transitions:
       RECEIVED -> VALIDATING -> PROCESSING -> (READY | PARTIAL_SUCCESS | FAILED)
    """

    def __init__(self, session: AsyncSession, storage_provider: StorageProvider):
        self.session = session
        self.storage_provider = storage_provider
        self.doc_repo = DocumentRepository(session)

    async def create_batch(
        self,
        institution_id: uuid.UUID,
        batch_name: str,
        batch_reference: Optional[str] = None,
        package_format: str = "bagit",
        created_by: Optional[uuid.UUID] = None,
    ) -> CollectionBatch:
        batch = CollectionBatch(
            id=uuid.uuid4(),
            institution_id=institution_id,
            batch_name=batch_name,
            batch_reference=batch_reference or f"batch-{uuid.uuid4().hex[:8]}",
            package_format=package_format,
            status="RECEIVED",
            total_records=0,
            processed_records=0,
            failed_records=0,
            error_summary={},
            created_by=created_by,
        )
        self.session.add(batch)
        await self.session.commit()
        await self.session.refresh(batch)
        return batch

    async def get_batch(self, batch_id: uuid.UUID) -> Optional[CollectionBatch]:
        stmt = select(CollectionBatch).where(CollectionBatch.id == batch_id)
        res = await self.session.execute(stmt)
        return res.scalar_one_or_none()

    async def list_batches(
        self,
        institution_id: Optional[uuid.UUID] = None,
        limit: int = 50,
        offset: int = 0,
    ) -> List[CollectionBatch]:
        stmt = select(CollectionBatch)
        if institution_id:
            stmt = stmt.where(CollectionBatch.institution_id == institution_id)
        stmt = stmt.order_by(CollectionBatch.created_at.desc()).limit(limit).offset(offset)
        res = await self.session.execute(stmt)
        return list(res.scalars().all())

    async def process_archive_package(
        self,
        batch_id: uuid.UUID,
        archive_path: Path,
    ) -> CollectionBatch:
        batch = await self.get_batch(batch_id)
        if not batch:
            raise ValueError(f"Collection batch {batch_id} not found.")

        # Update status to VALIDATING
        batch.status = "VALIDATING"
        await self.session.commit()

        temp_extract_dir = Path(tempfile.mkdtemp(prefix=f"batch_extract_{batch.id.hex[:8]}_"))

        try:
            # 1. Safely extract archive with zip-slip & bomb protection
            extractor = SafeArchiveExtractor(max_total_uncompressed_bytes=500 * 1024 * 1024)
            extraction_result = extractor.extract(archive_path, temp_extract_dir)

            valid_records: List[CanonicalArchiveRecord] = []
            failed_records: List[Dict[str, Any]] = []

            # 2. Package format detection
            is_bagit = (temp_extract_dir / "bagit.txt").exists()
            manifest_file = ManifestBatchAdapter.find_manifest_file(temp_extract_dir)

            if is_bagit:
                batch.package_format = "bagit"
                bag_records, bag_errors = BagItAdapter.verify_and_parse(
                    temp_extract_dir,
                    institution_id=batch.institution_id,
                    batch_id=batch.id,
                )
                valid_records = bag_records
                if bag_errors:
                    for err in bag_errors:
                        failed_records.append({
                            "source_id": "bagit_package",
                            "error_type": "PACKAGE_VALIDATION_ERROR",
                            "error": err,
                        })
            elif manifest_file:
                batch.package_format = "manifest_package"
                m_records, m_failures = ManifestBatchAdapter.process_package(
                    temp_extract_dir,
                    institution_id=batch.institution_id,
                    batch_id=batch.id,
                )
                valid_records = m_records
                failed_records.extend(m_failures)
            else:
                batch.status = "FAILED"
                batch.error_summary = {
                    "package_error": "No recognized package structure (neither bagit.txt nor manifest.json/csv found)."
                }
                await self.session.commit()
                return batch

            # Update batch progress counts
            batch.total_records = len(valid_records) + len(failed_records)
            batch.failed_records = len(failed_records)
            batch.error_summary = {"failures": failed_records}

            if not valid_records:
                batch.status = "FAILED"
                await self.session.commit()
                return batch

            # 3. Transition to PROCESSING and persist valid records
            batch.status = "PROCESSING"
            await self.session.commit()

            processed_count = 0
            for record in valid_records:
                # Ensure strictly non-public defaults if omitted
                record.institution_id = batch.institution_id
                record.batch_id = batch.id
                if not record.access_level:
                    record.access_level = "RESTRICTED"
                if not record.verification_status:
                    record.verification_status = "UNVERIFIED"

                # If primary media asset points to local staged file, migrate to permanent storage
                if record.media_assets and record.media_assets[0].storage_key:
                    staged_path = Path(record.media_assets[0].storage_key)
                    if staged_path.exists() and staged_path.is_file():
                        perm_key = f"institutions/{batch.institution_id}/batches/{batch.id}/{staged_path.name}"
                        
                        # Stream into permanent storage
                        async def file_stream():
                            async with aiofiles.open(staged_path, "rb") as f:
                                while chunk := await f.read(64 * 1024):
                                    yield chunk

                        mime = record.media_assets[0].mime_type or "application/octet-stream"
                        stored_meta = await self.storage_provider.save_stream(
                            file_stream(),
                            destination_key=perm_key,
                            content_type=mime,
                        )
                        record.media_assets[0].storage_key = stored_meta.storage_key
                        record.media_assets[0].checksum_sha256 = stored_meta.checksum_sha256
                        record.media_assets[0].file_size_bytes = stored_meta.file_size_bytes
                        record.media_assets[0].url = self.storage_provider.get_access_url(stored_meta.storage_key)

                # Persist Document & DocumentMetadata
                doc = await self.doc_repo.create_from_canonical(record)

                # Create ProcessingJob for async extraction/OCR
                job = ProcessingJob(
                    id=uuid.uuid4(),
                    document_id=doc.id,
                    batch_id=batch.id,
                    job_type="DOCUMENT_PROCESSING",
                    status="PENDING",
                    max_retries=3,
                    retry_count=0,
                )
                self.session.add(job)
                processed_count += 1

            batch.processed_records = processed_count

            # 4. Final state assignment
            if batch.failed_records == 0:
                batch.status = "READY"
            else:
                batch.status = "PARTIAL_SUCCESS"

            await self.session.commit()
            await self.session.refresh(batch)
            return batch

        except Exception as e:
            logger.exception(f"Unhandled error in batch {batch_id} processing")
            batch.status = "FAILED"
            batch.error_summary = {"system_error": str(e)}
            await self.session.commit()
            return batch

        finally:
            # Clean up temporary extraction directory safely
            if temp_extract_dir.exists():
                shutil.rmtree(temp_extract_dir, ignore_errors=True)

    async def retry_batch(self, batch_id: uuid.UUID) -> CollectionBatch:
        """
        Retries failed jobs belonging to a collection batch.
        """
        batch = await self.get_batch(batch_id)
        if not batch:
            raise ValueError(f"Collection batch {batch_id} not found.")

        # Reset failed jobs
        stmt = (
            select(ProcessingJob)
            .where(ProcessingJob.batch_id == batch_id)
            .where(ProcessingJob.status.in_(["FAILED", "ERROR"]))
        )
        res = await self.session.execute(stmt)
        failed_jobs = res.scalars().all()

        for job in failed_jobs:
            job.status = "PENDING"
            job.retry_count = 0
            job.error_message = None
            job.error_type = None

        if failed_jobs:
            batch.status = "PROCESSING"

        await self.session.commit()
        await self.session.refresh(batch)
        return batch
