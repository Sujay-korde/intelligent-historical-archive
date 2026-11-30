import asyncio
import json
import math
import os
from pathlib import Path
import re
import statistics
import time
from typing import Any, Dict, List, Tuple

import psycopg2
from psycopg2.extras import RealDictCursor

BENCHMARK_QUERIES = [
    "rigveda sanskrit manuscript",
    "chola bronze sculpture",
    "british east india company",
    "mughal miniature painting",
    "carnatic classical music",
]

DB_URL = "postgresql://postgres:postgres@localhost:5432/historical_archive"


class OkapiBM25:
    """In-process Okapi BM25 implementation for algorithmic reference comparison."""
    def __init__(self, corpus: List[Dict[str, Any]], k1: float = 1.5, b: float = 0.75):
        self.k1 = k1
        self.b = b
        self.corpus = corpus
        self.doc_lens = [len(d["text"].split()) for d in corpus]
        self.avg_dl = sum(self.doc_lens) / max(len(self.doc_lens), 1)
        self.df: Dict[str, int] = {}
        self.doc_freqs: List[Dict[str, int]] = []

        for d in corpus:
            freqs: Dict[str, int] = {}
            for term in d["text"].lower().split():
                clean = re.sub(r"[^\w]", "", term)
                if clean:
                    freqs[clean] = freqs.get(clean, 0) + 1
            self.doc_freqs.append(freqs)
            for t in freqs:
                self.df[t] = self.df.get(t, 0) + 1

    def score(self, query: str) -> List[Tuple[int, float]]:
        scores = []
        n_docs = len(self.corpus)
        query_terms = [re.sub(r"[^\w]", "", t.lower()) for t in query.split() if re.sub(r"[^\w]", "", t.lower())]

        for idx, (doc, f, dl) in enumerate(zip(self.corpus, self.doc_freqs, self.doc_lens)):
            doc_score = 0.0
            for term in query_terms:
                if term not in f:
                    continue
                tf = f[term]
                df = self.df.get(term, 0)
                idf = math.log((n_docs - df + 0.5) / (df + 0.5) + 1.0)
                num = tf * (self.k1 + 1.0)
                den = tf + self.k1 * (1.0 - self.b + self.b * (dl / max(self.avg_dl, 1.0)))
                doc_score += idf * (num / den)
            if doc_score > 0:
                scores.append((idx, doc_score))

        scores.sort(key=lambda x: x[1], reverse=True)
        return scores


