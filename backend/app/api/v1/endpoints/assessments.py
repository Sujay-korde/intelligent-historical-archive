import logging
from typing import Any, Dict, List, Optional
import uuid
from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, Field
from sqlalchemy import desc, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from backend.app.api.deps import get_current_auth, get_db
from backend.app.core.security import AuthContext
from backend.app.models.assessment import AssessmentFramework, AssessmentRun
from backend.app.services.assessment_service import AssessmentService

logger = logging.getLogger(__name__)

router = APIRouter()


class TriggerAssessmentRequest(BaseModel):
    document_id: uuid.UUID = Field(..., description="Target document UUID")
    framework_code: str = Field(..., description="Framework: PASSIONIT, PRUTL, KALKI, or AIDHARMA")
    assessor_id: Optional[str] = Field(default=None, description="Assessor identity (user ID or model tag)")
    assessor_type: str = Field(default="HUMAN", description="HUMAN, AI_MODEL, or HYBRID")
    model_version: Optional[str] = Field(default=None, description="Model version if AI assessor")


class SubmitAssessmentReviewRequest(BaseModel):
    review_action: str = Field(..., description="APPROVED, CORRECTED, REJECTED, or FLAGGED")
    corrections: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Corrected dimensions")
    comments: Optional[str] = Field(default=None, description="Reviewer commentary")


@router.get(
    "/frameworks",
    summary="List Registered Assessment Frameworks",
    description="Returns all analytical frameworks (PASSIONIT, PRUTL, KALKI, AIDHARMA) and their current rubric specification status.",
)
async def list_frameworks(
    db: AsyncSession = Depends(get_db),
) -> List[Dict[str, Any]]:
    svc = AssessmentService(db)
    frameworks = await svc.list_frameworks()
    return [
        {
            "id": str(f.id),
            "framework_code": f.framework_code,
            "name": f.name,
            "description": f.description,
            "is_enabled": f.is_enabled,
            "status": f.status,
            "specification_status": f.specification_status,
            "rubrics_count": len(f.rubrics),
            "approved_rubric_available": any(r.is_approved for r in f.rubrics),
        }
        for f in frameworks
    ]


@router.get(
    "/frameworks/{code}",
    summary="Get Assessment Framework Details",
    description="Returns framework details, rubric versions, and status.",
)
async def get_framework(
    code: str,
    db: AsyncSession = Depends(get_db),
) -> Dict[str, Any]:
    svc = AssessmentService(db)
    framework = await svc.get_framework(code)
    if not framework:
        raise HTTPException(status_code=404, detail=f"Framework not found: {code}")

    return {
        "id": str(framework.id),
        "framework_code": framework.framework_code,
        "name": framework.name,
        "description": framework.description,
        "is_enabled": framework.is_enabled,
        "status": framework.status,
        "specification_status": framework.specification_status,
        "rubrics": [
            {
                "id": str(r.id),
                "version": r.version,
                "is_approved": r.is_approved,
                "approved_by": r.approved_by,
                "approved_at": r.approved_at.isoformat() if r.approved_at else None,
            }
            for r in framework.rubrics
        ],
    }


@router.get(
    "/runs",
    summary="List Archive Assessment Runs",
    description="Returns all assessment runs across documents for governance auditing.",
)
async def list_assessment_runs(
    limit: int = 50,
    offset: int = 0,
    framework_code: Optional[str] = None,
    run_status: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
) -> List[Dict[str, Any]]:
    stmt = (
        select(AssessmentRun)
        .options(
            selectinload(AssessmentRun.framework),
            selectinload(AssessmentRun.document),
            selectinload(AssessmentRun.dimension_results),
            selectinload(AssessmentRun.reviews),
        )
        .order_by(desc(AssessmentRun.created_at))
    )
    if framework_code:
        stmt = stmt.join(AssessmentFramework, AssessmentRun.framework_id == AssessmentFramework.id).where(
            AssessmentFramework.framework_code == framework_code.upper()
        )
    if run_status:
        stmt = stmt.where(AssessmentRun.run_status == run_status.upper())
    stmt = stmt.offset(offset).limit(limit)
    res = await db.execute(stmt)
    runs = res.scalars().all()
    return [
        {
            "run_id": str(r.id),
            "document_id": str(r.document_id),
            "document_title": r.document.title if r.document else "Archival Record",
            "framework_code": r.framework.framework_code,
            "framework_name": r.framework.name,
            "run_status": r.run_status,
            "assessor_type": r.assessor_type,
            "assessor_id": r.assessor_id,
            "model_version": r.model_version,
            "aggregate_score": float(r.aggregate_score) if r.aggregate_score is not None else None,
            "evaluation_summary": r.evaluation_summary,
            "execution_blocked_reason": r.execution_blocked_reason,
            "created_at": r.created_at.isoformat(),
            "dimensions_count": len(r.dimension_results),
            "reviews_count": len(r.reviews),
        }
        for r in runs
    ]


