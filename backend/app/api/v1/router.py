from fastapi import APIRouter
from backend.app.api.v1.endpoints import (
    assessments,
    batches,
    cultural,
    curation,
    documents,
    graph,
    health,
    indexing,
    ingest,
    institutions,
    media,
    observability,
    recommendation,
    search,
    stats,
)

api_router = APIRouter()

# Mount health endpoint
api_router.include_router(health.router, tags=["Health"])

# Mount tenancy and institution management
api_router.include_router(institutions.router, prefix="/institutions", tags=["Institutions & Tenancy"])

# Mount batch management & ingestion packages
api_router.include_router(batches.router, prefix="/batches", tags=["Collection Batches"])

# Mount cultural dataset expansion
api_router.include_router(cultural.router, prefix="/cultural", tags=["Cultural Intelligence & Datasets"])

# Mount analytical assessments (PASSIONIT, PRUTL, KALKI, AIDHARMA)
api_router.include_router(assessments.router, prefix="/assessments", tags=["Analytical Assessments"])

# Mount human-in-the-loop metadata curation
api_router.include_router(curation.router, prefix="/curation", tags=["HITL Metadata Curation"])

# Mount operational observability & queue metrics
api_router.include_router(observability.router, prefix="/observability", tags=["Observability & Metrics"])

# Mount search endpoint
api_router.include_router(search.router, prefix="/search", tags=["Search"])

# Mount search indexing and transactional outbox management
api_router.include_router(indexing.router, prefix="/indexing", tags=["Search Indexing & Outbox"])

# Mount recommendations endpoint
api_router.include_router(recommendation.router, prefix="/recommendations", tags=["Recommendations"])

# Mount documents endpoint
api_router.include_router(documents.router, prefix="/documents", tags=["Documents"])

# Mount ingestion & deposit endpoint
api_router.include_router(ingest.router, prefix="/ingest", tags=["Ingestion & Deposit"])

# Mount knowledge graph endpoint
api_router.include_router(graph.router, prefix="/graph", tags=["Knowledge Graph"])

# Mount media asset streaming endpoint
api_router.include_router(media.router, prefix="/media", tags=["Media"])

# Mount repository statistics endpoint
api_router.include_router(stats.router, prefix="/stats", tags=["Statistics"])
