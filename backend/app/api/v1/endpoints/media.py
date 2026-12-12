import asyncio
import mimetypes
import uuid
from pathlib import Path
import httpx
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import FileResponse, RedirectResponse
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from backend.app.api.deps import get_current_auth, get_db, get_storage_provider
from backend.app.core.security import AuthContext
from backend.app.models.document import Document
from backend.app.models.media_asset import DocumentMediaAsset
from backend.app.services.media_materializer import materialize_asset_to_path
from storage.base import StorageProvider
from storage.local_storage import LocalStorageProvider

router = APIRouter()


async def _authorize_and_serve_asset(
    asset_row: DocumentMediaAsset,
    clean_key: str,
    auth: AuthContext,
    session: AsyncSession,
    storage: StorageProvider,
):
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
    elif not auth.is_superadmin():
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied: Unclassified media asset cannot be streamed publicly.",
        )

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
        if asset_row and asset_row.document:
            doc_stmt = (
                select(Document)
                .where(Document.id == asset_row.document.id)
                .options(selectinload(Document.doc_metadata), selectinload(Document.chunks))
            )
            full_doc = (await session.execute(doc_stmt)).scalar_one_or_none() or asset_row.document
            try:
                await asyncio.to_thread(materialize_asset_to_path, file_path, asset_row, full_doc)
            except Exception as exc:
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail=f"Failed to materialize archival media asset '{clean_key}': {exc}",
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
        elif ext == ".m4a":
            mime_type = "audio/mp4"
        elif asset_row and asset_row.mime_type:
            mime_type = asset_row.mime_type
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


@router.api_route(
    "/by-asset/{asset_id}",
    methods=["GET", "HEAD"],
    summary="Resolve & Stream Archival Media Asset by ID",
    description="Redirects to live external assets when accessible, or falls back to materialized archival folios when external hosts restrict access.",
)
async def get_media_by_asset_id(
    asset_id: uuid.UUID,
    auth: AuthContext = Depends(get_current_auth),
    session: AsyncSession = Depends(get_db),
    storage: StorageProvider = Depends(get_storage_provider),
):
    stmt = (
        select(DocumentMediaAsset)
        .where(DocumentMediaAsset.id == asset_id)
        .options(selectinload(DocumentMediaAsset.document))
    )
    asset_row = (await session.execute(stmt)).scalar_one_or_none()
    if not asset_row:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Media asset not found.")

    if asset_row.document and not auth.can_access_document(asset_row.document):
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

    raw_key = (asset_row.storage_key or asset_row.access_url or "").strip()
    if raw_key.startswith(("http://", "https://")):
        # Probe external host quickly; redirect when open, materialize archival fallback when 401/403/offline
        try:
            async with httpx.AsyncClient(timeout=4.0, follow_redirects=True) as client:
                probe = await client.head(raw_key)
                if probe.status_code < 400:
                    return RedirectResponse(url=raw_key, status_code=status.HTTP_307_TEMPORARY_REDIRECT)
        except Exception:
            pass

        ext = ".mp4" if asset_row.media_type == "video" else (".mp3" if asset_row.media_type == "audio" else ".pdf")
        fallback_key = f"external_fallbacks/{asset_row.document_id}_{asset_row.id}{ext}"
        return await _authorize_and_serve_asset(asset_row, fallback_key, auth, session, storage)

    return await _authorize_and_serve_asset(asset_row, raw_key.strip("/\\"), auth, session, storage)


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

    if asset_row is None and not auth.is_superadmin():
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied: Unclassified media asset cannot be streamed publicly.",
        )

    return await _authorize_and_serve_asset(asset_row, clean_key, auth, session, storage)
