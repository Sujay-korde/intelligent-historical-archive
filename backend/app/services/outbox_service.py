from datetime import datetime, timedelta
import logging
from typing import Any, Dict, List, Optional
import uuid

from sqlalchemy import select, and_, or_, func
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.models.outbox import SearchOutboxEvent

logger = logging.getLogger(__name__)


class OutboxService:
    """
    Durable Transactional Outbox Manager for search index synchronization.
    Guarantees:
    - Atomicity: Outbox events are committed in the same DB transaction as document state changes.
    - Idempotency & Version Guard: Events carry monotonic version numbers; out-of-order/older
      events are prevented from overwriting newer indexed documents.
    - Recoverable Leasing: Distributed workers acquire time-bounded leases with automatic timeout recovery.
    - Partial Failure Handling: Dead-letter classification after exceeding max retries.
    - Controlled Replay: Ability to rewind and replay events for reindexing.
    """

    @classmethod
    async def record_event(
        cls,
        session: AsyncSession,
        aggregate_id: uuid.UUID,
        event_type: str,
        payload: Dict[str, Any],
        version: int = 1,
        aggregate_type: str = "document",
    ) -> SearchOutboxEvent:
        event = SearchOutboxEvent(
            id=uuid.uuid4(),
            aggregate_type=aggregate_type,
            aggregate_id=aggregate_id,
            event_type=event_type,
            payload=payload,
            version=version,
            status="PENDING",
            retry_count=0,
            max_retries=5,
        )
        session.add(event)
        await session.flush()
        return event

    @classmethod
    async def lease_pending_events(
        cls,
        session: AsyncSession,
        batch_size: int = 50,
        lease_seconds: int = 60,
        worker_id: str = "indexer-worker-1",
    ) -> List[SearchOutboxEvent]:
        """
        Leases a batch of pending or expired-lease outbox events for processing.
        """
        now = datetime.utcnow()
        lease_cutoff = now + timedelta(seconds=lease_seconds)

        # Query pending or expired processing events
        stmt = (
            select(SearchOutboxEvent)
            .where(
                and_(
                    SearchOutboxEvent.status.in_(["PENDING", "PROCESSING"]),
                    SearchOutboxEvent.retry_count < SearchOutboxEvent.max_retries,
                    or_(
                        SearchOutboxEvent.status == "PENDING",
                        SearchOutboxEvent.lease_until.is_(None),
                        SearchOutboxEvent.lease_until < now,
                    ),
                )
            )
            .order_by(SearchOutboxEvent.created_at.asc(), SearchOutboxEvent.version.asc())
            .limit(batch_size)
            .with_for_update(skip_locked=True)
        )

        try:
            res = await session.execute(stmt)
            events = list(res.scalars().all())
        except Exception:
            # Fallback if with_for_update is not supported (e.g. SQLite test engine)
            stmt_fallback = (
                select(SearchOutboxEvent)
                .where(
                    and_(
                        SearchOutboxEvent.status.in_(["PENDING", "PROCESSING"]),
                        SearchOutboxEvent.retry_count < SearchOutboxEvent.max_retries,
                        or_(
                            SearchOutboxEvent.status == "PENDING",
                            SearchOutboxEvent.lease_until.is_(None),
                            SearchOutboxEvent.lease_until < now,
                        ),
                    )
                )
                .order_by(SearchOutboxEvent.created_at.asc(), SearchOutboxEvent.version.asc())
                .limit(batch_size)
            )
            res = await session.execute(stmt_fallback)
            events = list(res.scalars().all())

        for ev in events:
            ev.status = "PROCESSING"
            ev.locked_by = worker_id
            ev.lease_until = lease_cutoff

        if events:
            await session.commit()

        return events

    @classmethod
    async def mark_published(cls, session: AsyncSession, event_id: uuid.UUID) -> None:
        stmt = select(SearchOutboxEvent).where(SearchOutboxEvent.id == event_id)
        ev = (await session.execute(stmt)).scalar_one_or_none()
        if ev:
            ev.status = "PUBLISHED"
            ev.processed_at = datetime.utcnow()
            ev.lease_until = None
            ev.locked_by = None
            ev.error_message = None
            await session.commit()

    @classmethod
    async def mark_failed(cls, session: AsyncSession, event_id: uuid.UUID, error_message: str) -> None:
        stmt = select(SearchOutboxEvent).where(SearchOutboxEvent.id == event_id)
        ev = (await session.execute(stmt)).scalar_one_or_none()
        if ev:
            ev.retry_count += 1
            ev.error_message = error_message
            ev.lease_until = None
            ev.locked_by = None
            if ev.retry_count >= ev.max_retries:
                ev.status = "DEAD_LETTER"
                logger.error(f"Outbox event {event_id} exceeded max retries. Moved to DEAD_LETTER: {error_message}")
            else:
                ev.status = "PENDING"
            await session.commit()

    @classmethod
    def is_stale_event(cls, current_indexed_version: Optional[int], incoming_version: int) -> bool:
        """
        Monotonic version guard:
        If an event with version <= current_indexed_version arrives out of order,
        it must be discarded as stale to prevent newer index state from being corrupted.
        """
        if current_indexed_version is None:
            return False
        return incoming_version <= current_indexed_version

    @classmethod
    async def replay_events(
        cls,
        session: AsyncSession,
        aggregate_id: Optional[uuid.UUID] = None,
        from_timestamp: Optional[datetime] = None,
    ) -> int:
        """
        Controlled replay mechanism: resets published or dead-letter events to PENDING.
        """
        stmt = select(SearchOutboxEvent)
        if aggregate_id:
            stmt = stmt.where(SearchOutboxEvent.aggregate_id == aggregate_id)
        if from_timestamp:
            stmt = stmt.where(SearchOutboxEvent.created_at >= from_timestamp)

        res = await session.execute(stmt)
        events = res.scalars().all()
        count = 0
        for ev in events:
            ev.status = "PENDING"
            ev.retry_count = 0
            ev.lease_until = None
            ev.locked_by = None
            ev.error_message = None
            count += 1

        if count > 0:
            await session.commit()
        return count
