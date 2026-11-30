import uuid
from datetime import datetime
from typing import List, Optional, Tuple, Union
from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from backend.app.core.security import AccessLevel, AuthContext, UserRole, VerificationStatus
from backend.app.models.document import Document
from backend.app.models.media_asset import DocumentMediaAsset
from backend.app.models.metadata import DocumentMetadata
from backend.app.schemas.canonical import CanonicalArchiveRecord
from backend.app.services.outbox_service import OutboxService


class DocumentRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create_from_canonical(
        self, record: CanonicalArchiveRecord
    ) -> Document:
        # Check if record already exists
        stmt = select(Document).where(
            Document.source == record.source,
            Document.source_id == record.source_id,
        )
        existing = (await self.session.execute(stmt)).scalar_one_or_none()
        if existing:
            return existing

        inst_id = None
        if record.institution_id:
            inst_id = uuid.UUID(str(record.institution_id)) if not isinstance(record.institution_id, uuid.UUID) else record.institution_id
        
        b_id = None
        if record.batch_id:
            b_id = uuid.UUID(str(record.batch_id)) if not isinstance(record.batch_id, uuid.UUID) else record.batch_id

        doc = Document(
            institution_id=inst_id,
            batch_id=b_id,
            source=record.source,
            source_id=record.source_id,
            title=record.title,
            description=record.description,
            record_type=record.record_type,
            source_url=record.source_url,
            status="INGESTED",
            processing_stage="INITIAL",
            # Security Rule: Never default unknown rights or access classifications to public.
            access_level=record.access_level or AccessLevel.RESTRICTED.value,
            license=record.license or "RESTRICTED_RIGHTS_RESERVED",
            rights_statement=record.rights_statement,
            verification_status=record.verification_status or VerificationStatus.UNVERIFIED.value,
            embargo_until=record.embargo_until,
        )
        self.session.add(doc)
        await self.session.flush()

        # Parse dates into datetime.date if string format
        d_start = None
        d_end = None
        if record.date_start:
            try:
                from datetime import datetime as dt_cls
                d_start = dt_cls.fromisoformat(record.date_start.split("T")[0]).date()
            except Exception:
                d_start = None
        if record.date_end:
            try:
                from datetime import datetime as dt_cls
                d_end = dt_cls.fromisoformat(record.date_end.split("T")[0]).date()
            except Exception:
                d_end = None

        # Add metadata
        meta = DocumentMetadata(
            document_id=doc.id,
            creators=[c.model_dump(mode="json") for c in record.creators],
            date_raw=record.date_raw,
            date_start=d_start,
            date_end=d_end,
            date_is_circa=record.date_is_circa,
            locations=record.locations,
            language=record.language or "English",
            subjects=record.subjects,
            rights=record.rights if isinstance(record.rights, dict) else {"statement": str(record.rights)},
            external_ids=record.external_ids,
            raw_metadata=record.raw_metadata,
            provenance=[p.model_dump(mode="json") for p in record.provenance_records],
        )
        self.session.add(meta)
        doc.doc_metadata = meta

        # Add media assets
        for asset in record.media_assets:
            m = DocumentMediaAsset(
                document_id=doc.id,
                asset_role=asset.asset_role,
                media_type=asset.media_type,
                mime_type=asset.mime_type,
                storage_key=asset.storage_key or asset.url or "",
                file_size_bytes=asset.file_size_bytes,
                checksum_sha256=asset.checksum_sha256,
                page_number=asset.page_number,
            )
            self.session.add(m)

        await self.session.flush()

        # Emit Transactional Outbox Event for durable Elasticsearch indexing
        await OutboxService.record_event(
            session=self.session,
            aggregate_id=doc.id,
            event_type="DOCUMENT_CREATED",
            version=doc.document_version,
            payload={
                "document_id": str(doc.id),
                "title": doc.title,
                "source": doc.source,
                "source_id": doc.source_id,
                "record_type": doc.record_type,
                "status": doc.status,
                "institution_id": str(doc.institution_id) if doc.institution_id else None,
                "access_level": doc.access_level,
                "verification_status": doc.verification_status,
                "version": doc.document_version,
            },
        )

        return doc

    async def get_by_id(
        self,
        document_id: uuid.UUID,
        auth: Optional[AuthContext] = None,
    ) -> Optional[Document]:
        stmt = (
            select(Document)
            .where(Document.id == document_id)
            .options(
                selectinload(Document.media_assets),
                selectinload(Document.doc_metadata),
                selectinload(Document.entities),
                selectinload(Document.chunks),
            )
        )
        result = await self.session.execute(stmt)
        doc = result.scalar_one_or_none()
        if not doc:
            return None

        # Enforce tenant isolation if auth context is supplied
        if auth and not auth.can_access_document(doc):
            return None

        return doc

    async def list_documents(
        self,
        page: int = 1,
        page_size: int = 20,
        source: Optional[str] = None,
        status: Optional[str] = None,
        institution_id: Optional[uuid.UUID] = None,
        access_level: Optional[str] = None,
        auth: Optional[AuthContext] = None,
    ) -> Tuple[List[Document], int]:
        query = select(Document)

        if source:
            query = query.where(Document.source == source)
        if status:
            query = query.where(Document.status == status)
        if access_level:
            query = query.where(Document.access_level == access_level)

        # Tenant isolation and access level enforcement
        if auth is None or not auth.is_authenticated or auth.role == UserRole.PUBLIC_USER:
            # Anonymous or public user: strictly PUBLIC, verified, non-embargoed
            query = query.where(
                Document.access_level == AccessLevel.PUBLIC.value,
                Document.verification_status != VerificationStatus.RESTRICTED.value,
                or_(Document.embargo_until.is_(None), Document.embargo_until <= func.now()),
            )
            if institution_id:
                query = query.where(Document.institution_id == institution_id)
        elif auth.is_superadmin():
            if institution_id:
                query = query.where(Document.institution_id == institution_id)
        else:
            # Authenticated institution staff or researcher
            # Can see PUBLIC records OR their own institution's records
            if institution_id and str(institution_id) != str(auth.institution_id):
                # Requesting another institution's items -> only show public verified
                query = query.where(
                    Document.institution_id == institution_id,
                    Document.access_level == AccessLevel.PUBLIC.value,
                    Document.verification_status != VerificationStatus.RESTRICTED.value,
                    or_(Document.embargo_until.is_(None), Document.embargo_until <= func.now()),
                )
            else:
                # Own institution or general search across accessible records
                query = query.where(
                    or_(
                        Document.access_level == AccessLevel.PUBLIC.value,
                        Document.institution_id == auth.institution_id,
                    )
                )

        count_stmt = select(func.count()).select_from(query.subquery())
        total = (await self.session.execute(count_stmt)).scalar() or 0

        offset = (page - 1) * page_size
        items_stmt = (
            query.order_by(Document.created_at.desc())
            .offset(offset)
            .limit(page_size)
            .options(selectinload(Document.doc_metadata))
        )
        items = (await self.session.execute(items_stmt)).scalars().all()
        return list(items), total

    async def update_status(
        self,
        document_id: uuid.UUID,
        status: str,
        processing_stage: Optional[str] = None,
        quality_score: Optional[float] = None,
    ) -> None:
        doc = await self.get_by_id(document_id)
        if doc:
            doc.status = status
            if processing_stage:
                doc.processing_stage = processing_stage
            if quality_score is not None:
                doc.quality_score = quality_score
            doc.document_version += 1
            doc.indexing_status = "PENDING"
            await self.session.flush()

            # Emit DOCUMENT_UPDATED outbox event
            await OutboxService.record_event(
                session=self.session,
                aggregate_id=doc.id,
                event_type="DOCUMENT_UPDATED",
                version=doc.document_version,
                payload={
                    "document_id": str(doc.id),
                    "title": doc.title,
                    "status": doc.status,
                    "processing_stage": doc.processing_stage,
                    "version": doc.document_version,
                    "access_level": doc.access_level,
                    "verification_status": doc.verification_status,
                },
            )

    async def delete_document(
        self,
        document_id: uuid.UUID,
        auth: Optional[AuthContext] = None,
    ) -> bool:
        """
        Deletes a document and records a durable DOCUMENT_DELETED tombstone outbox event.
        """
        doc = await self.get_by_id(document_id, auth=auth)
        if not doc:
            return False

        tombstone_version = doc.document_version + 1

        # Emit DOCUMENT_DELETED tombstone event before removal
        await OutboxService.record_event(
            session=self.session,
            aggregate_id=doc.id,
            event_type="DOCUMENT_DELETED",
            version=tombstone_version,
            payload={
                "document_id": str(doc.id),
                "is_deleted": True,
                "version": tombstone_version,
                "deleted_at": datetime.utcnow().isoformat(),
            },
        )

        await self.session.delete(doc)
        await self.session.flush()
        return True
