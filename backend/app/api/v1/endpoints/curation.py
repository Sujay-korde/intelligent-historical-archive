import logging
from typing import Any, Dict, List, Optional
import uuid
from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.api.deps import get_current_auth, get_db
from backend.app.core.security import AuthContext, UserRole
from backend.app.services.curation_service import HITLCurationService

logger = logging.getLogger(__name__)

router = APIRouter()


class SubmitCurationReviewRequest(BaseModel):
    document_id: uuid.UUID = Field(..., description="Document UUID to curate")
    target_field: str = Field(..., description="Field being reviewed (e.g., title, creators, date_raw, subjects)")
    action: str = Field(..., description="APPROVE, CORRECT, or REJECT")
    reviewed_value: Optional[Any] = Field(default=None, description="Corrected value if action is CORRECT")
    rationale: Optional[str] = Field(default=None, description="Archival rationale / evidence for change")


@router.get(
    "/pending",
    summary="List Documents with Pending / AI-Enriched Metadata",
    description="Returns documents requiring human curator review of AI-extracted metadata.",
)
async def list_pending_curation_documents(
    limit: int = Query(50, ge=1, le=100),
    offset: int = Query(0, ge=0),
    db: AsyncSession = Depends(get_db),
    auth: AuthContext = Depends(get_current_auth),
) -> List[Dict[str, Any]]:
    svc = HITLCurationService(db)
    inst_id = auth.institution_id if (auth.is_authenticated and not auth.is_superadmin()) else None
    docs = await svc.get_pending_review_documents(institution_id=inst_id, limit=limit, offset=offset)

    results = []
    for d in docs:
        primary_asset = next((a for a in (d.media_assets or []) if a.asset_role == "primary"), None) or (d.media_assets[0] if d.media_assets else None)
        ordered_chunks = sorted(d.chunks or [], key=lambda c: c.chunk_index)
        text_preview = "\n\n".join(c.text_content for c in ordered_chunks[:3] if getattr(c, "text_content", None))[:3000]
        meta = d.doc_metadata
        results.append({
            "id": str(d.id),
            "title": d.title,
            "description": d.description,
            "record_type": d.record_type,
            "source": d.source,
            "source_url": d.source_url,
            "verification_status": d.verification_status,
            "quality_score": float(d.quality_score) if d.quality_score is not None else 0.0,
            "document_version": d.document_version,
            "creators": (meta.creators if meta and meta.creators else []),
            "date_raw": meta.date_raw if meta else None,
            "subjects": (meta.subjects if meta and meta.subjects else []),
            "chunks_count": len(d.chunks or []),
            "entities_count": len(d.entities or []),
            "extracted_text_preview": text_preview,
            "media_storage_key": primary_asset.storage_key if primary_asset else None,
            "media_mime_type": primary_asset.mime_type if primary_asset else None,
            "has_ai_metadata": bool(meta and meta.ai_metadata),
            "ai_metadata": meta.ai_metadata if meta else {},
            "provenance_steps": len(meta.provenance or []) if meta else 0,
            "reviews_count": len(d.metadata_reviews or []),
        })
    return results


@router.post(
    "/reviews",
    status_code=status.HTTP_201_CREATED,
    summary="Submit Human Metadata Curation Action",
    description=(
        "Executes human-in-the-loop curation (APPROVE, CORRECT, or REJECT) on AI metadata. "
        "Preserves original values in provenance, updates document fields, increments document_version, "
        "and emits a DOCUMENT_UPDATED search outbox event."
    ),
)
async def submit_curation_review(
    req: SubmitCurationReviewRequest,
    db: AsyncSession = Depends(get_db),
    auth: AuthContext = Depends(get_current_auth),
) -> Dict[str, Any]:
    svc = HITLCurationService(db)
    reviewer = auth.user_id if auth.is_authenticated else "curator_anonymous"
    role = auth.role.value if auth.role else UserRole.CURATOR.value

    try:
        rev = await svc.submit_curation_review(
            document_id=req.document_id,
            reviewer_id=reviewer,
            reviewer_role=role,
            target_field=req.target_field,
            action=req.action,
            reviewed_value=req.reviewed_value,
            rationale=req.rationale,
        )
        return {
            "review_id": str(rev.id),
            "document_id": str(rev.document_id),
            "target_field": rev.target_field,
            "action": rev.action,
            "original_value": rev.original_value,
            "reviewed_value": rev.reviewed_value,
            "rationale": rev.rationale,
            "status": rev.status,
            "applied_at": rev.applied_at.isoformat() if rev.applied_at else None,
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.exception(f"Failed to submit curation review: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get(
    "/documents/{doc_id}/history",
    summary="Get Document Curation Audit History",
    description="Returns complete human curation audit trail and provenance entries for a document.",
)
async def get_document_curation_history(
    doc_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
) -> List[Dict[str, Any]]:
    svc = HITLCurationService(db)
    reviews = await svc.get_review_history(doc_id)
    return [
        {
            "id": str(r.id),
            "reviewer_id": r.reviewer_id,
            "reviewer_role": r.reviewer_role,
            "target_field": r.target_field,
            "action": r.action,
            "original_value": r.original_value,
            "reviewed_value": r.reviewed_value,
            "rationale": r.rationale,
            "status": r.status,
            "created_at": r.created_at.isoformat(),
            "applied_at": r.applied_at.isoformat() if r.applied_at else None,
        }
        for r in reviews
    ]
