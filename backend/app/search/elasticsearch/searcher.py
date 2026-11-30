import logging
import uuid
from typing import Any, Dict, List, Optional, Tuple

from backend.app.core.security import AccessLevel, AuthContext, UserRole
from backend.app.schemas.search import SearchRequest
from backend.app.search.elasticsearch.client import get_elasticsearch_client, is_elasticsearch_healthy
from backend.app.search.elasticsearch.index_mappings import DOCUMENTS_INDEX_ALIAS
from backend.app.search.elasticsearch.taxonomies import get_curated_aliases_for_term
from backend.app.search.ranking.base import CandidateMatch

logger = logging.getLogger(__name__)


class ElasticsearchSearcher:
    """
    Elasticsearch BM25 Lexical Retrieval Service.
    Enforces:
    - Consistent multi-tenant access control and rights filtering on every query.
    - High-relevance lexical matching using multi_match across titles, subjects, content, and metadata.
    - Curated taxonomy alias expansion without cultural cross-contamination.
    - Faceted aggregations for historical discovery.
    """

    def __init__(self):
        self.client = get_elasticsearch_client()

    def build_bm25_query(
        self,
        request: SearchRequest,
        auth: Optional[AuthContext] = None,
    ) -> Dict[str, Any]:
        must_clauses: List[Dict[str, Any]] = []
        filter_clauses: List[Dict[str, Any]] = []

        query_text = (request.query or "").strip()

        if query_text:
            # Expand with curated aliases if term maps to a specific cultural heritage concept
            aliases = get_curated_aliases_for_term(query_text)
            should_matches = [
                {
                    "multi_match": {
                        "query": alias,
                        "fields": [
                            "title^3.5",
                            "title.folded^3.0",
                            "normalized_title^2.5",
                            "subjects.text^2.0",
                            "cultural_tradition.text^2.0",
                            "creators.text^2.0",
                            "description^1.5",
                            "content^1.0",
                        ],
                        "type": "best_fields",
                    }
                }
                for alias in aliases[:3]
            ]
            must_clauses.append({"bool": {"should": should_matches, "minimum_should_match": 1}})
        else:
            must_clauses.append({"match_all": {}})

        # 1. Metadata Filters
        if request.record_type:
            filter_clauses.append({"term": {"record_type": request.record_type.lower()}})
        if request.source:
            filter_clauses.append({"term": {"source": request.source}})
        if request.creator:
            filter_clauses.append({"term": {"creators": request.creator}})
        if request.subject:
            filter_clauses.append({"term": {"subjects": request.subject}})
        if request.date_start:
            filter_clauses.append({"range": {"date_end": {"gte": int(request.date_start)}}})
        if request.date_end:
            filter_clauses.append({"range": {"date_start": {"lte": int(request.date_end)}}})

        # 2. Strict Tenant & Rights Governance Filter
        if auth is None or not auth.is_authenticated or auth.role == UserRole.PUBLIC_USER:
            # Anonymous / Public User: Strictly PUBLIC records only
            filter_clauses.append({"term": {"access_level": AccessLevel.PUBLIC.value}})
        elif auth.is_superadmin():
            # Superadmin has access across all tenants
            pass
        else:
            # Authenticated institution staff: Can see PUBLIC records OR their own institution's records
            inst_str = str(auth.institution_id) if auth.institution_id else ""
            filter_clauses.append({
                "bool": {
                    "should": [
                        {"term": {"access_level": AccessLevel.PUBLIC.value}},
                        {"term": {"institution_id": inst_str}},
                    ],
                    "minimum_should_match": 1,
                }
            })

        return {
            "query": {
                "bool": {
                    "must": must_clauses,
                    "filter": filter_clauses,
                }
            },
            "highlight": {
                "fields": {
                    "content": {"fragment_size": 180, "number_of_fragments": 1},
                    "description": {"fragment_size": 180, "number_of_fragments": 1},
                }
            },
            "aggs": {
                "cultural_traditions": {"terms": {"field": "cultural_tradition", "size": 10}},
                "record_types": {"terms": {"field": "record_type", "size": 10}},
                "languages": {"terms": {"field": "language", "size": 10}},
                "subjects": {"terms": {"field": "subjects", "size": 15}},
            },
        }

    async def search(
        self,
        request: SearchRequest,
        auth: Optional[AuthContext] = None,
        limit: int = 50,
        offset: int = 0,
    ) -> Tuple[Dict[uuid.UUID, CandidateMatch], Dict[str, Any], int]:
        """
        Executes BM25 search in Elasticsearch.
        Returns:
            Tuple of (CandidateMatch dictionary keyed by document_id, aggregations dict, total count).
        """
        if not await is_elasticsearch_healthy():
            return {}, {}, 0

        es_body = self.build_bm25_query(request, auth=auth)
        es_body["from"] = offset
        es_body["size"] = limit

        try:
            res = await self.client.search(
                index=DOCUMENTS_INDEX_ALIAS,
                body=es_body,
            )

            hits = res.get("hits", {}).get("hits", [])
            total_hits = res.get("hits", {}).get("total", {}).get("value", 0)
            aggregations = res.get("aggregations", {})

            candidates: Dict[uuid.UUID, CandidateMatch] = {}
            for rank_idx, hit in enumerate(hits, start=1):
                doc_id_str = hit["_id"]
                try:
                    doc_id = uuid.UUID(doc_id_str)
                except ValueError:
                    continue

                source = hit.get("_source", {})
                score = float(hit.get("_score") or 0.0)

                # Extract highlight snippet if available
                highlights = hit.get("highlight", {})
                snippet = None
                if "content" in highlights and highlights["content"]:
                    snippet = highlights["content"][0]
                elif "description" in highlights and highlights["description"]:
                    snippet = highlights["description"][0]
                else:
                    snippet = source.get("description") or source.get("title")

                candidates[doc_id] = CandidateMatch(
                    document_id=doc_id,
                    score=score,
                    rank=rank_idx,
                    chunk_index=0,
                    page_number=1,
                    snippet=snippet or "",
                    match_type="bm25",
                )

            return candidates, aggregations, total_hits

        except Exception as e:
            logger.error(f"Elasticsearch search execution failed: {e}")
            return {}, {}, 0
