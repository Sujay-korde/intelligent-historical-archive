import re
import uuid
from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple, Union

from ingestion.models.canonical import (
    CanonicalArchiveRecord,
    CreatorItem,
    IngestionProvenance,
    MediaAsset,
    ProvenanceItem,
)


# Language lookup dictionary: lowercase variant -> (Standard Display Name, ISO 639-2 code)
LANGUAGE_MAP: Dict[str, Tuple[str, str]] = {
    "en": ("English", "eng"),
    "eng": ("English", "eng"),
    "english": ("English", "eng"),
    "sa": ("Sanskrit", "san"),
    "san": ("Sanskrit", "san"),
    "sanskrit": ("Sanskrit", "san"),
    "hi": ("Hindi", "hin"),
    "hin": ("Hindi", "hin"),
    "hindi": ("Hindi", "hin"),
    "ta": ("Tamil", "tam"),
    "tam": ("Tamil", "tam"),
    "tamil": ("Tamil", "tam"),
    "bn": ("Bengali", "ben"),
    "ben": ("Bengali", "ben"),
    "bengali": ("Bengali", "ben"),
    "ur": ("Urdu", "urd"),
    "urd": ("Urdu", "urd"),
    "urdu": ("Urdu", "urd"),
    "te": ("Telugu", "tel"),
    "tel": ("Telugu", "tel"),
    "telugu": ("Telugu", "tel"),
    "ml": ("Malayalam", "mal"),
    "mal": ("Malayalam", "mal"),
    "malayalam": ("Malayalam", "mal"),
    "kn": ("Kannada", "kan"),
    "kan": ("Kannada", "kan"),
    "kannada": ("Kannada", "kan"),
    "mr": ("Marathi", "mar"),
    "mar": ("Marathi", "mar"),
    "marathi": ("Marathi", "mar"),
    "gu": ("Gujarati", "guj"),
    "guj": ("Gujarati", "guj"),
    "gujarati": ("Gujarati", "guj"),
    "pa": ("Punjabi", "pan"),
    "pan": ("Punjabi", "pan"),
    "punjabi": ("Punjabi", "pan"),
    "ar": ("Arabic", "ara"),
    "ara": ("Arabic", "ara"),
    "arabic": ("Arabic", "ara"),
    "fa": ("Persian", "fas"),
    "fas": ("Persian", "fas"),
    "per": ("Persian", "fas"),
    "persian": ("Persian", "fas"),
    "fr": ("French", "fra"),
    "fra": ("French", "fra"),
    "fre": ("French", "fra"),
    "french": ("French", "fra"),
    "de": ("German", "deu"),
    "deu": ("German", "deu"),
    "ger": ("German", "deu"),
    "german": ("German", "deu"),
    "la": ("Latin", "lat"),
    "lat": ("Latin", "lat"),
    "latin": ("Latin", "lat"),
    "zh": ("Chinese", "zho"),
    "zho": ("Chinese", "zho"),
    "chinese": ("Chinese", "zho"),
    "ja": ("Japanese", "jpn"),
    "jpn": ("Japanese", "jpn"),
    "japanese": ("Japanese", "jpn"),
}

MONTH_MAP = {
    "jan": "01", "january": "01",
    "feb": "02", "february": "02",
    "mar": "03", "march": "03",
    "apr": "04", "april": "04",
    "may": "05",
    "jun": "06", "june": "06",
    "jul": "07", "july": "07",
    "aug": "08", "august": "08",
    "sep": "09", "september": "09",
    "oct": "10", "october": "10",
    "nov": "11", "november": "11",
    "dec": "12", "december": "12",
}

DEFAULT_ACCESS_LEVEL = "RESTRICTED"
DEFAULT_LICENSE = "RESTRICTED_RIGHTS_RESERVED"
DEFAULT_VERIFICATION_STATUS = "UNVERIFIED"


