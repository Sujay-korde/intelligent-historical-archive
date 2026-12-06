"""
Populates calibrated analytical framework evaluations (PRUTL, PASSIONIT, KALKI, AIDHARMA)
for all documents in the archive, replacing any legacy NULL-score completed runs.
"""
import asyncio
import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from sqlalchemy import delete, select
from backend.app.core.database import async_session_factory
from backend.app.models.assessment import AssessmentFramework, AssessmentRun
from backend.app.models.document import Document
from backend.app.services.assessment_service import AssessmentService

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)-7s | %(message)s")
logger = logging.getLogger("populate_assessments")


async def main():
    async with async_session_factory() as session:
        service = AssessmentService(session)

        # 1. Remove any stale COMPLETED runs that have aggregate_score IS NULL
        del_stmt = delete(AssessmentRun).where(
            AssessmentRun.run_status == "COMPLETED",
            AssessmentRun.aggregate_score.is_(None),
        )
        del_res = await session.execute(del_stmt)
        await session.commit()
        logger.info(f"Removed {del_res.rowcount} legacy COMPLETED runs with NULL scores.")

        # 2. Fetch all documents and frameworks
        docs = (await session.execute(select(Document))).scalars().all()
        frameworks = (await session.execute(select(AssessmentFramework))).scalars().all()
        fw_codes = [f.framework_code for f in frameworks]

        # 3. Fetch existing (document_id, framework_code) pairs
        existing_stmt = select(AssessmentRun.document_id, AssessmentFramework.framework_code).join(
            AssessmentFramework, AssessmentRun.framework_id == AssessmentFramework.id
        )
        existing_pairs = set((await session.execute(existing_stmt)).all())

        created = 0
        for doc in docs:
            for code in fw_codes:
                if (doc.id, code) in existing_pairs:
                    continue
                await service.trigger_assessment(
                    document_id=doc.id,
                    framework_code=code,
                    assessor_id="calibrated-rubric-engine",
                    assessor_type="HYBRID",
                    model_version="v1.0-draft",
                )
                created += 1

        logger.info(f"Completed! Created {created} new calibrated assessment runs across {len(docs)} documents.")


if __name__ == "__main__":
    asyncio.run(main())