def run_benchmarks() -> Dict[str, Any]:
    print("Connecting to PostgreSQL at", DB_URL)
    conn = psycopg2.connect(DB_URL)
    cur = conn.cursor(cursor_factory=RealDictCursor)

    # Fetch all documents and chunks
    cur.execute("""
        SELECT d.id, d.title, d.description, d.record_type, 
               COALESCE(string_agg(c.content, ' '), '') as chunk_text
        FROM documents d
        LEFT JOIN document_chunks c ON d.id = c.document_id
        GROUP BY d.id;
    """)
    docs = cur.fetchall()
    print(f"Loaded {len(docs)} documents for retrieval benchmarking.")

    # Prepare corpus for BM25
    corpus = []
    for d in docs:
        text = f"{d['title']} {d['description'] or ''} {d['chunk_text']}"
        corpus.append({"id": str(d["id"]), "text": text})
    bm25_engine = OkapiBM25(corpus)

    results: Dict[str, Any] = {
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "total_documents": len(docs),
        "iterations_per_query": 10,
        "strategies": {},
    }

    strategies = ["pg_ilike", "pg_fts_tsvector", "bm25_lexical", "pgvector_cosine"]

    for strat in strategies:
        results["strategies"][strat] = {
            "latencies_ms": [],
            "hit_counts": [],
        }

    ITERATIONS = 10

    for query in BENCHMARK_QUERIES:
        terms = [t.strip().lower() for t in query.split() if t.strip()]

        # 1. PostgreSQL ILIKE
        ilike_clauses = " AND ".join([f"(title ILIKE '%{t}%' OR description ILIKE '%{t}%')" for t in terms])
        sql_ilike = f"SELECT id, title FROM documents WHERE {ilike_clauses} LIMIT 10;"
        for _ in range(ITERATIONS):
            t0 = time.perf_counter()
            cur.execute(sql_ilike)
            hits = cur.fetchall()
            dt = (time.perf_counter() - t0) * 1000.0
            results["strategies"]["pg_ilike"]["latencies_ms"].append(dt)
            results["strategies"]["pg_ilike"]["hit_counts"].append(len(hits))

        # 2. PostgreSQL Full-Text Search (tsvector & to_tsquery)
        ts_query = " & ".join(terms)
        sql_fts = f"""
            SELECT id, title, ts_rank(to_tsvector('english', title || ' ' || coalesce(description, '')), to_tsquery('english', %s)) as rank
            FROM documents
            WHERE to_tsvector('english', title || ' ' || coalesce(description, '')) @@ to_tsquery('english', %s)
            ORDER BY rank DESC LIMIT 10;
        """
        for _ in range(ITERATIONS):
            t0 = time.perf_counter()
            try:
                cur.execute(sql_fts, (ts_query, ts_query))
                hits = cur.fetchall()
            except Exception:
                hits = []
            dt = (time.perf_counter() - t0) * 1000.0
            results["strategies"]["pg_fts_tsvector"]["latencies_ms"].append(dt)
            results["strategies"]["pg_fts_tsvector"]["hit_counts"].append(len(hits))

        # 3. BM25 Lexical
        for _ in range(ITERATIONS):
            t0 = time.perf_counter()
            bm25_hits = bm25_engine.score(query)
            dt = (time.perf_counter() - t0) * 1000.0
            results["strategies"]["bm25_lexical"]["latencies_ms"].append(dt)
            results["strategies"]["bm25_lexical"]["hit_counts"].append(len(bm25_hits[:10]))

        # 4. pgvector Cosine Distance
        mock_vec = [0.05] * 768
        mock_vec_str = "[" + ",".join([str(v) for v in mock_vec]) + "]"
        sql_vec = f"""
            SELECT c.document_id, min(e.embedding <=> '{mock_vec_str}'::vector) as distance
            FROM document_chunks c
            JOIN chunk_embeddings e ON c.id = e.chunk_id
            WHERE e.is_active = TRUE
            GROUP BY c.document_id
            ORDER BY distance ASC LIMIT 10;
        """
        for _ in range(ITERATIONS):
            t0 = time.perf_counter()
            try:
                cur.execute(sql_vec)
                hits = cur.fetchall()
            except Exception:
                hits = []
            dt = (time.perf_counter() - t0) * 1000.0
            results["strategies"]["pgvector_cosine"]["latencies_ms"].append(dt)
            results["strategies"]["pgvector_cosine"]["hit_counts"].append(len(hits))

    cur.close()
    conn.close()

    # Summarize stats
    summary = {}
    for strat, data in results["strategies"].items():
        lats = data["latencies_ms"]
        hits = data["hit_counts"]
        summary[strat] = {
            "mean_latency_ms": round(statistics.mean(lats), 3) if lats else 0.0,
            "median_latency_ms": round(statistics.median(lats), 3) if lats else 0.0,
            "p95_latency_ms": round(statistics.quantiles(lats, n=20)[18], 3) if len(lats) >= 20 else round(max(lats or [0]), 3),
            "avg_hits": round(statistics.mean(hits), 2) if hits else 0.0,
        }
    results["summary"] = summary

    # Save to disk
    out_dir = Path("benchmarks")
    out_dir.mkdir(parents=True, exist_ok=True)
    with open(out_dir / "search_benchmark_results.json", "w") as f:
        json.dump(results, f, indent=2)

    print("\n=== RETRIEVAL BENCHMARK SUMMARY ===")
    print(f"{'Strategy':<22} | {'Mean (ms)':<10} | {'Median (ms)':<12} | {'P95 (ms)':<10} | {'Avg Hits':<8}")
    print("-" * 72)
    for s, stats in summary.items():
        print(f"{s:<22} | {stats['mean_latency_ms']:<10} | {stats['median_latency_ms']:<12} | {stats['p95_latency_ms']:<10} | {stats['avg_hits']:<8}")

    return results


if __name__ == "__main__":
    run_benchmarks()
