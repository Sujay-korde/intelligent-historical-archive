from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from ai.base import EmbeddingProvider, LLMProvider
from ai.embeddings.gemini_embedding_provider import GeminiEmbeddingProvider
from ai.embeddings.mock_embedding_provider import MockEmbeddingProvider
from ai.embeddings.sentence_transformer_provider import SentenceTransformerProvider
from ai.providers.gemini_provider import GeminiProvider
from ai.providers.mock_provider import MockLLMProvider
from backend.app.core.config import settings
from backend.app.core.database import get_db
from backend.app.services.graph_service import GraphService
from backend.app.services.ingestion_service import IngestionService
from backend.app.services.processing_service import ProcessingService
from backend.app.services.search_service import SearchService
from processing.jobs.base import JobManager
from processing.jobs.postgres_job_manager import PostgresJobManager
from storage.base import StorageProvider
from storage.local_storage import LocalStorageProvider

# Global Singletons for Stateless Providers
_storage_provider: StorageProvider = LocalStorageProvider(base_dir=settings.STORAGE_LOCAL_DIR)
_job_manager: JobManager = PostgresJobManager()


def get_storage_provider() -> StorageProvider:
    return _storage_provider


def get_job_manager() -> JobManager:
    return _job_manager


from ai.factory import create_enrichment_provider
from ai.interfaces.extractor import AIEnrichmentProvider
from ai.services.enrichment_service import EnrichmentService


def get_llm_provider() -> AIEnrichmentProvider:
    return create_enrichment_provider()


def get_enrichment_service() -> EnrichmentService:
    return EnrichmentService(provider=get_llm_provider())


def get_embedding_provider() -> EmbeddingProvider:
    if settings.EMBEDDING_PROVIDER == "sentence_transformers":
        return SentenceTransformerProvider(model_name=settings.EMBEDDING_MODEL)
    elif settings.EMBEDDING_PROVIDER == "gemini" and settings.GEMINI_API_KEY:
        return GeminiEmbeddingProvider(api_key=settings.GEMINI_API_KEY)
    return MockEmbeddingProvider(dimension=settings.EMBEDDING_DIMENSION)


def get_ingestion_service(
    session: AsyncSession = Depends(get_db),
    storage: StorageProvider = Depends(get_storage_provider),
    job_mgr: JobManager = Depends(get_job_manager),
) -> IngestionService:
    return IngestionService(session=session, storage_provider=storage, job_manager=job_mgr)


def get_processing_service(
    session: AsyncSession = Depends(get_db),
    storage: StorageProvider = Depends(get_storage_provider),
    llm: LLMProvider = Depends(get_llm_provider),
    embedding: EmbeddingProvider = Depends(get_embedding_provider),
    job_mgr: JobManager = Depends(get_job_manager),
) -> ProcessingService:
    return ProcessingService(
        session=session,
        storage_provider=storage,
        llm_provider=llm,
        embedding_provider=embedding,
        job_manager=job_mgr,
    )


def get_search_service(
    session: AsyncSession = Depends(get_db),
    embedding: EmbeddingProvider = Depends(get_embedding_provider),
) -> SearchService:
    return SearchService(session=session, embedding_provider=embedding)


def get_graph_service(
    session: AsyncSession = Depends(get_db),
) -> GraphService:
    return GraphService(session=session)


from backend.app.services.recommendation_service import RecommendationService


def get_recommendation_service(
    session: AsyncSession = Depends(get_db),
) -> RecommendationService:
    return RecommendationService(session=session)


from backend.app.repositories.document_repo import DocumentRepository


def get_document_repository(
    session: AsyncSession = Depends(get_db),
) -> DocumentRepository:
    return DocumentRepository(session=session)


from typing import Optional
from fastapi import HTTPException, Security, status
from fastapi.security import HTTPAuthorizationCredentials
from backend.app.core.security import (
    AuthContext,
    UserRole,
    api_key_header_scheme,
    bearer_scheme,
    resolve_auth_context,
)


async def get_current_auth(
    x_api_key: Optional[str] = Security(api_key_header_scheme),
    bearer: Optional[HTTPAuthorizationCredentials] = Security(bearer_scheme),
    session: AsyncSession = Depends(get_db),
) -> AuthContext:
    """Dependency that resolves authentication context without failing on anonymous callers."""
    return await resolve_auth_context(x_api_key=x_api_key, bearer_creds=bearer, session=session)


def require_auth(
    auth: AuthContext = Depends(get_current_auth),
) -> AuthContext:
    """Dependency that mandates authenticated callers."""
    if not auth.is_authenticated:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required to access this archival resource.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return auth


def require_roles(*allowed_roles: UserRole):
    """Dependency factory checking that caller has one of the allowed roles."""
    def role_checker(auth: AuthContext = Depends(require_auth)) -> AuthContext:
        if auth.is_superadmin():
            return auth
        if auth.role not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Operation requires one of: {[r.value for r in allowed_roles]}.",
            )
        return auth
    return role_checker


def require_superadmin(
    auth: AuthContext = Depends(require_auth),
) -> AuthContext:
    if not auth.is_superadmin():
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Superadmin privileges required.",
        )
    return auth


