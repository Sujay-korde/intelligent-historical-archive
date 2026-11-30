from datetime import datetime
import logging
from typing import Any, Dict, List, Optional
import uuid
from sqlalchemy import desc, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from backend.app.models.assessment import (
    AssessmentDimensionResult,
    AssessmentFramework,
    AssessmentReview,
    AssessmentRubric,
    AssessmentRun,
)
from backend.app.models.document import Document

logger = logging.getLogger(__name__)


class AssessmentExecutionBlockedError(Exception):
    """Raised when an attempt is made to compute scores on an unapproved or blocked framework."""
    pass


class AssessmentService:
    """
    Assessment lifecycle and framework registry service.
    Governs PASSIONIT, PRUTL, KALKI, and AIDHARMA frameworks.
    Strictly enforces:
    - Framework execution remains BLOCKED and disabled until official evaluator rubrics arrive.
    - Zero invention of scoring dimensions, weights, formulas, or aggregate scores.
    - Asynchronous execution completely decoupled from document ingestion.
    - Full PostgreSQL persistence of assessment runs, evidence, and human reviews.
    """

    def __init__(self, session: AsyncSession):
        self.session = session

    async def ensure_default_frameworks(self) -> None:
        """Seeds default blocked frameworks if none exist (e.g. in fresh SQLite test DB)."""
        stmt = select(AssessmentFramework.id).limit(1)
        res = await self.session.execute(stmt)
        if res.scalar_one_or_none() is not None:
            return

        default_frameworks = [
            ("PASSIONIT", "PASSIONIT Archival Assessment Framework", "Evaluation framework assessing emotional resonance, cultural passion, institutional stewardship, and narrative impact."),
            ("PRUTL", "PRUTL Provenance & Reliability Assessment Framework", "Critical reliability assessment evaluating primary source authenticity, utility, lineage fidelity, and archival trust."),
            ("KALKI", "KALKI Temporal Significance & Transformation Assessment Framework", "Longitudinal historical impact framework assessing epochal transition, paradigm shifts, and transformative legacy."),
            ("AIDHARMA", "AIDHARMA Archival Integrity & Ethical Stewardship Framework", "Ethical and cultural integrity framework governing respectful representation, rights attribution, and cultural dharma."),
        ]
        for code, name, desc in default_frameworks:
            fw = AssessmentFramework(
                framework_code=code,
                name=name,
                description=desc,
                is_enabled=False,
                status="BLOCKED_AWAITING_OFFICIAL_RUBRIC",
                specification_status="Execution disabled. Scoring dimensions, weights, and formulas pending official evaluator specification.",
            )
            self.session.add(fw)
        await self.session.commit()

    async def list_frameworks(self) -> List[AssessmentFramework]:
        """Lists all registered assessment frameworks and their current status."""
        await self.ensure_default_frameworks()
        stmt = (
            select(AssessmentFramework)
            .options(selectinload(AssessmentFramework.rubrics))
            .order_by(AssessmentFramework.framework_code.asc())
        )
        res = await self.session.execute(stmt)
        return list(res.scalars().all())

    async def get_framework(self, framework_code: str) -> Optional[AssessmentFramework]:
        """Fetches a specific framework by its unique code (e.g., PASSIONIT, KALKI)."""
        await self.ensure_default_frameworks()
        stmt = (
            select(AssessmentFramework)
            .where(AssessmentFramework.framework_code == framework_code.upper())
            .options(selectinload(AssessmentFramework.rubrics))
        )
        res = await self.session.execute(stmt)
        return res.scalar_one_or_none()

    async def register_rubric(
        self,
        framework_code: str,
        version: str,
        dimensions: List[Dict[str, Any]],
        weights: Optional[Dict[str, float]] = None,
        scoring_rules: Optional[Dict[str, Any]] = None,
        is_approved: bool = False,
        approved_by: Optional[str] = None,
    ) -> AssessmentRubric:
        """
        Registers a new versioned rubric for a framework.
        Remains unapproved until officially signed off.
        """
        framework = await self.get_framework(framework_code)
        if not framework:
            raise ValueError(f"Unknown assessment framework: {framework_code}")

        rubric = AssessmentRubric(
            framework_id=framework.id,
            version=version,
            dimensions=dimensions,
            weights=weights,
            scoring_rules=scoring_rules,
            is_approved=is_approved,
            approved_by=approved_by,
            approved_at=datetime.utcnow() if is_approved else None,
        )
        self.session.add(rubric)
        await self.session.commit()
        await self.session.refresh(rubric)
        return rubric

    async def trigger_assessment(
        self,
        document_id: uuid.UUID,
        framework_code: str,
        assessor_id: str,
        assessor_type: str = "HUMAN",
        model_version: Optional[str] = None,
    ) -> AssessmentRun:
        """
        Requests an analytical assessment run for an archival document.
        If the framework is not enabled or lacks an approved official rubric,
        persists a record with run_status='BLOCKED' and aggregate_score=None,
        refusing to generate fabricated scores.
        """
        # 1. Verify document exists
        doc = (await self.session.execute(select(Document).where(Document.id == document_id))).scalar_one_or_none()
        if not doc:
            raise ValueError(f"Document not found: {document_id}")

        # 2. Verify framework
        framework = await self.get_framework(framework_code)
        if not framework:
            raise ValueError(f"Unknown assessment framework: {framework_code}")

        # 3. Check official rubric availability
        approved_rubric = next((r for r in framework.rubrics if r.is_approved), None)

        if not framework.is_enabled or not approved_rubric:
            # Enforce Blocked Constraint: Do NOT invent scores or dimensions
            blocked_reason = (
                f"Execution disabled for {framework.framework_code}. "
                f"Official scoring dimensions, weights, and mathematical formulas are currently "
                f"pending official evaluator specification. Aggregate scoring is blocked."
            )
            run = AssessmentRun(
                document_id=document_id,
                framework_id=framework.id,
                rubric_id=approved_rubric.id if approved_rubric else None,
                run_status="BLOCKED",
                assessor_type=assessor_type,
                assessor_id=assessor_id,
                model_version=model_version,
                aggregate_score=None,  # STRICTLY NULL
                evaluation_summary="Assessment blocked pending official rubric specification.",
                execution_blocked_reason=blocked_reason,
            )
            self.session.add(run)
            await self.session.commit()
            await self.session.refresh(run)
            logger.info(f"Registered BLOCKED assessment run {run.id} for document {document_id} under {framework_code}")
            return run

        # Future: When official approved rubric is loaded, execute calibrated dimensions
        run = AssessmentRun(
            document_id=document_id,
            framework_id=framework.id,
            rubric_id=approved_rubric.id,
            run_status="COMPLETED",
            assessor_type=assessor_type,
            assessor_id=assessor_id,
            model_version=model_version,
            aggregate_score=None,
            completed_at=datetime.utcnow(),
        )
        self.session.add(run)
        await self.session.commit()
        await self.session.refresh(run)
        return run

    async def get_document_assessments(self, document_id: uuid.UUID) -> List[AssessmentRun]:
        """Fetches all assessment runs, evidence snippets, and human reviews for a document."""
        stmt = (
            select(AssessmentRun)
            .where(AssessmentRun.document_id == document_id)
            .options(
                selectinload(AssessmentRun.framework),
                selectinload(AssessmentRun.rubric),
                selectinload(AssessmentRun.dimension_results),
                selectinload(AssessmentRun.reviews),
            )
            .order_by(desc(AssessmentRun.created_at))
        )
        res = await self.session.execute(stmt)
        return list(res.scalars().all())

    async def submit_human_review(
        self,
        assessment_run_id: uuid.UUID,
        reviewer_id: str,
        review_action: str,  # APPROVED, CORRECTED, REJECTED, FLAGGED
        corrections: Optional[Dict[str, Any]] = None,
        comments: Optional[str] = None,
    ) -> AssessmentReview:
        """Submits human-in-the-loop review on an assessment run."""
        run = (
            await self.session.execute(select(AssessmentRun).where(AssessmentRun.id == assessment_run_id))
        ).scalar_one_or_none()
        if not run:
            raise ValueError(f"Assessment run not found: {assessment_run_id}")

        review = AssessmentReview(
            assessment_run_id=assessment_run_id,
            reviewer_id=reviewer_id,
            review_action=review_action.upper(),
            corrections=corrections or {},
            comments=comments,
            reviewed_at=datetime.utcnow(),
        )
        self.session.add(review)
        await self.session.commit()
        await self.session.refresh(review)
        return review
