from typing import Any, Dict

DOCUMENTS_INDEX_ALIAS = "ika_documents"
DOCUMENTS_INDEX_V1 = "ika_documents_v1"

CHUNKS_INDEX_ALIAS = "ika_chunks"
CHUNKS_INDEX_V1 = "ika_chunks_v1"

INDEX_SETTINGS: Dict[str, Any] = {
    "number_of_shards": 1,
    "number_of_replicas": 0,
    "analysis": {
        "analyzer": {
            "historical_text_analyzer": {
                "type": "custom",
                "tokenizer": "standard",
                "filter": [
                    "lowercase",
                    "asciifolding",
                    "historical_stemmer",
                ],
            },
            "folded_keyword": {
                "type": "custom",
                "tokenizer": "keyword",
                "filter": ["lowercase", "asciifolding"],
            },
        },
        "filter": {
            "historical_stemmer": {
                "type": "stemmer",
                "language": "english",
            },
        },
    },
}

DOCUMENTS_MAPPING_V1: Dict[str, Any] = {
    "settings": INDEX_SETTINGS,
    "mappings": {
        "properties": {
            "document_id": {"type": "keyword"},
            "institution_id": {"type": "keyword"},
            "batch_id": {"type": "keyword"},
            "title": {
                "type": "text",
                "analyzer": "historical_text_analyzer",
                "fields": {
                    "keyword": {"type": "keyword", "ignore_above": 512},
                    "folded": {"type": "text", "analyzer": "folded_keyword"},
                },
            },
            "normalized_title": {
                "type": "text",
                "analyzer": "historical_text_analyzer",
            },
            "description": {
                "type": "text",
                "analyzer": "historical_text_analyzer",
            },
            "content": {
                "type": "text",
                "analyzer": "historical_text_analyzer",
            },
            "record_type": {"type": "keyword"},
            "media_type": {"type": "keyword"},
            "source": {"type": "keyword"},
            "source_id": {"type": "keyword"},
            "language": {"type": "keyword"},
            "script": {"type": "keyword"},
            "cultural_tradition": {
                "type": "keyword",
                "fields": {
                    "text": {"type": "text", "analyzer": "historical_text_analyzer"}
                },
            },
            "artistic_medium": {"type": "keyword"},
            "geographical_region": {
                "type": "keyword",
                "fields": {
                    "text": {"type": "text", "analyzer": "historical_text_analyzer"}
                },
            },
            "location": {
                "type": "text",
                "fields": {"keyword": {"type": "keyword", "ignore_above": 256}},
            },
            "date_start": {"type": "integer"},
            "date_end": {"type": "integer"},
            "date_raw": {"type": "keyword"},
            "creators": {
                "type": "keyword",
                "fields": {
                    "text": {"type": "text", "analyzer": "historical_text_analyzer"}
                },
            },
            "subjects": {
                "type": "keyword",
                "fields": {
                    "text": {"type": "text", "analyzer": "historical_text_analyzer"}
                },
            },
            "access_level": {"type": "keyword"},
            "license": {"type": "keyword"},
            "rights_statement": {"type": "keyword"},
            "verification_status": {"type": "keyword"},
            "quality_score": {"type": "float"},
            "document_version": {"type": "integer"},
            "status": {"type": "keyword"},
            "indexed_at": {"type": "date"},
        }
    },
}

CHUNKS_MAPPING_V1: Dict[str, Any] = {
    "settings": INDEX_SETTINGS,
    "mappings": {
        "properties": {
            "chunk_id": {"type": "keyword"},
            "document_id": {"type": "keyword"},
            "institution_id": {"type": "keyword"},
            "chunk_index": {"type": "integer"},
            "page_number": {"type": "integer"},
            "content": {
                "type": "text",
                "analyzer": "historical_text_analyzer",
            },
            "token_count": {"type": "integer"},
            "access_level": {"type": "keyword"},
            "indexed_at": {"type": "date"},
        }
    },
}
