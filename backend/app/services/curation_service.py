from datetime import datetime
import logging
from typing import Any, Dict, List, Optional
import uuid
from sqlalchemy import case, desc, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from backend.app.models.curation import MetadataReview
from backend.app.models.document import Document
from backend.app.models.metadata import DocumentMetadata
from backend.app.repositories.document_repo import DocumentRepository
from backend.app.services.outbox_service import OutboxService

logger = logging.getLogger(__name__)


class HITLCurationService:
    """
    Human-in-the-Loop (HITL) Archival Metadata Curation Service.
    Enables archivists, curators, and institution admins to:
    1. Inspect AI-extracted metadata candidates.
    2. Execute APPROVE, CORRECT, or REJECT curation actions.
    3. Strictly preserve original AI values, provenance trails, and rationales.
    4. Automatically trigger outbox events and bump document version upon curation.
    """

    def __init__(self, session: AsyncSession):
        self.session = session
        self.doc_repo = DocumentRepository(session)

    async def get_pending_review_documents(
        self,
        institution_id: Optional[uuid.UUID] = None,
        limit: int = 50,
        offset: int = 0,
    ) -> List[Document]:
        """
        Fetches documents that have AI metadata or unreviewed provenance.
        """
        priority_order = case(
            (Document.verification_status.in_(["UNVERIFIED", "PENDING"]), 0),
            else_=1,
        )
        stmt = (
            select(Document)
            .options(
                selectinload(Document.doc_metadata),
                selectinload(Document.media_assets),
                selectinload(Document.metadata_reviews),
                selectinload(Document.chunks),
                selectinload(Document.entities),
            )
            .order_by(priority_order, desc(Document.created_at))
        )
        if institution_id:
            stmt = stmt.where(Document.institution_id == institution_id)

        stmt = stmt.offset(offset).limit(limit)
        res = await self.session.execute(stmt)
        return list(res.scalars().all())

    async def get_review_history(self, document_id: uuid.UUID) -> List[MetadataReview]:
        """Fetches full human curation audit trail for a document."""
        stmt = (
            select(MetadataReview)
            .where(MetadataReview.document_id == document_id)
            .order_by(desc(MetadataReview.created_at))
        )
        res = await self.session.execute(stmt)
        return list(res.scalars().all())

    async def submit_curation_review(
        self,
        document_id: uuid.UUID,
        reviewer_id: str,
        reviewer_role: str,
        target_field: str,
        action: str,  # APPROVE, CORRECT, REJECT
        reviewed_value: Optional[Any] = None,
        rationale: Optional[str] = None,
    ) -> MetadataReview:
        """
        Executes a curation action on a document's metadata field:
        - APPROVE: Confirms AI-extracted value as human-verified.
        - CORRECT: Updates field value while logging original value into provenance audit trail.
        - REJECT: Discards AI value or marks as disputed.
        Emits a DOCUMENT_UPDATED outbox event and increments document_version.
        """
        doc = await self.doc_repo.get_by_id(document_id)
        if not doc:
            raise ValueError(f"Document not found: {document_id}")

        meta = doc.doc_metadata
        action_upper = action.upper()
        if action_upper not in ["APPROVE", "CORRECT", "REJECT"]:
            raise ValueError(f"Invalid curation action: {action}. Must be APPROVE, CORRECT, or REJECT.")

        # Determine original value of the target field
        original_val = None
        if hasattr(doc, target_field):
            original_val = getattr(doc, target_field)
        elif meta and hasattr(meta, target_field):
            original_val = getattr(meta, target_field)
        elif meta and meta.ai_metadata and target_field in meta.ai_metadata:
            original_val = meta.ai_metadata[target_field]

        review = MetadataReview(
            document_id=document_id,
            reviewer_id=reviewer_id,
            reviewer_role=reviewer_role,
            target_field=target_field,
            original_value=original_val,
            reviewed_value=reviewed_value if action_upper == "CORRECT" else original_val,
            action=action_upper,
            rationale=rationale,
            status="APPLIED",
            applied_at=datetime.utcnow(),
        )
        self.session.add(review)

        # Apply correction or approval
        if meta:
            prov = list(meta.provenance or [])
            curation_audit_entry = {
                "step": "hitl_curation",
                "action": action_upper,
                "field": target_field,
                "original_value": original_val,
                "reviewed_value": reviewed_value if action_upper == "CORRECT" else original_val,
                "reviewer_id": reviewer_id,
                "reviewer_role": reviewer_role,
                "rationale": rationale,
                "timestamp": datetime.utcnow().isoformat(),
            }
            prov.append(curation_audit_entry)
            meta.provenance = prov

            if action_upper == "CORRECT" and reviewed_value is not None:
                # Update field
                if hasattr(doc, target_field):
                    setattr(doc, target_field, reviewed_value)
                elif hasattr(meta, target_field):
                    setattr(meta, target_field, reviewed_value)
                if meta.ai_metadata and target_field in meta.ai_metadata:
                    meta_dict = dict(meta.ai_metadata)
                    meta_dict[target_field] = reviewed_value
                    meta.ai_metadata = meta_dict

            elif action_upper == "APPROVE":
                doc.verification_status = "VERIFIED"
                doc.quality_score = min(100.0, float(doc.quality_score or 85.0) + 10.0)

            elif action_upper == "REJECT":
                doc.verification_status = "DISPUTED"

        # Increment document version and emit outbox event for Elasticsearch sync
        doc.document_version = (doc.document_version or 1) + 1
        doc.updated_at = datetime.utcnow()

        await OutboxService.record_event(
            session=self.session,
            aggregate_type="document",
            aggregate_id=doc.id,
            event_type="DOCUMENT_UPDATED",
            payload={
                "id": str(doc.id),
                "title": doc.title,
                "description": doc.description,
                "curated_field": target_field,
                "curation_action": action_upper,
                "version": doc.document_version,
            },
            version=doc.document_version,
        )

        await self.session.commit()
        await self.session.refresh(review)
        logger.info(
            f"Applied HITL curation {action_upper} on doc {document_id}:{target_field} by {reviewer_id}"
        )
        return review
