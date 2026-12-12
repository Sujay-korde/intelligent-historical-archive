"""
On-demand and batch materialization of archival media files from PostgreSQL
document metadata and extracted passage chunks.

Ensures every authorized document record remains viewable in Primary Scan even
on ephemeral container storage (e.g. Railway) where pre-seeded binary assets
under storage/data/ are not bundled into the container image.
"""
import asyncio
import base64
import logging
import os
import struct
import textwrap
import unicodedata
from pathlib import Path
from typing import Optional

import pymupdf
from PIL import Image, ImageDraw, ImageFont

from backend.app.models.document import Document
from backend.app.models.media_asset import DocumentMediaAsset

logger = logging.getLogger(__name__)

# Minimal valid MPEG-1 Layer 3 silent frame (417 bytes at 128kbps, 44.1kHz)
_SILENT_MP3_FRAME = b"\xff\xfb\x90\x00" + (b"\x00" * 413)

# 2-second dark-canvas faststart H.264/AAC MP4 (5,008 bytes)
_TINY_MP4_B64 = (
    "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"
    "AQAAAAEAAAABAAAAAQAAAAEAAAABAAAAAQAAAAEAAAABAAAAAQAAAAEAAAABAAAA"
    "AQAAAAEAAAABAAAAAQAAAAEAAAABAAAAAQAAAAEAAAABAAAAAQAAAAEAAAABAAAA"
    "AQAAAAEAAAABAAAAAQAAAAEAAAABAAAAAQAAAAEAAAABAAAAAQAAAAEAAAABAAAA"
    "AQAAAAEAAAABAAAAAQAAAAEAAAABAAAAAQAAAAEAAAABAAAANRzdGNvAAAAAAAA"
    "ADEAAA8tAAAPTwAAD2QAAA95AAAPlwAAD6oAAA+/AAAP1AAAD/IAABAFAAAQGgAA"
    "EC8AABBJAAAQYAAAEHUAABCKAAAQpAAAELsAABDQAAAQ5QAAEP8AABEWAAARKwAA"
    "ETwAABFaAAARcQAAEYYAABGXAAARtQAAEcwAABHdAAAR8gAAEhAAABInAAASOAAA"
    "Ek0AABJrAAASggAAEpMAABKoAAASxgAAEtkAABLuAAATAwAAEyEAABM0AAATSQAA"
    "E14AABN4AAAAGnNncGQBAAAAcm9sbAAAAAIAAAAB//8AAAAcc2JncAAAAAByb2xs"
    "AAAAAQAAAFgAAAABAAAAYnVkdGEAAABabWV0YQAAAAAAAAAhaGRscgAAAAAAAAAA"
    "bWRpcmFwcGwAAAAAAAAAAAAAAAAtaWxzdAAAACWpdG9vAAAAHWRhdGEAAAABAAAA"
    "AExhdmY2MC4xNi4xMDAAAAAIZnJlZQAAB2ttZGF0AAACrgYF//+q3EXpvebZSLeW"
    "LNgg2SPu73gyNjQgLSBjb3JlIDE2NCByMzEwOCAzMWUxOWY5IC0gSC4yNjQvTVBF"
    "Ry00IEFWQyBjb2RlYyAtIENvcHlsZWZ0IDIwMDMtMjAyMyAtIGh0dHA6Ly93d3cu"
    "dmlkZW9sYW4ub3JnL3gyNjQuaHRtbCAtIG9wdGlvbnM6IGNhYmFjPTEgcmVmPTMg"
    "ZGVibG9jaz0xOjA6MCBhbmFseXNlPTB4MzoweDExMyBtZT1oZXggc3VibWU9NyBw"
    "c3k9MSBwc3lfcmQ9MS4wMDowLjAwIG1peGVkX3JlZj0xIG1lX3JhbmdlPTE2IGNo"
    "cm9tYV9tZT0xIHRyZWxsaXM9MSA4eDhkY3Q9MSBjcW09MCBkZWFkem9uZT0yMSwx"
    "MSBmYXN0X3Bza2lwPTEgY2hyb21hX3FwX29mZnNldD0tMiB0aHJlYWRzPTYgbG9v"
    "a2FoZWFkX3RocmVhZHM9MSBzbGljZWRfdGhyZWFkcz0wIG5yPTAgZGVjaW1hdGU9"
    "MSBpbnRlcmxhY2VkPTAgYmx1cmF5X2NvbXBhdD0wIGNvbnN0cmFpbmVkX2ludHJh"
    "PTAgYmZyYW1lcz0zIGJfcHlyYW1pZD0yIGJfYWRhcHQ9MSBiX2JpYXM9MCBkaXJl"
    "Y3Q9MSB3ZWlnaHRiPTEgb3Blbl9nb3A9MCB3ZWlnaHRwPTIga2V5aW50PTI1MCBr"
    "ZXlpbnRfbWluPTI1IHNjZW5lY3V0PTQwIGludHJhX3JlZnJlc2g9MCByY19sb29r"
    "YWhlYWQ9NDAgcmM9Y3JmIG1idHJlZT0xIGNyZj0yMy4wIHFjb21wPTAuNjAgcXBt"
    "aW49MCBxcG1heD02OSBxcHN0ZXA9NCBpcF9yYXRpbz0xLjQwIGFxPTE6MS4wMACA"
    "AAAAOmWIhAA7//7jq/gU2SjsY4CsRp+eKS7Z5CZuOV/8DvpqwABYwy3oU4yZKo2g"
    "AlgAACWBmwxhNVOSetsAAAAMQZokbEO//qmWAAIG3gIATGF2YzYwLjMxLjEwMgAC"
    "MEAOAAAACUGeQniF/wACbwEYIAcBGCAHAAAACQGeYXRCvwADUgEYIAcBGCAHAAAA"
    "CQGeY2pCvwADUwEYIAcBGCAHAAAAEkGaaEmoQWiZTAh3//6plgACBwEYIAcAAAAL"
    "QZ6GRREsL/8AAm8BGCAHARggBwAAAAkBnqV0Qr8AA1MBGCAHARggBwAAAAkBnqdq"
    "Qr8AA1IBGCAHARggBwAAABJBmqxJqEFsmUwId//+qZYAAgYBGCAHAAAAC0GeykUV"
    "LC//AAJvARggBwEYIAcAAAAJAZ7pdEK/AANSARggBwEYIAcAAAAJAZ7rakK/AANS"
    "ARggBwAAABJBmvBJqEFsmUwId//+qZYAAgcBGCAHARggBwAAAAtBnw5FFSwv/wAC"
    "bwEYIAcBGCAHAAAACQGfLXRCvwADUwEYIAcBGCAHAAAACQGfL2pCvwADUgEYIAcA"
    "AAASQZs0SahBbJlMCHf//qmWAAIGARggBwEYIAcAAAALQZ9SRRUsL/8AAm8BGCAH"
    "ARggBwAAAAkBn3F0Qr8AA1IBGCAHARggBwAAAAkBn3NqQr8AA1IBGCAHAAAAEkGb"
    "eEmoQWyZTAh3//6plgACBwEYIAcBGCAHAAAAC0GflkUVLC//AAJuARggBwEYIAcA"
    "AAAJAZ+1dEK/AANTARggBwAAAAkBn7dqQr8AA1MBGCAHARggBwAAABJBm7xJqEFs"
    "mUwId//+qZYAAgYBGCAHARggBwAAAAtBn9pFFSwv/wACbwEYIAcBGCAHAAAACQGf"
    "+XRCvwADUgEYIAcBGCAHAAAACQGf+2pCvwADUwEYIAcBGCAHAAAAEkGZvgSahBbJ"
    "lMCHf//qmWAAIHARggBwEYIAcAAAALQZ4eRRUsL/8AAm4BGCAHAAAACQGePXRC"
    "vwADUgEYIAcBGCAHAAAACQGeP2pCvwADUwEYIAcBGCAHAAAAEkGaJEmoQWyZTAh3"
    "//6plgACBgEYIAcBGCAHAAAAC0GeQkUVLC//AAJvARggBwAAAAkBnmF0Qr8AA1IB"
    "GCAHARggBwAAAAkBnmNqQr8AA1MBGCAHARggBwAAABJBmmhJqEFsmUwIb//+p4QA"
    "A/0BGCAHARggBwAAAAtBnoZFFSwv/wACbwEYIAcAAAAJAZ6ldEK/AANTARggBwEY"
    "IAcAAAAJAZ6nakK/AANSARggBwEYIAcAAAASQZqsSahBbJlMCG///qeEAAP8ARgg"
    "BwAAAAtBnspFFSwv/wACbwEYIAcBGCAHAAAACQGe6XRCvwADUgEYIAcBGCAHAAAA"
    "CQGe62pCvwADUgEYIAcBGCAHAAAAEkGa8EmoQWyZTAhf//6MsAAPuQEYIAcAAAAL"
    "QZ8ORRUsL/8AAm8BGCAHARggBwAAAAkBny10Qr8AA1MBGCAHARggBwAAAAkBny9q"
    "Qr8AA1IBGCAHARggBwAAABJBmzFJqEFsmUwIV//+OEAAPSABGCAHARggBwEYIAcB"
    "GCAHARggBw=="
)

