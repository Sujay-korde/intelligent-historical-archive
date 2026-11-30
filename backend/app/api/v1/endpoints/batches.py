import logging
from pathlib import Path
import tempfile
from typing import Any, Dict, List, Optional
import uuid

import aiofiles
from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.api.deps import get_current_auth, get_db, get_storage_provider
from backend.app.core.security import AuthContext
from backend.app.models.batch import CollectionBatch
from backend.app.models.document import Document
from backend.app.schemas.document import DocumentSummaryResponse
from ingestion.services.batch_ingestion_service import BatchIngestionService
from storage.base import StorageProvider

logger = logging.getLogger(__name__)

router = APIRouter()


class BatchResponse(BaseModel):
    id: uuid.UUID
    institution_id: uuid.UUID
    batch_name: str
    batch_reference: Optional[str]
    package_format: str
    status: str
    total_records: int
    processed_records: int
    failed_records: int
    error_summary: Dict[str, Any]
    created_at: Any
    updated_at: Any

    class Config:
        from_attributes = True


@router.post("/upload", response_model=BatchResponse, status_code=status.HTTP_201_CREATED)
async def upload_batch(
    file: UploadFile = File(...),
    batch_name: str = Form(...),
    batch_reference: Optional[str] = Form(None),
    institution_id: Optional[uuid.UUID] = Form(None),
    db: AsyncSession = Depends(get_db),
    storage: StorageProvider = Depends(get_storage_provider),
    auth: AuthContext = Depends(get_current_auth),
):
    """
    Upload and ingest an archival batch archive (.zip or .tar.gz).
    Supports BagIt RFC 8493 and Manifest-driven archives (manifest.json / manifest.csv).
    Enforces tenant access and strict access defaults.
    """
    # 1. Resolve institution
    target_institution_id = institution_id or auth.institution_id
    if not target_institution_id:
        # Fallback to default national archive for superadmin if not specified
        if auth.is_superadmin:
            target_institution_id = uuid.UUID("a0000000-0000-0000-0000-000000000001")
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Institution ID is required for batch upload.",
            )

    if not auth.can_access_institution(target_institution_id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access forbidden: cannot upload to this institution.",
        )

    # 2. Save uploaded file to temp file
    suffix = Path(file.filename or "archive.zip").suffix
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        tmp_path = Path(tmp.name)

    try:
        async with aiofiles.open(tmp_path, "wb") as out_f:
            while chunk := await file.read(64 * 1024):
                await out_f.write(chunk)

        # 3. Create and process batch
        batch_service = BatchIngestionService(session=db, storage_provider=storage)
        batch = await batch_service.create_batch(
            institution_id=target_institution_id,
            batch_name=batch_name,
            batch_reference=batch_reference,
            package_format="detect",
            created_by=None,
        )

        processed_batch = await batch_service.process_archive_package(
            batch_id=batch.id,
            archive_path=tmp_path,
        )

        return processed_batch

    finally:
        if tmp_path.exists():
            tmp_path.unlink()


@router.get("", response_model=List[BatchResponse])
async def list_batches(
    institution_id: Optional[uuid.UUID] = None,
    limit: int = 50,
    offset: int = 0,
    db: AsyncSession = Depends(get_db),
    auth: AuthContext = Depends(get_current_auth),
):
    """
    List collection batches for the authenticated institution.
    """
    filter_institution_id = institution_id
    if not auth.is_superadmin:
        if filter_institution_id and filter_institution_id != auth.institution_id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Cannot list batches of another institution.")
        filter_institution_id = auth.institution_id

    stmt = select(CollectionBatch)
    if filter_institution_id:
        stmt = stmt.where(CollectionBatch.institution_id == filter_institution_id)
    stmt = stmt.order_by(CollectionBatch.created_at.desc()).limit(limit).offset(offset)

    res = await db.execute(stmt)
    return list(res.scalars().all())


@router.get("/{batch_id}", response_model=BatchResponse)
async def get_batch(
    batch_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    auth: AuthContext = Depends(get_current_auth),
):
    """
    Get detailed status and progress of a collection batch.
    """
    stmt = select(CollectionBatch).where(CollectionBatch.id == batch_id)
    res = await db.execute(stmt)
    batch = res.scalar_one_or_none()
    if not batch:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Collection batch not found.")

    if not auth.can_access_institution(batch.institution_id):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Cannot access batches of another institution.")

    return batch


@router.get("/{batch_id}/documents", response_model=List[DocumentSummaryResponse])
async def get_batch_documents(
    batch_id: uuid.UUID,
    limit: int = 50,
    offset: int = 0,
    db: AsyncSession = Depends(get_db),
    auth: AuthContext = Depends(get_current_auth),
):
    """
    List documents ingested within a specific batch.
    """
    stmt = select(CollectionBatch).where(CollectionBatch.id == batch_id)
    res = await db.execute(stmt)
    batch = res.scalar_one_or_none()
    if not batch:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Collection batch not found.")

    if not auth.can_access_institution(batch.institution_id):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Cannot access batches of another institution.")

    doc_stmt = (
        select(Document)
        .where(Document.batch_id == batch_id)
        .order_by(Document.created_at.desc())
        .limit(limit)
        .offset(offset)
    )
    docs = (await db.execute(doc_stmt)).scalars().all()
    return list(docs)


@router.post("/{batch_id}/retry", response_model=BatchResponse)
async def retry_batch(
    batch_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    storage: StorageProvider = Depends(get_storage_provider),
    auth: AuthContext = Depends(get_current_auth),
):
    """
    Retry failed processing jobs within a collection batch.
    """
    stmt = select(CollectionBatch).where(CollectionBatch.id == batch_id)
    res = await db.execute(stmt)
    batch = res.scalar_one_or_none()
    if not batch:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Collection batch not found.")

    if not auth.can_access_institution(batch.institution_id):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Cannot modify batches of another institution.")

    service = BatchIngestionService(session=db, storage_provider=storage)
    updated_batch = await service.retry_batch(batch_id)
    return updated_batch
