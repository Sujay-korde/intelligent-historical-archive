import asyncio
import logging
import time
from typing import Optional
import urllib.parse
from elasticsearch import AsyncElasticsearch

from backend.app.core.config import settings

logger = logging.getLogger(__name__)

_es_client: Optional[AsyncElasticsearch] = None
_last_health_check_time: float = 0.0
_cached_health_status: bool = False
_HEALTH_CHECK_TTL_SECONDS: float = 10.0


def get_elasticsearch_client() -> AsyncElasticsearch:
    """
    Returns the singleton AsyncElasticsearch client configured for the current environment.
    """
    global _es_client
    if _es_client is None:
        _es_client = AsyncElasticsearch(
            hosts=[settings.ELASTICSEARCH_URL],
            request_timeout=settings.ELASTICSEARCH_TIMEOUT_SECONDS,
            max_retries=settings.ELASTICSEARCH_MAX_RETRIES,
            retry_on_timeout=True,
        )
    return _es_client


async def close_elasticsearch_client() -> None:
    global _es_client
    if _es_client is not None:
        await _es_client.close()
        _es_client = None


async def is_elasticsearch_healthy(force_check: bool = False) -> bool:
    """
    Performs a lightweight ping check to verify Elasticsearch cluster availability.
    Uses a fast TCP socket probe first to fail fast when offline without
    triggering long client retry backoffs.
    Caches result for 10 seconds.
    """
    global _last_health_check_time, _cached_health_status
    if not settings.ELASTICSEARCH_ENABLED:
        return False

    now = time.time()
    if not force_check and (now - _last_health_check_time) < _HEALTH_CHECK_TTL_SECONDS:
        return _cached_health_status

    _last_health_check_time = now

    # Fast TCP probe first
    try:
        parsed = urllib.parse.urlparse(settings.ELASTICSEARCH_URL)
        host = parsed.hostname or "localhost"
        port = parsed.port or 9200
        _, writer = await asyncio.wait_for(asyncio.open_connection(host, port), timeout=0.15)
        writer.close()
        await writer.wait_closed()
    except Exception:
        _cached_health_status = False
        return False

    client = get_elasticsearch_client()
    try:
        is_alive = await client.ping()
        _cached_health_status = bool(is_alive)
        return _cached_health_status
    except Exception as e:
        logger.debug(f"Elasticsearch ping failed ({settings.ELASTICSEARCH_URL}): {e}")
        _cached_health_status = False
        return False
