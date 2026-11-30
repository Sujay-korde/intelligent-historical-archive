import hashlib
import io
from pathlib import Path
import tempfile
import uuid
import zipfile
import pytest
from httpx import AsyncClient

from backend.app.models.institution import Institution
from backend.app.models.batch import CollectionBatch
from backend.app.models.document import Document
from backend.app.models.job import ProcessingJob
from ingestion.packages.archive_extractor import SafeArchiveExtractor, ArchiveSecurityError
from ingestion.services.batch_ingestion_service import BatchIngestionService


def test_zip_slip_prevention():
    """Verify that malicious archives attempting path traversal are rejected."""
    bio = io.BytesIO()
    with zipfile.ZipFile(bio, "w") as zf:
        zf.writestr("../../etc/cron.d/evil.sh", "echo hacked")

    bio.seek(0)
    with tempfile.NamedTemporaryFile(suffix=".zip", delete=False) as tmp_zip:
        tmp_zip.write(bio.getvalue())
        tmp_zip_path = Path(tmp_zip.name)

    extract_dir = Path(tempfile.mkdtemp())
    extractor = SafeArchiveExtractor()

    try:
        with pytest.raises(ArchiveSecurityError) as exc_info:
            extractor.extract(tmp_zip_path, extract_dir)
        assert "malicious path" in str(exc_info.value).lower() or "escapes" in str(exc_info.value).lower()
    finally:
        tmp_zip_path.unlink(missing_ok=True)


@pytest.mark.asyncio
async def test_bagit_batch_ingestion(async_test_db, test_storage):
    """Verify end-to-end BagIt package verification, extraction, and DB ingestion."""
    # Create test institution
    inst_id = uuid.uuid4()
    inst = Institution(
        id=inst_id,
        name="National Manuscript Mission",
        slug="national-manuscripts",
        institution_type="ARCHIVE",
        contact_email="curator@namami.gov.in",
    )
    async_test_db.add(inst)
    await async_test_db.commit()

    # Create valid BagIt package in a temporary ZIP
    payload_content = b"Sanskrit Atharvaveda Saunaka Recension, Folio 1-12"
    payload_hash = hashlib.sha256(payload_content).hexdigest()

    bio = io.BytesIO()
    with zipfile.ZipFile(bio, "w") as zf:
        zf.writestr("bagit.txt", "BagIt-Version: 1.0\nTag-File-Character-Encoding: UTF-8\n")
        zf.writestr(
            "bag-info.txt",
            "Source-Organization: National Manuscript Mission\n"
            "External-Description: Atharvaveda Saunaka Recension\n"
            "Contact-Email: curator@namami.gov.in\n",
        )
        zf.writestr("manifest-sha256.txt", f"{payload_hash}  data/atharvaveda_folio_1.txt\n")
        zf.writestr("data/atharvaveda_folio_1.txt", payload_content)

    bio.seek(0)
    with tempfile.NamedTemporaryFile(suffix=".zip", delete=False) as tmp_zip:
        tmp_zip.write(bio.getvalue())
        tmp_zip_path = Path(tmp_zip.name)

    try:
        service = BatchIngestionService(session=async_test_db, storage_provider=test_storage)
        batch = await service.create_batch(
            institution_id=inst_id,
            batch_name="Atharvaveda Batch 01",
            batch_reference="AV-01",
            package_format="bagit",
        )

        processed_batch = await service.process_archive_package(batch.id, tmp_zip_path)

        assert processed_batch.status == "READY"
        assert processed_batch.total_records == 1
        assert processed_batch.processed_records == 1
        assert processed_batch.failed_records == 0

        # Verify Document record was created
        docs = (await async_test_db.execute(
            Document.__table__.select().where(Document.batch_id == batch.id)
        )).all()
        assert len(docs) == 1
        assert docs[0].institution_id == inst_id
        assert docs[0].access_level == "RESTRICTED"
        assert docs[0].verification_status == "UNVERIFIED"

    finally:
        tmp_zip_path.unlink(missing_ok=True)


@pytest.mark.asyncio
async def test_partial_batch_failure_isolation(async_test_db, test_storage):
    """
    Verify that an invalid record in a manifest package does NOT fail the entire batch.
    Valid records are committed and processed, while the failure is isolated into error_summary.
    """
    inst_id = uuid.uuid4()
    inst = Institution(
        id=inst_id,
        name="Kerala Sahitya Akademi",
        slug="kerala-sahitya",
        institution_type="COLLEGE",
        contact_email="archive@keralasahitya.org",
    )
    async_test_db.add(inst)
    await async_test_db.commit()

    # Create manifest with 1 valid record and 1 corrupted checksum record
    valid_content = b"Kathakali performance documentation manuscript text"
    valid_sha = hashlib.sha256(valid_content).hexdigest()

    corrupt_content = b"Corrupted record content"
    wrong_sha = "0000000000000000000000000000000000000000000000000000000000000000"

    manifest_json = """[
        {
            "source_id": "kathakali_001",
            "title": "Kathakali Mudras and Abhinaya Manual",
            "filename": "kathakali_001.txt",
            "checksum_sha256": "%s",
            "record_type": "manuscript",
            "access_level": "RESTRICTED"
        },
        {
            "source_id": "kathakali_002_corrupt",
            "title": "Corrupt Entry with Checksum Mismatch",
            "filename": "kathakali_002.txt",
            "checksum_sha256": "%s",
            "record_type": "document",
            "access_level": "RESTRICTED"
        }
    ]""" % (valid_sha, wrong_sha)

    bio = io.BytesIO()
    with zipfile.ZipFile(bio, "w") as zf:
        zf.writestr("manifest.json", manifest_json)
        zf.writestr("kathakali_001.txt", valid_content)
        zf.writestr("kathakali_002.txt", corrupt_content)

    bio.seek(0)
    with tempfile.NamedTemporaryFile(suffix=".zip", delete=False) as tmp_zip:
        tmp_zip.write(bio.getvalue())
        tmp_zip_path = Path(tmp_zip.name)

    try:
        service = BatchIngestionService(session=async_test_db, storage_provider=test_storage)
        batch = await service.create_batch(
            institution_id=inst_id,
            batch_name="Kathakali Archive Deposit",
            batch_reference="KSA-2026-01",
            package_format="manifest_package",
        )

        processed_batch = await service.process_archive_package(batch.id, tmp_zip_path)

        # Batch should complete with PARTIAL_SUCCESS!
        assert processed_batch.status == "PARTIAL_SUCCESS"
        assert processed_batch.total_records == 2
        assert processed_batch.processed_records == 1
        assert processed_batch.failed_records == 1
        assert "failures" in processed_batch.error_summary
        assert len(processed_batch.error_summary["failures"]) == 1
        assert processed_batch.error_summary["failures"][0]["error_type"] == "CHECKSUM_MISMATCH"

        # Valid document should exist in DB
        docs = (await async_test_db.execute(
            Document.__table__.select().where(Document.batch_id == batch.id)
        )).all()
        assert len(docs) == 1
        assert docs[0].title == "Kathakali Mudras and Abhinaya Manual"

    finally:
        tmp_zip_path.unlink(missing_ok=True)
