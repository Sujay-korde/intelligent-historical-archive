import hashlib
import os
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple, Union
import uuid

from ingestion.canonical.normalizer import CanonicalMetadataNormalizer
from ingestion.models.canonical import CanonicalArchiveRecord, MediaAsset


class BagItValidationError(Exception):
    pass


class BagItAdapter:
    """
    Ingestion adapter for RFC 8493 BagIt packages.
    Treats BagIt as a standardized transfer format:
    - Parses bagit.txt and bag-info.txt
    - Verifies checksum manifests (SHA-256, SHA-512, MD5)
    - Extracts payload records into CanonicalArchiveRecord models
    - Enforces tenant ownership and strict access defaults (RESTRICTED).
    """

    SUPPORTED_ALGORITHMS = ["sha256", "sha512", "md5"]

    @classmethod
    def parse_key_value_file(cls, file_path: Path) -> Dict[str, str]:
        """Parses BagIt tag files (RFC 8493 style line unfolding)."""
        data: Dict[str, str] = {}
        if not file_path.exists():
            return data

        current_key = None
        current_val: List[str] = []

        with open(file_path, "r", encoding="utf-8", errors="replace") as f:
            for line in f:
                stripped = line.rstrip("\r\n")
                if not stripped:
                    continue
                # Line continuation (starts with space or tab)
                if stripped.startswith((" ", "\t")) and current_key:
                    current_val.append(stripped.strip())
                elif ":" in stripped:
                    if current_key:
                        data[current_key] = " ".join(current_val).strip()
                    key, val = stripped.split(":", 1)
                    current_key = key.strip()
                    current_val = [val.strip()]

        if current_key:
            data[current_key] = " ".join(current_val).strip()

        return data

    @classmethod
    def verify_and_parse(
        cls,
        bag_dir: Path,
        institution_id: Optional[Union[uuid.UUID, str]] = None,
        batch_id: Optional[Union[uuid.UUID, str]] = None,
    ) -> Tuple[List[CanonicalArchiveRecord], List[str]]:
        """
        Validates BagIt directory structure and manifest checksums.
        Returns:
            Tuple of (List of CanonicalArchiveRecord, List of validation errors).
        """
        errors: List[str] = []
        records: List[CanonicalArchiveRecord] = []

        bagit_txt = bag_dir / "bagit.txt"
        if not bagit_txt.exists():
            errors.append("Invalid BagIt package: missing 'bagit.txt'.")
            return records, errors

        bagit_info = cls.parse_key_value_file(bagit_txt)
        version = bagit_info.get("BagIt-Version", "1.0")

        # Parse bag-info.txt
        bag_info = cls.parse_key_value_file(bag_dir / "bag-info.txt")

        # Find manifest file (manifest-sha256.txt preferred)
        manifest_path = None
        algo = "sha256"
        for candidate_algo in cls.SUPPORTED_ALGORITHMS:
            candidate_path = bag_dir / f"manifest-{candidate_algo}.txt"
            if candidate_path.exists():
                manifest_path = candidate_path
                algo = candidate_algo
                break

        if not manifest_path:
            errors.append("Invalid BagIt package: no recognized manifest file (e.g. manifest-sha256.txt).")
            return records, errors

        # Verify payload files against manifest
        payload_files: Dict[str, str] = {}
        with open(manifest_path, "r", encoding="utf-8", errors="replace") as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith("#"):
                    continue
                parts = line.split(maxsplit=1)
                if len(parts) == 2:
                    expected_hash, rel_path = parts[0].strip(), parts[1].strip()
                    # Normalize relative path
                    rel_path = rel_path.replace("\\", "/").lstrip("./")
                    payload_files[rel_path] = expected_hash

        data_dir = bag_dir / "data"
        if not data_dir.exists() or not data_dir.is_dir():
            errors.append("Invalid BagIt package: missing 'data/' directory.")
            return records, errors

        # Check each file in manifest
        for rel_path, expected_hash in payload_files.items():
            full_path = bag_dir / rel_path
            if not full_path.exists():
                errors.append(f"Payload file missing: '{rel_path}' listed in manifest was not found.")
                continue

            # Verify checksum
            h = hashlib.new(algo)
            with open(full_path, "rb") as f:
                while chunk := f.read(64 * 1024):
                    h.update(chunk)
            actual_hash = h.hexdigest()

            if actual_hash.lower() != expected_hash.lower():
                errors.append(
                    f"Checksum mismatch for '{rel_path}': expected {expected_hash}, calculated {actual_hash}."
                )

        if errors:
            return records, errors

        # Construct records from payload files
        # Check if there is an embedded metadata.json or records.json
        embedded_meta_file = data_dir / "metadata.json"
        embedded_records_map: Dict[str, Any] = {}
        if embedded_meta_file.exists():
            import json
            try:
                with open(embedded_meta_file, "r", encoding="utf-8") as f:
                    meta_content = json.load(f)
                    if isinstance(meta_content, list):
                        for item in meta_content:
                            if "filename" in item:
                                embedded_records_map[item["filename"]] = item
                    elif isinstance(meta_content, dict):
                        embedded_records_map = meta_content
            except Exception as e:
                errors.append(f"Failed to parse embedded metadata.json: {str(e)}")

        # Build canonical records for files in data/
        for rel_path, checksum in payload_files.items():
            if rel_path.endswith("metadata.json"):
                continue  # skip the metadata file itself as a payload record

            file_path = bag_dir / rel_path
            file_name = file_path.name
            file_size = file_path.stat().st_size if file_path.exists() else 0

            # Derive media type
            ext = file_path.suffix.lower()
            if ext in [".pdf", ".doc", ".docx", ".txt", ".odt"]:
                media_type = "document"
                mime_type = "application/pdf" if ext == ".pdf" else "text/plain"
            elif ext in [".jpg", ".jpeg", ".png", ".tif", ".tiff", ".webp"]:
                media_type = "image"
                mime_type = f"image/{ext.lstrip('.')}"
            elif ext in [".mp3", ".wav", ".flac", ".ogg", ".m4a"]:
                media_type = "audio"
                mime_type = f"audio/{ext.lstrip('.')}"
            elif ext in [".mp4", ".mov", ".mkv", ".webm"]:
                media_type = "video"
                mime_type = f"video/{ext.lstrip('.')}"
            else:
                media_type = "document"
                mime_type = "application/octet-stream"

            # Merge bag-info and embedded metadata
            custom_meta = embedded_records_map.get(file_name, {})
            source_id = custom_meta.get("source_id") or f"bagit-{uuid.uuid4().hex[:12]}"
            title = custom_meta.get("title") or bag_info.get("External-Description") or file_path.stem.replace("_", " ").title()

            raw_dict = {
                "source": "bagit_deposit",
                "source_id": source_id,
                "title": title,
                "description": custom_meta.get("description") or bag_info.get("Internal-Sender-Description"),
                "creator": custom_meta.get("creator") or bag_info.get("Source-Organization"),
                "date": custom_meta.get("date"),
                "record_type": custom_meta.get("record_type", media_type),
                "media_type": media_type,
                "mime_type": mime_type,
                "subjects": custom_meta.get("subjects", []),
                "cultural_tradition": custom_meta.get("cultural_tradition"),
                "artistic_medium": custom_meta.get("artistic_medium"),
                "geographical_region": custom_meta.get("geographical_region"),
                "access_level": custom_meta.get("access_level", "RESTRICTED"),
                "license": custom_meta.get("license", "RESTRICTED_RIGHTS_RESERVED"),
                "rights_statement": custom_meta.get("rights_statement"),
                "verification_status": custom_meta.get("verification_status", "UNVERIFIED"),
                "checksum_sha256": checksum if algo == "sha256" else None,
                "file_size_bytes": file_size,
                "storage_key": str(file_path.resolve()),  # staged local path
            }

            canonical = CanonicalMetadataNormalizer.normalize_record(
                raw_dict,
                default_institution_id=institution_id,
                default_batch_id=batch_id,
            )
            records.append(canonical)

        return records, errors