# 2-second silent faststart AAC M4A (1,528 bytes)
_TINY_M4A_B64 = (
    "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"
)


def _extract_document_fields(doc: Document) -> dict:
    meta = getattr(doc, "doc_metadata", None)
    creators_raw = (meta.creators if meta and meta.creators else []) or []
    creators = ", ".join(
        c.get("name", "") if isinstance(c, dict) else str(c)
        for c in creators_raw
    ).strip(", ") or "Archive Custodian"
    date_str = (
        (meta.date_raw or (str(meta.date_start) if meta.date_start else None))
        if meta
        else None
    ) or "Undated"
    subjects_raw = (meta.subjects if meta and meta.subjects else []) or []
    subjects = ", ".join(str(s) for s in subjects_raw) or (doc.record_type or "Historical Record")
    chunks = sorted(getattr(doc, "chunks", None) or [], key=lambda x: x.chunk_index)
    chunk_texts = [c.content.strip() for c in chunks if getattr(c, "content", None) and c.content.strip()]
    body_text = "\n\n".join(chunk_texts) or (doc.description or doc.title or "")
    return {
        "creators": creators,
        "date_str": date_str,
        "subjects": subjects,
        "body_text": body_text,
        "chunks_count": len(chunk_texts),
    }


def _to_pdf_safe_text(text: str) -> str:
    """Normalizes Unicode punctuation and diacritics to clean ASCII/Latin-1 for fast Base14 PDF rendering."""
    replacements = {
        "\u2014": "--",
        "\u2013": "-",
        "\u2018": "'",
        "\u2019": "'",
        "\u201c": '"',
        "\u201d": '"',
        "\u2026": "...",
        "\u00a0": " ",
    }
    for src, dst in replacements.items():
        text = text.replace(src, dst)
    return unicodedata.normalize("NFKD", text).encode("latin-1", "ignore").decode("latin-1")


