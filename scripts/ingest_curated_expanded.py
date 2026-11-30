"""
Ingest Curated Expanded Historical & Cultural Collection into Live PostgreSQL Archive.
Expands the archive by 42 high-value curated records across:
- Indian Classical Music Traditions (Carnatic & Hindustani)
- Indian Performing Arts & Dance (Kathakali, Bharatanatyam, Odissi, Kathak, etc.)
- Visual Arts, Temple Architecture & Ancient Epigraphy (Chola, Ajanta, Ellora, Ashoka)
- Modern History & Decolonization Inflection Points (Constitution, Gandhi, Ambedkar, Tagore)
- Diagnostic Records for PRUTL, KALKI, AIDHARMA, and PASSIONIT Frameworks
"""
import asyncio
import logging
import sys
from pathlib import Path

# Ensure workspace root is in sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

# Import FastAPI app first to resolve module registry and circular imports cleanly
from backend.app.main import app
from backend.app.core.database import async_session_factory
from ingestion.cultural.curated_expanded_collection import CURATED_EXPANDED_RECORDS
from ingestion.cultural.ingester import CulturalDatasetIngester

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)-7s | %(message)s")
logger = logging.getLogger("curated_ingester")


async def run_expanded_ingestion():
    logger.info("================================================================")
    logger.info("   INGESTING CURATED EXPANDED HISTORICAL & CULTURAL COLLECTION   ")
    logger.info(f"   Target Batch Size: {len(CURATED_EXPANDED_RECORDS)} Records")
    logger.info("================================================================")

    async with async_session_factory() as session:
        ingester = CulturalDatasetIngester(session)
        summary = await ingester.ingest_collection(collection=CURATED_EXPANDED_RECORDS)

        print("\n" + "="*60)
        print("               EXPANDED INGESTION SUMMARY                      ")
        print("="*60)
        print(f"Total Records in Batch:       {summary['total_items_in_collection']}")
        print(f"Newly Ingested:               {summary['newly_ingested_count']}")
        print(f"Duplicates Skipped:           {summary['duplicate_skipped_count']}")
        print(f"Average Metadata Completeness:{summary['average_metadata_completeness_pct']}%")
        print("\nTradition Breakdown:")
        for trad, count in summary['tradition_breakdown'].items():
            print(f"  • {trad:<40}: {count}")
        print("\nModality Breakdown:")
        for mod, count in summary['modality_breakdown'].items():
            print(f"  • {mod:<40}: {count}")
        print("="*60)


if __name__ == "__main__":
    asyncio.run(run_expanded_ingestion())