class CanonicalMetadataNormalizer:
    """
    Normalizes heterogeneous source metadata into the canonical archival model.
    Enforces governance rules:
    - Never default unknown rights or access classifications to public.
    - Preserves provenance and raw metadata.
    - Standardizes dates, creators, languages, and subjects.
    """

    @classmethod
    def normalize_date(cls, raw_date: Optional[str]) -> Tuple[Optional[str], Optional[str], Optional[str], bool]:
        """
        Parses raw date representations into (display_date, date_start, date_end, is_circa).
        Supports:
        - ISO: '1947', '1947-08', '1947-08-15'
        - Ranges: '1850-1860', '1880/1885', '1914 to 1918'
        - Circa: 'c. 1920', 'circa 1850', 'ca. 1900'
        - Centuries: '19th century', '18th c.'
        - Textual months: 'August 15, 1947', '15 August 1947'
        - BCE: '300 BCE', 'c. 500 BC'
        """
        if not raw_date or not str(raw_date).strip():
            return None, None, None, False

        text = str(raw_date).strip()
        is_circa = False

        # Check for circa markers
        circa_match = re.search(r"\b(c\.|ca\.|circa|approx\.?|around)\b", text, re.IGNORECASE)
        if circa_match:
            is_circa = True
            text = re.sub(r"\b(c\.|ca\.|circa|approx\.?|around)\b", "", text, flags=re.IGNORECASE).strip()

        # Check for BCE / BC
        bce_match = re.search(r"(\d+)\s*(bce|bc)\b", text, re.IGNORECASE)
        if bce_match:
            year = bce_match.group(1)
            bce_year = f"-{year.zfill(4)}"
            return f"{year} BCE" if not is_circa else f"c. {year} BCE", bce_year, bce_year, is_circa

        # Check for century (e.g., '19th century', '19th c.')
        century_match = re.search(r"(\d{1,2})(?:st|nd|rd|th)?\s*(?:century|c\.)", text, re.IGNORECASE)
        if century_match:
            cent = int(century_match.group(1))
            start_year = f"{(cent - 1) * 100 + 1:04d}"
            end_year = f"{cent * 100:04d}"
            display = f"{cent}th Century"
            if is_circa:
                display = f"c. {display}"
            return display, start_year, end_year, is_circa

        # Check for date ranges (e.g. '1850-1860', '1880 - 1885', '1914/1918', '1920 to 1925')
        range_match = re.search(r"(\d{4})\s*(?:-|–|—|/|\bto\b)\s*(\d{4})", text, re.IGNORECASE)
        if range_match:
            y1, y2 = range_match.group(1), range_match.group(2)
            display = f"{y1}–{y2}"
            if is_circa:
                display = f"c. {display}"
            return display, y1, y2, is_circa

        # Textual date with month: 'August 15, 1947' or '15 August 1947'
        text_date_match = re.search(
            r"([a-z]+)\s+(\d{1,2}),?\s+(\d{4})", text, re.IGNORECASE
        ) or re.search(
            r"(\d{1,2})\s+([a-z]+),?\s+(\d{4})", text, re.IGNORECASE
        )
        if text_date_match:
            g1, g2, g3 = text_date_match.groups()
            if g1.isalpha():
                month_str, day_str, year_str = g1.lower(), g2.zfill(2), g3
            else:
                day_str, month_str, year_str = g1.zfill(2), g2.lower(), g3
            if month_str in MONTH_MAP:
                iso_date = f"{year_str}-{MONTH_MAP[month_str]}-{day_str}"
                return (f"c. {iso_date}" if is_circa else iso_date), iso_date, iso_date, is_circa

        # Year-month: '1947-08' or '1947/08'
        ym_match = re.search(r"(\d{4})[-/](0[1-9]|1[0-2])", text)
        if ym_match:
            iso_ym = f"{ym_match.group(1)}-{ym_match.group(2)}"
            return (f"c. {iso_ym}" if is_circa else iso_ym), iso_ym, iso_ym, is_circa

        # Full ISO date: '1947-08-15'
        iso_match = re.search(r"(\d{4})-(0[1-9]|1[0-2])-(0[1-9]|[12]\d|3[01])", text)
        if iso_match:
            iso_full = iso_match.group(0)
            return (f"c. {iso_full}" if is_circa else iso_full), iso_full, iso_full, is_circa

        # Simple 4-digit year: '1947'
        year_match = re.search(r"\b(\d{4})\b", text)
        if year_match:
            y = year_match.group(1)
            return (f"c. {y}" if is_circa else y), y, y, is_circa

        # Fallback to cleaned raw string
        return (f"c. {text}" if is_circa else text), None, None, is_circa

    @classmethod
    def normalize_creators(
        cls,
        creators_input: Any,
        primary_creator: Optional[str] = None,
    ) -> Tuple[Optional[str], List[CreatorItem]]:
        """
        Normalizes various creator inputs into a primary creator name and structured CreatorItem list.
        Handles:
        - Semicolon/comma separated author strings: 'Tagore, Rabindranath; Bose, Jagadish Chandra'
        - Lists of strings
        - Lists of dicts: [{'name': '...', 'role': '...'}]
        """
        items: List[CreatorItem] = []

        if isinstance(creators_input, list):
            for entry in creators_input:
                if isinstance(entry, dict):
                    name = str(entry.get("name", "")).strip()
                    role = str(entry.get("role", "creator")).strip()
                    auth_id = entry.get("authority_id")
                    if name:
                        items.append(CreatorItem(name=name, role=role, authority_id=auth_id))
                elif isinstance(entry, str) and entry.strip():
                    items.append(CreatorItem(name=entry.strip(), role="creator"))
        elif isinstance(creators_input, str) and creators_input.strip():
            parts = [p.strip() for p in re.split(r"[;\n]", creators_input) if p.strip()]
            for p in parts:
                items.append(CreatorItem(name=p, role="creator"))

        # Primary creator resolution
        resolved_primary = primary_creator.strip() if primary_creator and primary_creator.strip() else None
        if not resolved_primary and items:
            resolved_primary = items[0].name
        elif resolved_primary and not items:
            items.append(CreatorItem(name=resolved_primary, role="creator"))

        return resolved_primary, items

    @classmethod
    def normalize_language(cls, lang_input: Optional[str]) -> Tuple[str, str]:
        """
        Normalizes language code or name to canonical display name and ISO 639-2 code.
        Defaults to ('English', 'eng') if unknown or omitted.
        """
        if not lang_input or not str(lang_input).strip():
            return "English", "eng"

        clean = str(lang_input).strip().lower()
        if clean in LANGUAGE_MAP:
            return LANGUAGE_MAP[clean]

        # Return capitalized name as fallback with 'und' (undetermined)
        return clean.capitalize(), "und"

    @classmethod
    def normalize_subjects(cls, subjects_input: Any) -> List[str]:
        """
        Normalizes subjects/topics from strings, lists, or delimited strings.
        Preserves order while eliminating duplicates.
        """
        if not subjects_input:
            return []

        raw_list: List[str] = []
        if isinstance(subjects_input, list):
            for item in subjects_input:
                if isinstance(item, str) and item.strip():
                    raw_list.extend([s.strip() for s in re.split(r"[;\n|]", item) if s.strip()])
        elif isinstance(subjects_input, str) and subjects_input.strip():
            raw_list.extend([s.strip() for s in re.split(r"[;\n|]", subjects_input) if s.strip()])

        # Deduplicate preserving order
        seen = set()
        cleaned: List[str] = []
        for s in raw_list:
            norm_key = s.lower()
            if norm_key not in seen:
                seen.add(norm_key)
                cleaned.append(s)

        return cleaned

    @classmethod
    def normalize_rights(
        cls,
        access_level: Optional[str] = None,
        license_code: Optional[str] = None,
        rights_statement: Optional[str] = None,
        verification_status: Optional[str] = None,
    ) -> Dict[str, str]:
        """
        Enforces archival governance rules:
        NEVER default unknown rights or access classifications to public.
        """
        valid_access = {"PUBLIC", "RESTRICTED", "CONFIDENTIAL", "EMBARGOED"}
        valid_verification = {"UNVERIFIED", "VERIFIED", "DISPUTED", "RESTRICTED"}

        acc = (access_level or "").strip().upper()
        if acc not in valid_access:
            acc = DEFAULT_ACCESS_LEVEL

        lic = (license_code or "").strip()
        if not lic:
            lic = DEFAULT_LICENSE

        ver = (verification_status or "").strip().upper()
        if ver not in valid_verification:
            ver = DEFAULT_VERIFICATION_STATUS

        stmt = rights_statement.strip() if rights_statement and str(rights_statement).strip() else None

        return {
            "access_level": acc,
            "license": lic,
            "rights_statement": stmt or ("All rights reserved. Access restricted pending archival review." if acc == "RESTRICTED" else "Open archival record."),
            "verification_status": ver,
        }

    @classmethod
    def normalize_record(
        cls,
        raw_data: Dict[str, Any],
        default_institution_id: Optional[Union[uuid.UUID, str]] = None,
        default_batch_id: Optional[Union[uuid.UUID, str]] = None,
    ) -> CanonicalArchiveRecord:
        """
        Takes raw/heterogeneous dictionary metadata and maps it to a CanonicalArchiveRecord.
        Preserves original raw data and attaches provenance.
        """
        # 1. Dates
        date_raw = raw_data.get("date") or raw_data.get("date_raw")
        display_date, date_start, date_end, is_circa = cls.normalize_date(date_raw)

        # 2. Creators
        creator_field = raw_data.get("creator") or raw_data.get("author") or raw_data.get("artist")
        creators_field = raw_data.get("creators") or raw_data.get("contributors")
        primary_creator, creators_list = cls.normalize_creators(creators_field, primary_creator=creator_field)

        # 3. Language
        lang_display, _ = cls.normalize_language(raw_data.get("language"))

        # 4. Subjects
        subjects = cls.normalize_subjects(raw_data.get("subjects") or raw_data.get("tags") or raw_data.get("topics"))

        # 5. Rights & Governance (Strictly defaulting to RESTRICTED / UNVERIFIED)
        rights_norm = cls.normalize_rights(
            access_level=raw_data.get("access_level"),
            license_code=raw_data.get("license"),
            rights_statement=raw_data.get("rights_statement") or raw_data.get("rights"),
            verification_status=raw_data.get("verification_status"),
        )

        # 6. Provenance & External IDs
        source_name = str(raw_data.get("source") or "upload")
        source_id = str(raw_data.get("source_id") or uuid.uuid4())
        source_url = raw_data.get("source_url") or raw_data.get("media_url")

        external_ids: Dict[str, str] = dict(raw_data.get("external_ids") or {})
        for k in ["doi", "ark", "isbn", "call_number", "handle"]:
            if k in raw_data and raw_data[k]:
                external_ids[k.upper()] = str(raw_data[k])

        # Media assets
        media_assets: List[MediaAsset] = []
        if raw_data.get("media_assets") and isinstance(raw_data["media_assets"], list):
            for ma in raw_data["media_assets"]:
                if isinstance(ma, dict):
                    media_assets.append(MediaAsset(**ma))
                elif isinstance(ma, MediaAsset):
                    media_assets.append(ma)
        elif raw_data.get("media_url") or raw_data.get("storage_key"):
            media_assets.append(
                MediaAsset(
                    asset_id=f"{source_id}-primary",
                    asset_role="primary",
                    media_type=raw_data.get("media_type", "document"),
                    mime_type=raw_data.get("mime_type", "application/pdf"),
                    url=raw_data.get("media_url"),
                    storage_key=raw_data.get("storage_key"),
                    file_size_bytes=raw_data.get("file_size_bytes"),
                    checksum_sha256=raw_data.get("checksum_sha256"),
                )
            )

        provenance = IngestionProvenance(
            imported_at=datetime.utcnow(),
            adapter_version=raw_data.get("adapter_version", "1.0.0"),
            original_source_id=source_id,
            original_source_url=source_url,
        )

        provenance_records = [
            ProvenanceItem(
                field="all",
                value="Normalized from ingestion payload",
                source=raw_data.get("provenance_source", "MANUAL_INGESTION"),
                confidence=1.0,
            )
        ]

        # Tenancy resolution
        inst_id = raw_data.get("institution_id") or default_institution_id
        batch_id = raw_data.get("batch_id") or default_batch_id

        return CanonicalArchiveRecord(
            id=raw_data.get("id") or uuid.uuid4(),
            institution_id=inst_id,
            batch_id=batch_id,
            source=source_name,
            source_id=source_id,
            external_ids=external_ids,
            title=str(raw_data.get("title", "Untitled Archival Record")),
            description=raw_data.get("description"),
            creator=primary_creator,
            creators=creators_list,
            date=display_date,
            date_raw=str(date_raw) if date_raw else None,
            date_start=date_start,
            date_end=date_end,
            date_is_circa=is_circa,
            location=raw_data.get("location") or raw_data.get("geographical_region"),
            locations=[raw_data["location"]] if raw_data.get("location") else [],
            language=lang_display,
            record_type=raw_data.get("record_type", "document"),
            media_type=raw_data.get("media_type", "document"),
            media_url=raw_data.get("media_url"),
            media_assets=media_assets,
            subjects=subjects,
            cultural_tradition=raw_data.get("cultural_tradition"),
            artistic_medium=raw_data.get("artistic_medium"),
            geographical_region=raw_data.get("geographical_region"),
            access_level=rights_norm["access_level"],
            license=rights_norm["license"],
            rights_statement=rights_norm["rights_statement"],
            verification_status=rights_norm["verification_status"],
            embargo_until=raw_data.get("embargo_until"),
            rights=rights_norm["rights_statement"],
            source_url=source_url,
            raw_metadata=raw_data,
            provenance=provenance,
            provenance_records=provenance_records,
        )