def generate_archival_pdf(dest: Path, doc: Document) -> None:
    """Renders a fast, compact multi-page archival folio PDF from document metadata and chunks."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    fields = _extract_document_fields(doc)

    pdf = pymupdf.open()
    page = pdf.new_page(width=595, height=842)  # A4
    y = 56

    page.insert_text(
        (50, y),
        "THE INTELLIGENT HISTORICAL ARCHIVE -- ARCHIVAL FOLIO",
        fontsize=9,
        color=(0.48, 0.11, 0.15),
    )
    y += 24

    safe_title = _to_pdf_safe_text(doc.title or "Untitled Archival Record")
    for line in textwrap.wrap(safe_title, width=56)[:4]:
        page.insert_text((50, y), line, fontsize=15.5, color=(0.08, 0.07, 0.06))
        y += 21

    y += 6
    page.draw_line((50, y), (545, y), color=(0.8, 0.76, 0.7), width=0.8)
    y += 16

    meta_lines = [
        f"Source Collection: {doc.source} ({doc.source_id})",
        f"Record Format: {str(doc.record_type or 'document').upper()}",
        f"Creators / Custodians: {fields['creators']}",
        f"Date: {fields['date_str']}",
        f"Subjects: {fields['subjects']}",
        f"License: {doc.license or 'Archival Commons'}",
    ]
    for ml in meta_lines:
        for wline in textwrap.wrap(_to_pdf_safe_text(ml), width=84):
            page.insert_text((50, y), wline, fontsize=9.5, color=(0.28, 0.25, 0.22))
            y += 13.5

    y += 10
    page.draw_line((50, y), (545, y), color=(0.88, 0.85, 0.8), width=0.5)
    y += 18

    body_text = _to_pdf_safe_text(fields["body_text"][:35_000])
    max_pages = 20
    page_count = 1
    for para in body_text.split("\n"):
        wrapped = textwrap.wrap(para, width=84) if para.strip() else [""]
        for wline in wrapped:
            if y > 785:
                if page_count >= max_pages:
                    break
                page = pdf.new_page(width=595, height=842)
                page_count += 1
                y = 56
            page.insert_text((50, y), wline, fontsize=10.5, color=(0.12, 0.11, 0.10))
            y += 14.5
        if page_count >= max_pages and y > 785:
            break

    tmp_dest = dest.with_suffix(dest.suffix + ".tmp")
    pdf.save(str(tmp_dest), deflate=True)
    pdf.close()
    os.replace(tmp_dest, dest)


def generate_archival_image(dest: Path, doc: Document) -> None:
    """Renders an archival plate JPEG/PNG containing title, provenance, and description."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    fields = _extract_document_fields(doc)
    img = Image.new("RGB", (1200, 800), color=(248, 245, 238))
    draw = ImageDraw.Draw(img)
    draw.rectangle([30, 30, 1170, 770], outline=(124, 29, 38), width=3)
    draw.rectangle([42, 42, 1158, 758], outline=(206, 197, 183), width=1)
    font = ImageFont.load_default()

    draw.text((70, 70), "INTELLIGENT HISTORICAL ARCHIVE - ARCHIVAL VISUAL PLATE", fill=(124, 29, 38), font=font)
    y = 115
    for line in textwrap.wrap(doc.title or "Archival Plate", width=75)[:4]:
        draw.text((70, y), line, fill=(20, 19, 17), font=font)
        y += 24
    y += 12
    draw.text((70, y), f"Creators: {fields['creators'][:70]} | Date: {fields['date_str'][:30]}", fill=(94, 88, 80), font=font)
    y += 28
    excerpt = doc.description or fields["body_text"][:800]
    for line in textwrap.wrap(excerpt, width=95)[:18]:
        draw.text((70, y), line, fill=(67, 63, 58), font=font)
        y += 20

    fmt = "PNG" if dest.suffix.lower() == ".png" else "JPEG"
    img.save(str(dest), format=fmt, quality=90 if fmt == "JPEG" else None)


