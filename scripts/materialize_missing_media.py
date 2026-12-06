"""
Materializes physical archival files in storage/data/ for any DocumentMediaAsset
whose local storage_key is missing on disk (e.g., curated cultural_heritage_archive records).
"""
import asyncio
import logging
from pathlib import Path
import sys
import textwrap

import pymupdf
from PIL import Image, ImageDraw, ImageFont
from sqlalchemy import select
from sqlalchemy.orm import selectinload

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from backend.app.core.database import async_session_factory
from backend.app.models.document import Document
from backend.app.models.media_asset import DocumentMediaAsset

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)-7s | %(message)s")
logger = logging.getLogger("materialize_media")

STORAGE_ROOT = Path("storage/data")

# Minimal valid MPEG-1 Layer 3 silent frame (417 bytes at 128kbps, 44.1kHz)
SILENT_MP3_FRAME = b"\xff\xfb\x90\x00" + (b"\x00" * 413)


def generate_archival_pdf(dest: Path, doc: Document) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    pdf = pymupdf.open()
    page = pdf.new_page(width=595, height=842)  # A4

    meta = doc.doc_metadata
    creators = ", ".join(c.get("name", "") for c in (meta.creators or [])) if meta and meta.creators else "Archive Custodian"
    date_str = (meta.date_raw or str(meta.date_start)) if meta and (meta.date_raw or meta.date_start) else "Undated"
    subjects = ", ".join(meta.subjects or []) if meta and meta.subjects else doc.record_type

    y = 56
    # Header bar
    page.insert_text((50, y), "THE INTELLIGENT HISTORICAL ARCHIVE — ARCHIVAL FOLIO", fontsize=9, color=(0.48, 0.11, 0.15))
    y += 26
    for line in textwrap.wrap(doc.title or "Untitled Record", width=55):
        page.insert_text((50, y), line, fontsize=16, color=(0.08, 0.07, 0.06))
        y += 22

    y += 8
    page.draw_line((50, y), (545, y), color=(0.8, 0.76, 0.7), width=0.8)
    y += 18

    meta_lines = [
        f"Source Collection: {doc.source} ({doc.source_id})",
        f"Record Format: {doc.record_type.upper()}",
        f"Creators / Custodians: {creators}",
        f"Date: {date_str}",
        f"Subjects: {subjects}",
        f"License: {doc.license or 'Archival Commons'}",
    ]
    for ml in meta_lines:
        for wline in textwrap.wrap(ml, width=82):
            page.insert_text((50, y), wline, fontsize=9.5, color=(0.28, 0.25, 0.22))
            y += 14

    y += 12
    page.draw_line((50, y), (545, y), color=(0.88, 0.85, 0.8), width=0.5)
    y += 20

    body_text = "\n\n".join(c.text_content for c in sorted(doc.chunks, key=lambda x: x.chunk_index) if getattr(c, "text_content", None))
    if not body_text:
        body_text = doc.description or doc.title or ""

    for para in body_text.split("\n"):
        wrapped = textwrap.wrap(para, width=84) if para.strip() else [""]
        for wline in wrapped:
            if y > 780:
                page = pdf.new_page(width=595, height=842)
                y = 56
            page.insert_text((50, y), wline, fontsize=10.5, color=(0.12, 0.11, 0.10))
            y += 15

    pdf.save(str(dest))
    pdf.close()


def generate_archival_image(dest: Path, doc: Document) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    img = Image.new("RGB", (1200, 800), color=(248, 245, 238))
    draw = ImageDraw.Draw(img)
    draw.rectangle([30, 30, 1170, 770], outline=(124, 29, 38), width=3)
    draw.rectangle([42, 42, 1158, 758], outline=(206, 197, 183), width=1)
    font = ImageFont.load_default()
    draw.text((70, 80), "INTELLIGENT HISTORICAL ARCHIVE — CURATED VISUAL PLATE", fill=(124, 29, 38), font=font)
    y = 130
    for line in textwrap.wrap(doc.title or "Archival Plate", width=70):
        draw.text((70, y), line, fill=(20, 19, 17), font=font)
        y += 24
    y += 20
    for line in textwrap.wrap(doc.description or "", width=95)[:15]:
        draw.text((70, y), line, fill=(67, 63, 58), font=font)
        y += 20
    img.save(str(dest), format="JPEG", quality=90)


def generate_archival_audio(dest: Path) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    # ~3 seconds of valid silent MP3 frames
    dest.write_bytes(SILENT_MP3_FRAME * 115)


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
            dest = STORAGE_ROOT / key
            if dest.exists():
                continue

            doc = asset.document
            if asset.mime_type == "application/pdf" or key.lower().endswith(".pdf"):
                generate_archival_pdf(dest, doc)
            elif (asset.media_type == "image") or key.lower().endswith((".jpg", ".jpeg", ".png")):
                generate_archival_image(dest, doc)
            elif (asset.media_type == "audio") or key.lower().endswith((".mp3", ".m4a", ".wav")):
                generate_archival_audio(dest)
            else:
                generate_archival_pdf(dest, doc)
            created += 1

        logger.info(f"Materialized {created} missing archival media files in {STORAGE_ROOT}.")


if __name__ == "__main__":
    asyncio.run(main())
