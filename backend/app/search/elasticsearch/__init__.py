from backend.app.search.elasticsearch.client import (
    get_elasticsearch_client,
    close_elasticsearch_client,
    is_elasticsearch_healthy,
)
from backend.app.search.elasticsearch.index_mappings import (
    DOCUMENTS_INDEX_ALIAS,
    DOCUMENTS_INDEX_V1,
    CHUNKS_INDEX_ALIAS,
    CHUNKS_INDEX_V1,
    DOCUMENTS_MAPPING_V1,
    CHUNKS_MAPPING_V1,
)
from backend.app.search.elasticsearch.indexer import ElasticsearchIndexer
from backend.app.search.elasticsearch.searcher import ElasticsearchSearcher
from backend.app.search.elasticsearch.taxonomies import get_curated_aliases_for_term

__all__ = [
    "get_elasticsearch_client",
    "close_elasticsearch_client",
    "is_elasticsearch_healthy",
    "DOCUMENTS_INDEX_ALIAS",
    "DOCUMENTS_INDEX_V1",
    "CHUNKS_INDEX_ALIAS",
    "CHUNKS_INDEX_V1",
    "DOCUMENTS_MAPPING_V1",
    "CHUNKS_MAPPING_V1",
    "ElasticsearchIndexer",
    "ElasticsearchSearcher",
    "get_curated_aliases_for_term",
]
