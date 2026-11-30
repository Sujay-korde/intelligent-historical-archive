from typing import Optional
from backend.app.core.config import settings as app_settings
from storage.base import StorageProvider
from storage.local_storage import LocalStorageProvider
from storage.s3_storage import S3StorageProvider


def get_storage_provider(settings=None) -> StorageProvider:
    """
    Returns configured StorageProvider based on application settings.
    Defaults to LocalStorageProvider in development.
    """
    cfg = settings or app_settings
    backend = getattr(cfg, "STORAGE_BACKEND", "local").lower()

    if backend == "s3":
        return S3StorageProvider(
            bucket_name=getattr(cfg, "S3_BUCKET_NAME", "historical-archive"),
            endpoint_url=getattr(cfg, "S3_ENDPOINT_URL", None),
            access_key_id=getattr(cfg, "AWS_ACCESS_KEY_ID", None),
            secret_access_key=getattr(cfg, "AWS_SECRET_ACCESS_KEY", None),
            region=getattr(cfg, "AWS_REGION", "us-east-1"),
        )
    return LocalStorageProvider(base_dir=getattr(cfg, "STORAGE_LOCAL_DIR", "./storage/data"))
