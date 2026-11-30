import mimetypes
from pathlib import Path
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import FileResponse
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from backend.app.api.deps import get_current_auth, get_db, get_storage_provider
from backend.app.core.security import AuthContext
from backend.app.models.document import Document
from backend.app.models.media_asset import DocumentMediaAsset
from storage.base import StorageProvider
from storage.local_storage import LocalStorageProvider

router = APIRouter()


@router.api_route(
    "/{storage_key:path}",
    methods=["GET", "HEAD"],
    summary="Stream Archival Media Asset",
    description="Streams physical PDF documents, manuscripts, high-resolution scans, images, and audio assets with strict tenant authorization.",
)
async def get_media_asset(
    storage_key: str,
    auth: AuthContext = Depends(get_current_auth),
    session: AsyncSession = Depends(get_db),
    storage: StorageProvider = Depends(get_storage_provider),
):
    # 1. Tenancy and Resource Authorization Check
    # Locate media asset and parent document in database to verify permissions
    clean_key = storage_key.strip("/\\")
    stmt = (
        select(DocumentMediaAsset)
        .where(
            (DocumentMediaAsset.storage_key == clean_key)
            | (DocumentMediaAsset.storage_key == f"/{clean_key}")
            | (DocumentMediaAsset.storage_key.endswith(clean_key))
        )
        .options(selectinload(DocumentMediaAsset.document))
        .limit(1)
    )
    asset_row = (await session.execute(stmt)).scalar_one_or_none()

    if asset_row and asset_row.document:
        doc = asset_row.document
        if not auth.can_access_document(doc):
            if not auth.is_authenticated:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Authentication required to stream restricted archival media.",
                    headers={"WWW-Authenticate": "Bearer"},
                )
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access forbidden: Archival asset is restricted to authorized institution staff.",
            )
    else:
        # Rule: Never default unknown rights or access classifications to public.
        # If asset is unmapped in the database, only superadmin can stream directly
        if not auth.is_superadmin():
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied: Unclassified media asset cannot be streamed publicly.",
            )

    # 2. File Resolution & Streaming
    try:
        if isinstance(storage, LocalStorageProvider):
            file_path = storage.get_local_path(clean_key)
        else:
            raise HTTPException(
                status_code=status.HTTP_501_NOT_IMPLEMENTED,
                detail="Streaming from non-local storage provider requires presigned URL redirect.",
            )
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid media storage key.",
        )

    if not file_path.exists() or not file_path.is_file():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Media asset '{clean_key}' not found on storage.",
        )

    mime_type, _ = mimetypes.guess_type(str(file_path))
    if not mime_type:
        ext = file_path.suffix.lower()
        if ext == ".pdf":
            mime_type = "application/pdf"
        elif ext in [".jpg", ".jpeg"]:
            mime_type = "image/jpeg"
        elif ext == ".png":
            mime_type = "image/png"
        elif ext in [".txt", ".text"]:
            mime_type = "text/plain; charset=utf-8"
        elif ext == ".mp4":
            mime_type = "video/mp4"
        elif ext == ".mp3":
            mime_type = "audio/mpeg"
        else:
            mime_type = "application/octet-stream"

    return FileResponse(
        path=file_path,
        media_type=mime_type,
        filename=file_path.name,
        content_disposition_type="inline",
        headers={
            "Cache-Control": "private, no-cache" if asset_row and asset_row.document.access_level != "PUBLIC" else "public, max-age=86400",
            "Accept-Ranges": "bytes",
        },
    )
