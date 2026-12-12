"""
Materializes physical archival files in storage/data/ for any DocumentMediaAsset
whose local storage_key is missing on disk (e.g., curated cultural_heritage_archive records).
"""
import asyncio
import logging
from pathlib import Path
import sys

from sqlalchemy import select
from sqlalchemy.orm import selectinload

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from backend.app.core.database import async_session_factory
from backend.app.models.document import Document
from backend.app.models.media_asset import DocumentMediaAsset
from backend.app.services.media_materializer import materialize_asset_to_path

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)-7s | %(message)s")
logger = logging.getLogger("materialize_media")

STORAGE_ROOT = Path("storage/data")


async def main():
    async with async_session_factory() as session:
        stmt = (
            select(DocumentMediaAsset)
            .options(
                selectinload(DocumentMediaAsset.document).selectinload(Document.doc_metadata),
                selectinload(DocumentMediaAsset.document).selectinload(Document.chunks),
            )
        )
        assets = (await session.execute(stmt)).scalars().all()
        created = 0
        for asset in assets:
            key = asset.storage_key or ""
            if not key or key.startswith("http"):
                continue
            dest = STORAGE_ROOT / key.lstrip("/\\")
            if dest.exists():
                continue

            materialize_asset_to_path(dest, asset, asset.document)
            created += 1

        logger.info(f"Materialized {created} missing archival media files in {STORAGE_ROOT}.")


if __name__ == "__main__":
    asyncio.run(main())
