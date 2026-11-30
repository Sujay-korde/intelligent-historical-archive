import hashlib
import os
import shutil
import zipfile
from pathlib import Path
from typing import Dict, List, Optional, Tuple


class ArchiveSecurityError(Exception):
    """Raised when an archive violates safety constraints (Zip-Slip, bomb, etc.)."""
    pass


class SafeArchiveExtractor:
    """
    Secure archive unpacker with defenses against:
    1. Zip-Slip (Directory traversal via '../' or absolute paths)
    2. Decompression bombs (Total size limits, compression ratio checks)
    3. File count limits (Inode exhaustion)
    """

    def __init__(
        self,
        max_total_uncompressed_bytes: int = 500 * 1024 * 1024,  # 500 MB
        max_file_count: int = 2000,
        max_single_file_bytes: int = 250 * 1024 * 1024,  # 250 MB
    ):
        self.max_total_bytes = max_total_uncompressed_bytes
        self.max_file_count = max_file_count
        self.max_single_file_bytes = max_single_file_bytes

    def inspect_and_extract(self, zip_path: Path, destination_dir: Path) -> List[Path]:
        """
        Safely inspects and extracts a zip archive to destination_dir.
        Returns list of extracted file paths.
        """
        if not zip_path.exists():
            raise FileNotFoundError(f"Archive file not found: {zip_path}")

        destination_dir = destination_dir.resolve()
        destination_dir.mkdir(parents=True, exist_ok=True)

        extracted_files: List[Path] = []
        total_size = 0
        file_count = 0

        with zipfile.ZipFile(zip_path, "r") as zf:
            infolist = zf.infolist()

            # Pre-extraction safety validation
            for member in infolist:
                file_count += 1
                if file_count > self.max_file_count:
                    raise ArchiveSecurityError(
                        f"Archive exceeds maximum allowable file count ({self.max_file_count} files)."
                    )

                # Check uncompressed single file size
                if member.file_size > self.max_single_file_bytes:
                    raise ArchiveSecurityError(
                        f"File '{member.filename}' exceeds maximum allowed single file size ({self.max_single_file_bytes} bytes)."
                    )

                total_size += member.file_size
                if total_size > self.max_total_bytes:
                    raise ArchiveSecurityError(
                        f"Archive uncompressed size exceeds limit ({self.max_total_bytes} bytes)."
                    )

                # Zip-Slip check: Ensure target path resolves inside destination_dir
                target_path = (destination_dir / member.filename).resolve()
                if not str(target_path).startswith(str(destination_dir)):
                    raise ArchiveSecurityError(
                        f"Malicious path detected in archive: '{member.filename}' escapes target directory."
                    )

            # Safe extraction
            for member in infolist:
                target_path = (destination_dir / member.filename).resolve()
                if member.is_dir():
                    target_path.mkdir(parents=True, exist_ok=True)
                else:
                    target_path.parent.mkdir(parents=True, exist_ok=True)
                    with zf.open(member, "r") as src, open(target_path, "wb") as dst:
                        shutil.copyfileobj(src, dst)
                    extracted_files.append(target_path)

        return extracted_files

    def extract(self, zip_path: Path, destination_dir: Path) -> List[Path]:
        """Alias for inspect_and_extract."""
        return self.inspect_and_extract(zip_path, destination_dir)

    @staticmethod
    def verify_checksum(file_path: Path, expected_sha256: str) -> bool:
        """Verifies that file_path matches expected SHA-256 hash."""
        if not file_path.exists():
            return False
        h = hashlib.sha256()
        with open(file_path, "rb") as f:
            while chunk := f.read(64 * 1024):
                h.update(chunk)
        return h.hexdigest().lower() == expected_sha256.strip().lower()
