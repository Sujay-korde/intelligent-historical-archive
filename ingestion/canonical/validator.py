import re
from typing import Any, Dict, List, Optional, Tuple


VALID_RECORD_TYPES = {
    "document",
    "manuscript",
    "book",
    "map",
    "photograph",
    "audio",
    "video",
    "newspaper",
    "report",
}

VALID_ACCESS_LEVELS = {"PUBLIC", "RESTRICTED", "CONFIDENTIAL", "EMBARGOED"}
VALID_VERIFICATION_STATUSES = {"UNVERIFIED", "VERIFIED", "DISPUTED", "RESTRICTED"}


class MetadataValidationError(Exception):
    def __init__(self, errors: List[str]):
        self.errors = errors
        super().__init__(f"Metadata validation failed: {'; '.join(errors)}")


class CanonicalMetadataValidator:
    """
    Strict validation gate for historical archive records.
    Ensures data integrity, date correctness, and governance compliance
    BEFORE records are committed to the persistence layer.
    """

    @classmethod
    def validate_raw_manifest_entry(cls, data: Dict[str, Any]) -> List[str]:
        errors: List[str] = []

        # 1. Title validation
        title = data.get("title")
        if not title or not isinstance(title, str) or len(title.strip()) < 3:
            errors.append("Field 'title' is required and must be at least 3 characters.")

        # 2. Source ID validation
        source_id = data.get("source_id")
        if not source_id or not str(source_id).strip():
            errors.append("Field 'source_id' is required.")

        # 3. Record type validation
        rec_type = data.get("record_type", "document")
        if rec_type and str(rec_type).lower() not in VALID_RECORD_TYPES:
            errors.append(
                f"Field 'record_type' '{rec_type}' is invalid. Allowed: {sorted(list(VALID_RECORD_TYPES))}."
            )

        # 4. Access level governance validation
        # Rule: Never default unknown rights or access classifications to public.
        access_level = data.get("access_level")
        if access_level and str(access_level).upper() not in VALID_ACCESS_LEVELS:
            errors.append(
                f"Field 'access_level' '{access_level}' is invalid. Allowed: {sorted(list(VALID_ACCESS_LEVELS))}."
            )

        # 5. Verification status
        verif = data.get("verification_status")
        if verif and str(verif).upper() not in VALID_VERIFICATION_STATUSES:
            errors.append(
                f"Field 'verification_status' '{verif}' is invalid. Allowed: {sorted(list(VALID_VERIFICATION_STATUSES))}."
            )

        # 6. Checksum format validation (if provided)
        sha256 = data.get("checksum_sha256")
        if sha256 and not re.match(r"^[a-fA-F0-9]{64}$", str(sha256).strip()):
            errors.append("Field 'checksum_sha256' must be a valid 64-character hexadecimal SHA-256 string.")

        # 7. Date string validation
        date_start = data.get("date_start")
        if date_start:
            if not cls._is_valid_historical_date(str(date_start)):
                errors.append(f"Field 'date_start' '{date_start}' is not a valid historical date (YYYY, YYYY-MM, or YYYY-MM-DD).")

        date_end = data.get("date_end")
        if date_end:
            if not cls._is_valid_historical_date(str(date_end)):
                errors.append(f"Field 'date_end' '{date_end}' is not a valid historical date (YYYY, YYYY-MM, or YYYY-MM-DD).")

        return errors

    @staticmethod
    def _is_valid_historical_date(val: str) -> bool:
        v = val.strip()
        # YYYY
        if re.match(r"^-?\d{1,4}$", v):
            return True
        # YYYY-MM
        if re.match(r"^\d{1,4}-(0[1-9]|1[0-2])$", v):
            return True
        # YYYY-MM-DD
        if re.match(r"^\d{1,4}-(0[1-9]|1[0-2])-(0[1-9]|[12]\d|3[01])$", v):
            return True
        return False
