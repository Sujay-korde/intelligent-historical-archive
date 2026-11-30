import csv
import hashlib
import json
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple, Union
import uuid

from ingestion.canonical.normalizer import CanonicalMetadataNormalizer
from ingestion.canonical.validator import CanonicalMetadataValidator
from ingestion.models.canonical import CanonicalArchiveRecord


class ManifestBatchAdapter:
    """
    Ingestion adapter for institutional batch archives containing a manifest file
    (manifest.json, metadata.json, or manifest.csv) alongside media assets.
    Provides strict schema validation and partial-batch error isolation.
    """

    @classmethod
    def find_manifest_file(cls, directory: Path) -> Optional[Path]:
        """Locates candidate manifest files in the package directory."""
        candidates = [
            "manifest.json",
            "metadata.json",
            "records.json",
            "manifest.csv",
            "metadata.csv",
        ]
        for name in candidates:
            p = directory / name
            if p.exists() and p.is_file():
                return p
        return None

    @classmethod
    def parse_manifest_entries(cls, manifest_path: Path) -> List[Dict[str, Any]]:
        """Parses manifest file into a list of raw dictionaries."""
        entries: List[Dict[str, Any]] = []

        if manifest_path.suffix.lower() == ".json":
            with open(manifest_path, "r", encoding="utf-8", errors="replace") as f:
                content = json.load(f)
                if isinstance(content, list):
                    entries = content
                elif isinstance(content, dict):
                    if "records" in content and isinstance(content["records"], list):
                        entries = content["records"]
                    elif "items" in content and isinstance(content["items"], list):
                        entries = content["items"]
                    else:
                        entries = [content]
        elif manifest_path.suffix.lower() == ".csv":
            with open(manifest_path, "r", encoding="utf-8", errors="replace") as f:
                reader = csv.DictReader(f)
                for row in reader:
                    # Parse JSON fields if present in CSV columns
                    clean_row = {}
                    for k, v in row.items():
                        if not k:
                            continue
                        k_clean = k.strip()
                        v_clean = v.strip() if v else ""
                        if v_clean.startswith(("[", "{")) and v_clean.endswith(("]", "}")):
                            try:
                                clean_row[k_clean] = json.loads(v_clean)
                            except Exception:
                                clean_row[k_clean] = v_clean
                        else:
                            clean_row[k_clean] = v_clean
                    entries.append(clean_row)

        return entries

    @classmethod
    def process_package(
        cls,
        package_dir: Path,
        institution_id: Optional[Union[uuid.UUID, str]] = None,
        batch_id: Optional[Union[uuid.UUID, str]] = None,
    ) -> Tuple[List[CanonicalArchiveRecord], List[Dict[str, Any]]]:
        """
        Validates and processes a batch package directory.
        Returns:
            Tuple of:
            - valid_records: List of normalized CanonicalArchiveRecord ready for persistence
            - failed_records: List of dicts describing invalid entries and error reasons
        """
        valid_records: List[CanonicalArchiveRecord] = []
        failed_records: List[Dict[str, Any]] = []

        manifest_path = cls.find_manifest_file(package_dir)
        if not manifest_path:
            failed_records.append({
                "source_id": "package_level",
                "error": "No manifest file found in package root (expected manifest.json or manifest.csv).",
            })
            return valid_records, failed_records

        try:
            raw_entries = cls.parse_manifest_entries(manifest_path)
        except Exception as e:
            failed_records.append({
                "source_id": "manifest_parsing",
                "error": f"Failed to parse manifest: {str(e)}",
            })
            return valid_records, failed_records

        if not raw_entries:
            failed_records.append({
                "source_id": "manifest_empty",
                "error": "Manifest file contains no records.",
            })
            return valid_records, failed_records

        for idx, entry in enumerate(raw_entries):
            source_id = str(entry.get("source_id") or f"entry_{idx}")
            title = entry.get("title")

            # 1. Validate entry schema
            validation_errors = CanonicalMetadataValidator.validate_raw_manifest_entry(entry)
            if validation_errors:
                failed_records.append({
                    "source_id": source_id,
                    "title": title,
                    "index": idx,
                    "error_type": "VALIDATION_FAILED",
                    "errors": validation_errors,
                })
                continue

            # 2. Check physical file binding if filename is specified
            filename = entry.get("filename") or entry.get("file")
            file_path: Optional[Path] = None
            checksum = entry.get("checksum_sha256")
            file_size = 0

            if filename:
                candidate = package_dir / filename
                if not candidate.exists():
                    # Check in files/ or data/ subdirectory
                    for sub in ["files", "data", "media"]:
                        sub_cand = package_dir / sub / filename
                        if sub_cand.exists():
                            candidate = sub_cand
                            break

                if not candidate.exists() or not candidate.is_file():
                    failed_records.append({
                        "source_id": source_id,
                        "title": title,
                        "index": idx,
                        "error_type": "FILE_NOT_FOUND",
                        "error": f"Referenced file '{filename}' was not found in package.",
                    })
                    continue

                file_path = candidate
                file_size = file_path.stat().st_size

                # Checksum verification if provided
                if checksum:
                    h = hashlib.sha256()
                    with open(file_path, "rb") as f:
                        while chunk := f.read(64 * 1024):
                            h.update(chunk)
                    actual_sha = h.hexdigest()
                    if actual_sha.lower() != checksum.lower():
                        failed_records.append({
                            "source_id": source_id,
                            "title": title,
                            "index": idx,
                            "error_type": "CHECKSUM_MISMATCH",
                            "error": f"Checksum mismatch for '{filename}': expected {checksum}, got {actual_sha}.",
                        })
                        continue

            # 3. Normalize record into CanonicalArchiveRecord
            entry_copy = dict(entry)
            if file_path:
                entry_copy["storage_key"] = str(file_path.resolve())
                entry_copy["file_size_bytes"] = file_size
                if not checksum:
                    h = hashlib.sha256()
                    with open(file_path, "rb") as f:
                        while chunk := f.read(64 * 1024):
                            h.update(chunk)
                    entry_copy["checksum_sha256"] = h.hexdigest()

            canonical = CanonicalMetadataNormalizer.normalize_record(
                entry_copy,
                default_institution_id=institution_id,
                default_batch_id=batch_id,
            )
            valid_records.append(canonical)

        return valid_records, failed_records