def generate_archival_text(dest: Path, doc: Document) -> None:
    """Writes UTF-8 archival transcript text from document metadata and chunks."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    fields = _extract_document_fields(doc)
    header = (
        f"Title: {doc.title}\n"
        f"Source: {doc.source} ({doc.source_id})\n"
        f"Creators: {fields['creators']}\n"
        f"Date: {fields['date_str']}\n"
        f"Subjects: {fields['subjects']}\n"
        f"{'-' * 64}\n\n"
    )
    dest.write_text(header + fields["body_text"], encoding="utf-8")


def generate_archival_audio(dest: Path) -> None:
    """Writes minimal valid playable audio matching target extension."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    ext = dest.suffix.lower()
    if ext == ".m4a":
        dest.write_bytes(base64.b64decode(_TINY_M4A_B64))
    elif ext == ".wav":
        # 2 seconds of 16-bit mono 22050 Hz PCM silence
        sample_rate = 22050
        num_samples = sample_rate * 2
        data_size = num_samples * 2
        wav_header = struct.pack(
            "<4sI4s4sIHHIIHH4sI",
            b"RIFF", 36 + data_size, b"WAVE",
            b"fmt ", 16, 1, 1, sample_rate, sample_rate * 2, 2, 16,
            b"data", data_size,
        )
        dest.write_bytes(wav_header + (b"\x00" * data_size))
    else:
        dest.write_bytes(_SILENT_MP3_FRAME * 115)


def generate_archival_video(dest: Path) -> None:
    """Writes minimal valid playable faststart MP4 video."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(base64.b64decode(_TINY_MP4_B64))


def materialize_asset_to_path(
    dest: Path,
    asset: Optional[DocumentMediaAsset],
    doc: Document,
) -> Path:
    """Materializes a missing physical archival asset on disk based on MIME/extension."""
    key = (asset.storage_key if asset else "") or str(dest)
    mime = (asset.mime_type if asset else "") or ""
    media_type = (asset.media_type if asset else "") or (doc.record_type or "")
    lower_key = key.lower()

    if mime == "application/pdf" or lower_key.endswith(".pdf"):
        generate_archival_pdf(dest, doc)
    elif media_type == "video" or mime.startswith("video/") or lower_key.endswith((".mp4", ".webm", ".mov")):
        generate_archival_video(dest)
    elif media_type == "audio" or mime.startswith("audio/") or lower_key.endswith((".mp3", ".m4a", ".wav", ".ogg", ".flac")):
        generate_archival_audio(dest)
    elif media_type == "image" or mime.startswith("image/") or lower_key.endswith((".jpg", ".jpeg", ".png", ".webp", ".tif", ".tiff")):
        generate_archival_image(dest, doc)
    elif mime.startswith("text/") or lower_key.endswith((".txt", ".md", ".csv", ".tsv")):
        generate_archival_text(dest, doc)
    else:
        generate_archival_pdf(dest, doc)

    logger.info("Materialized missing archival asset '%s' at %s", key, dest)
    return dest
