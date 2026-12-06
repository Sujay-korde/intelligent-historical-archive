import asyncio
import logging
import math
from typing import List, Optional
import httpx

from ai.interfaces.embedding import EmbeddingProvider
from ai.embeddings.mock_embedding_provider import MockEmbeddingProvider
from backend.app.core.config import settings

logger = logging.getLogger(__name__)


class GeminiEmbeddingProvider(EmbeddingProvider):
    """
    Embedding Provider using Google Gemini REST API.
    Uses 'gemini-embedding-001' (alias for 'text-embedding-004')
    with native outputDimensionality=768 support.
    """

    def __init__(
        self,
        api_key: Optional[str] = None,
        model: Optional[str] = None,
        dimension: Optional[int] = None,
    ):
        self.api_key = api_key or settings.GEMINI_API_KEY
        raw_model = model or getattr(settings, "EMBEDDING_MODEL", "gemini-embedding-001")
        # In 2026 API, text-embedding-004 is succeeded by gemini-embedding-001
        if "text-embedding-004" in raw_model:
            self._model = "gemini-embedding-001"
        else:
            self._model = raw_model

        self._dimension = dimension or getattr(settings, "EMBEDDING_DIMENSION", 768)
        self._fallback = MockEmbeddingProvider(dimension=self._dimension)

    @property
    def dimension(self) -> int:
        return self._dimension

    @property
    def model_name(self) -> str:
        return self._model

    @property
    def model_version(self) -> str:
        return "1.0.0"

    async def _embed_single(self, client: httpx.AsyncClient, text: str) -> List[float]:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{self._model}:embedContent?key={self.api_key}"
        payload = {
            "model": f"models/{self._model}",
            "content": {"parts": [{"text": text}]},
            "outputDimensionality": self._dimension,
        }

        for attempt in range(3):
            try:
                resp = await client.post(url, json=payload)
                if resp.status_code in (429, 503):
                    await asyncio.sleep(1.0 * (attempt + 1))
                    continue
                resp.raise_for_status()
                data = resp.json()
                values = data.get("embedding", {}).get("values", [])
                if not values:
                    raise ValueError(f"No embedding values returned by {self._model}")

                if len(values) > self._dimension:
                    values = values[: self._dimension]

                norm = math.sqrt(sum(x * x for x in values)) or 1.0
                return [round(x / norm, 6) for x in values]
            except Exception as e:
                if attempt == 2:
                    raise e
                await asyncio.sleep(1.0 * (attempt + 1))

        raise RuntimeError(f"Failed to generate embedding for text: {text[:50]}...")

    async def embed_texts(self, texts: List[str]) -> List[List[float]]:
        if not texts:
            return []

        if not self.api_key:
            logger.warning("GEMINI_API_KEY not configured. Falling back to mock embeddings.")
            return await self._fallback.embed_texts(texts)

        sem = asyncio.Semaphore(5)

        async def _embed_safe(client: httpx.AsyncClient, t: str) -> List[float]:
            async with sem:
                try:
                    return await self._embed_single(client, t)
                except Exception as item_err:
                    logger.warning(f"Gemini single chunk embed failed ({item_err}); using fallback for chunk.")
                    return (await self._fallback.embed_texts([t]))[0]

        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                tasks = [_embed_safe(client, t) for t in texts]
                return await asyncio.gather(*tasks)
        except Exception as e:
            logger.warning(f"Gemini embed_texts failed ({e}). Falling back to mock embeddings.")
            return await self._fallback.embed_texts(texts)
