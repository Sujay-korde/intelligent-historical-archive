import pytest
import hashlib
from typing import AsyncIterator
from storage.base import StorageProvider, StoredFileMetadata
from storage.local_storage import LocalStorageProvider


async def async_bytes_generator(data: bytes, chunk_size: int = 1024) -> AsyncIterator[bytes]:
    for i in range(0, len(data), chunk_size):
        yield data[i : i + chunk_size]


@pytest.mark.asyncio
async def test_local_storage_lifecycle(temp_storage_dir):
    storage = LocalStorageProvider(base_dir=temp_storage_dir)

    payload = b"Intelligent Historical Archive Document Content 12345"
    expected_hash = hashlib.sha256(payload).hexdigest()
    storage_key = "documents/2026/09/sample_doc.txt"

    # 1. Save stream
    meta: StoredFileMetadata = await storage.save_stream(
        stream=async_bytes_generator(payload),
        destination_key=storage_key,
        content_type="text/plain",
    )

    assert meta.storage_key == storage_key
    assert meta.file_size_bytes == len(payload)
    assert meta.checksum_sha256 == expected_hash
    assert meta.content_type == "text/plain"

    # 2. Check existence
    assert await storage.exists(storage_key) is True
    assert await storage.exists("non_existent_key.pdf") is False

    # 3. Read stream
    read_stream = await storage.get_stream(storage_key)
    collected = b""
    async for chunk in read_stream:
        collected += chunk

    assert collected == payload

    # 4. Access URL
    url = storage.get_access_url(storage_key)
    assert storage_key in url

    # 5. Delete file
    deleted = await storage.delete_file(storage_key)
    assert deleted is True
    assert await storage.exists(storage_key) is False


@pytest.mark.asyncio
async def test_storage_path_traversal_prevention(temp_storage_dir):
    storage = LocalStorageProvider(base_dir=temp_storage_dir)

    with pytest.raises(ValueError, match="Invalid storage key"):
        storage._resolve_path("../../etc/passwd")


@pytest.mark.asyncio
async def test_media_endpoint_materializes_missing_public_pdf_and_blocks_restricted(
    async_client, async_test_db
):
    import uuid
    import pymupdf
    from backend.app.models.chunk import DocumentChunk
    from backend.app.models.document import Document
    from backend.app.models.media_asset import DocumentMediaAsset

    public_doc = Document(
        id=uuid.uuid4(),
        source="researcher_deposit",
        source_id="dep_shivaji_test",
        title="Chhatrapati Shivaji Maharaj",
        description="Historical dossier on Maratha administration.",
        record_type="document",
        status="READY",
        access_level="PUBLIC",
        verification_status="VERIFIED",
        license="PUBLIC_DOMAIN",
    )
    async_test_db.add(public_doc)
    await async_test_db.flush()

    async_test_db.add(
        DocumentChunk(
            id=uuid.uuid4(),
            document_id=public_doc.id,
            chunk_index=0,
            content="Raigad coronation charter and Ashta Pradhan governance structure.",
            page_number=1,
            token_count=10,
        )
    )
    async_test_db.add(
        DocumentMediaAsset(
            id=uuid.uuid4(),
            document_id=public_doc.id,
            asset_role="primary",
            media_type="document",
            mime_type="application/pdf",
            storage_key="documents/deposits/d2d6bf30_Chhatrapati Shivaji Maharaj.pdf",
        )
    )

    restricted_doc = Document(
        id=uuid.uuid4(),
        source="sacred_vault",
        source_id="sacred_test_01",
        title="Restricted Initiatic Folio",
        record_type="manuscript",
        status="READY",
        access_level="RESTRICTED",
        verification_status="UNVERIFIED",
        license="RESTRICTED_RIGHTS_RESERVED",
    )
    async_test_db.add(restricted_doc)
    await async_test_db.flush()
    async_test_db.add(
        DocumentMediaAsset(
            id=uuid.uuid4(),
            document_id=restricted_doc.id,
            asset_role="primary",
            media_type="document",
            mime_type="application/pdf",
            storage_key="documents/restricted/secret_folio.pdf",
        )
    )
    await async_test_db.commit()

    # Public missing asset materializes on demand and returns 200 PDF containing chunk text
    res = await async_client.get(
        "/api/v1/media/documents/deposits/d2d6bf30_Chhatrapati%20Shivaji%20Maharaj.pdf"
    )
    assert res.status_code == 200
    assert res.headers["content-type"] == "application/pdf"
    assert res.content.startswith(b"%PDF")

    pdf = pymupdf.open(stream=res.content, filetype="pdf")
    extracted = "".join(page.get_text() for page in pdf)
    pdf.close()
    assert "Chhatrapati Shivaji Maharaj" in extracted
    assert "Ashta Pradhan" in extracted

    # Restricted asset must remain gated with 401
    res_restricted = await async_client.get("/api/v1/media/documents/restricted/secret_folio.pdf")
    assert res_restricted.status_code == 401