@router.post(
    "/runs",
    status_code=status.HTTP_200_OK,
    summary="Trigger Assessment Run (Gated)",
    description=(
        "Initiates an assessment run. If the framework is blocked or pending evaluator rubrics, "
        "persists the run with status='BLOCKED' and aggregate_score=None, refusing to generate unverified scores."
    ),
)
async def trigger_assessment_run(
    req: TriggerAssessmentRequest,
    db: AsyncSession = Depends(get_db),
    auth: AuthContext = Depends(get_current_auth),
) -> Dict[str, Any]:
    svc = AssessmentService(db)
    assessor_id = req.assessor_id or (auth.user_id if auth.is_authenticated else "anonymous_assessor")
    try:
        run = await svc.trigger_assessment(
            document_id=req.document_id,
            framework_code=req.framework_code,
            assessor_id=assessor_id,
            assessor_type=req.assessor_type,
            model_version=req.model_version,
        )
        return {
            "run_id": str(run.id),
            "document_id": str(run.document_id),
            "framework_code": req.framework_code.upper(),
            "run_status": run.run_status,
            "aggregate_score": float(run.aggregate_score) if run.aggregate_score is not None else None,
            "evaluation_summary": run.evaluation_summary,
            "execution_blocked_reason": run.execution_blocked_reason,
            "created_at": run.created_at.isoformat(),
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.exception(f"Failed to trigger assessment: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get(
    "/documents/{doc_id}",
    summary="Get Document Assessments",
    description="Returns all assessment runs, evidence, and reviews for an archival document.",
)
async def get_document_assessments(
    doc_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
) -> List[Dict[str, Any]]:
    svc = AssessmentService(db)
    runs = await svc.get_document_assessments(doc_id)
    return [
        {
            "run_id": str(r.id),
            "framework_code": r.framework.framework_code,
            "framework_name": r.framework.name,
            "run_status": r.run_status,
            "assessor_type": r.assessor_type,
            "assessor_id": r.assessor_id,
            "model_version": r.model_version,
            "aggregate_score": float(r.aggregate_score) if r.aggregate_score is not None else None,
            "evaluation_summary": r.evaluation_summary,
            "execution_blocked_reason": r.execution_blocked_reason,
            "created_at": r.created_at.isoformat(),
            "dimensions": [
                {
                    "name": d.dimension_name,
                    "score": float(d.dimension_score) if d.dimension_score is not None else None,
                    "confidence": float(d.confidence) if d.confidence is not None else None,
                    "evidence_snippets": d.evidence_snippets,
                    "notes": d.notes,
                }
                for d in r.dimension_results
            ],
            "reviews": [
                {
                    "id": str(rev.id),
                    "reviewer_id": rev.reviewer_id,
                    "action": rev.review_action,
                    "comments": rev.comments,
                    "reviewed_at": rev.reviewed_at.isoformat(),
                }
                for rev in r.reviews
            ],
        }
        for r in runs
    ]


@router.post(
    "/runs/{run_id}/review",
    summary="Submit Human Review on Assessment",
    description="Records human-in-the-loop review, corrections, or flags on an assessment run.",
)
async def submit_assessment_review(
    run_id: uuid.UUID,
    req: SubmitAssessmentReviewRequest,
    db: AsyncSession = Depends(get_db),
    auth: AuthContext = Depends(get_current_auth),
) -> Dict[str, Any]:
    svc = AssessmentService(db)
    reviewer = auth.user_id if auth.is_authenticated else "curator_anonymous"
    try:
        rev = await svc.submit_human_review(
            assessment_run_id=run_id,
            reviewer_id=reviewer,
            review_action=req.review_action,
            corrections=req.corrections,
            comments=req.comments,
        )
        return {
            "review_id": str(rev.id),
            "run_id": str(rev.assessment_run_id),
            "reviewer_id": rev.reviewer_id,
            "review_action": rev.review_action,
            "reviewed_at": rev.reviewed_at.isoformat(),
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.exception(f"Failed to submit assessment review: {e}")
        raise HTTPException(status_code=500, detail=str(e))