@pytest.mark.asyncio
async def test_media_materializer_supports_all_modalities(tmp_path):
    import uuid
    from backend.app.models.document import Document
    from backend.app.models.media_asset import DocumentMediaAsset
    from backend.app.services.media_materializer import materialize_asset_to_path

    doc = Document(
        id=uuid.uuid4(),
        source="cultural_heritage_archive",
        source_id="multi_test",
        title="Multimodal Test Artifact",
        description="Preservation summary.",
        record_type="audio",
        status="READY",
    )

    cases = [
        ("plate.jpg", "image", "image/jpeg", b"\xff\xd8\xff"),
        ("speech.mp3", "audio", "audio/mpeg", b"\xff\xfb\x90"),
        ("speech.m4a", "audio", "audio/mp4", b"\x00\x00\x00"),
        ("newsreel.mp4", "video", "video/mp4", b"\x00\x00\x00"),
        ("preamble.txt", "manuscript", "text/plain", b"Title: Multimodal Test Artifact"),
    ]
    for fname, mtype, mime, prefix in cases:
        dest = tmp_path / fname
        asset = DocumentMediaAsset(
            id=uuid.uuid4(),
            document_id=doc.id,
            asset_role="primary",
            media_type=mtype,
            mime_type=mime,
            storage_key=fname,
        )
        materialize_asset_to_path(dest, asset, doc)
        data = dest.read_bytes()
        assert len(data) > 0
        assert data.startswith(prefix)


@pytest.mark.asyncio
async def test_media_by_asset_falls_back_when_external_host_blocks(
    async_client, async_test_db, monkeypatch
):
    import uuid
    import httpx
    from backend.app.models.document import Document
    from backend.app.models.media_asset import DocumentMediaAsset

    class _FakeResp:
        status_code = 403

    class _FakeAsyncClient:
        def __init__(self, *args, **kwargs):
            pass

        async def __aenter__(self):
            return self

        async def __aexit__(self, *args):
            return False

        async def head(self, url):
            return _FakeResp()

    monkeypatch.setattr(httpx, "AsyncClient", _FakeAsyncClient)

    doc = Document(
        id=uuid.uuid4(),
        source="internet_archive",
        source_id="ia_blocked_test",
        title="Founding Fathers Volume",
        description="External Archive.org item behind 403.",
        record_type="document",
        status="READY",
        access_level="PUBLIC",
        verification_status="VERIFIED",
        license="PUBLIC_DOMAIN",
    )
    async_test_db.add(doc)
    await async_test_db.flush()

    asset = DocumentMediaAsset(
        id=uuid.uuid4(),
        document_id=doc.id,
        asset_role="primary",
        media_type="document",
        mime_type="application/pdf",
        storage_key="https://archive.org/download/example/restricted.pdf",
    )
    async_test_db.add(asset)
    await async_test_db.commit()

    res = await async_client.get(f"/api/v1/media/by-asset/{asset.id}")
    assert res.status_code == 200
    assert res.headers["content-type"] == "application/pdf"
    assert res.content.startswith(b"%PDF")
