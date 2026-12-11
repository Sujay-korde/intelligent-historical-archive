# The Intelligent Knowledge Archive (IKA)
### AI-Powered Multi-Modal Historical Metadata Management & Cultural Analytics Platform

[![Python](https://img.shields.io/badge/Python-3.11+-3776AB?logo=python&logoColor=white)](https://python.org)
[![Next.js](https://img.shields.io/badge/Next.js-14_App_Router-000000?logo=next.js&logoColor=white)](https://nextjs.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.111-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16_+_pgvector-336791?logo=postgresql&logoColor=white)](https://github.com/pgvector/pgvector)
[![Gemini](https://img.shields.io/badge/Google_Gemini-768--dim_Embeddings-4285F4?logo=google&logoColor=white)](https://ai.google.dev)
[![Tests](https://img.shields.io/badge/Pytest-114_Passed-4CAF50?logo=pytest&logoColor=white)](https://pytest.org)
[![License](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

---

## 🏛️ Executive Overview

The **Intelligent Knowledge Archive (IKA)** is an enterprise, research-grade digital repository designed to preserve, authenticate, synthesize, and retrieve historical and cultural heritage artifacts. Integrating multi-modal primary sources—including classical music recordings, performing arts dance manuscripts, ancient stone and copper-plate epigraphy, architectural treatises, and constitutional decolonization statutes—the platform bridges traditional archival curation with cutting-edge artificial intelligence.

Unlike generic document stores, IKA implements a strict **four-tier epistemic architecture** derived from the research ecosystem of **Dr. Prakash Sharma**, **Sanatan Labs**, and the **Kalki Museum**. The system combines dense vector retrieval via **768-dimensional Google Gemini embeddings** in native `pgvector`, sparse full-text search with **Reciprocal Rank Fusion (RRF)**, durable asynchronous search indexing via a **Transactional Outbox**, multi-tenant institutional security, and formal mathematical evaluations governed by four orthogonal analytical frameworks: **PASSIONIT**, **PRUTL**, **KALKI**, and **AIDHARMA**.

---

## 📐 The Four Analytical Frameworks

IKA formally incorporates four complementary analytical frameworks that operate across distinct systemic tiers, ensuring complete separation of concerns and zero overlapping responsibilities.

```mermaid
flowchart TD
    subgraph MetaTier["1. Meta-Level (AI Model & Ethics)"]
        AIDHARMA["AIDHARMA Framework<br/>• Satya, Ahimsa, Asteya, Swadharma, Aparigraha<br/>• NLI Entailment Faithfulness (Ffaith)<br/>• Sacred Data Circuit Breaker (Psacred)"]
    end

    subgraph MacroTier["2. Macro-Level (Longitudinal Historical Impact)"]
        KALKI["KALKI Framework<br/>• Kala, Avatara, Laya, Krama, Itihasa<br/>• Epochal Shift Index (ESI)<br/>• Knowledge Graph Eigenvector Centrality"]
    end

    subgraph MesoTier["3. Meso-Level (Institutional Archival Maturity)"]
        PASSIONIT["PASSIONIT Framework<br/>• 7 Dimensions (P-A-S-S-I-O-N) & 28 Process Areas<br/>• CMM Levels 0–5 Maturity Scoring<br/>• Normalized Shannon Entropy Completeness H(M)"]
    end

    subgraph MicroTier["4. Micro-Level (Atomic Artifact Authenticity)"]
        PRUTL["PRUTL Framework<br/>• Dual-Polarity Axiology (Peace, Respect, Unity, Trust, Love)<br/>• SVT-18 Anti-Forgery Diagnostic Matrix<br/>• Dempster-Shafer Evidence Combination"]
    end

    MetaTier --> MacroTier
    MacroTier --> MesoTier
    MesoTier --> MicroTier
```

### Consolidated Framework Comparison Matrix

| Dimension | **PRUTL** | **PASSIONIT** | **KALKI** | **AIDHARMA** |
| :--- | :--- | :--- | :--- | :--- |
| **Systemic Scope** | **Micro-Level** (Single Record / Artifact) | **Meso-Level** (Batch & Institution) | **Macro-Level** (Civilizational Epoch) | **Meta-Level** (AI Model & Safety) |
| **Core Question** | *"Is this artifact genuine, uncorrupted, and physically authentic?"* | *"Is the institutional custodial workflow and metadata pipeline mature?"* | *"Did this record or event trigger an irreversible historical paradigm shift?"* | *"Does the AI honor sacred data, avoid hallucination, and respect rights?"* |
| **Primary Dimensions** | Peace, Respect, Unity, **Trust** (0.30), Love | Probing, Acting, Scoping, Setting, Innovating, Owning, Nurturing | Kala (0.25), Avatara (0.25), Laya (0.20), Krama (0.15), Itihasa (0.15) | Satya (0.30), Asteya (0.25), Ahimsa (0.20), Swadharma (0.15), Aparigraha (0.10) |
| **Mathematical Model** | **Dempster-Shafer Evidence Theory** + **SVT-18 Matrix** | **Capability Maturity Model (CMM 0–5)** + **Shannon Entropy** $H(M)$ | **Epochal Shift Index (ESI)** + **Katz / PageRank Graph Centrality** | **NLI Entailment Probability** ($F_{\text{faith}}$) + **Sacred Breaker** ($P_{\text{sacred}}$) |
| **Gating Constraint** | Fails SVT-18 Check 10 $\rightarrow$ `BLOCKED` (Score = `NULL`) | Institutional CMM $< 2$ $\rightarrow$ Restricts open-access certification | $ESI < 50.0$ classified as Routine Administrative Maintenance | $P_{\text{sacred}} = 1.0$ $\rightarrow$ Blocks generative AI & public display |
| **Specification Doc** | [`docs/PRUTL_SPECIFICATION.md`](docs/PRUTL_SPECIFICATION.md) | [`docs/PASSIONIT_SPECIFICATION.md`](docs/PASSIONIT_SPECIFICATION.md) | [`docs/KALKI_SPECIFICATION.md`](docs/KALKI_SPECIFICATION.md) | [`docs/AIDHARMA_SPECIFICATION.md`](docs/AIDHARMA_SPECIFICATION.md) |

### Formal Mathematical Specifications in `docs/`
Complete mathematical formulations, bounding theorems, proof structures, and verification algorithms are documented in:
1. [**`docs/PRUTL_SPECIFICATION.md`**](docs/PRUTL_SPECIFICATION.md): SVT-18 18-point anti-forgery diagnostic matrix, dual-polarity axiology, Satyagraha truth monitor, and Dempster-Shafer rule of combination.
2. [**`docs/PASSIONIT_SPECIFICATION.md`**](docs/PASSIONIT_SPECIFICATION.md): 7 Dimensions, 28 Process Areas mapped to CMM Levels 0–5, and normalized Shannon entropy over Dublin Core field density.
3. [**`docs/KALKI_SPECIFICATION.md`**](docs/KALKI_SPECIFICATION.md): Epochal Shift Index (ESI), paradigm dissolution (Laya), systemic reorganization (Krama), and Katz/PageRank centrality cascades.
4. [**`docs/AIDHARMA_SPECIFICATION.md`**](docs/AIDHARMA_SPECIFICATION.md): Five Dharmic Pillars, Natural Language Inference (NLI) Faithfulness metric ($F_{\text{faith}}$), and the Sacred Data Circuit Breaker ($P_{\text{sacred}}$).
5. [**`docs/ARCHIVAL_EVALUATION_METHODOLOGY.md`**](docs/ARCHIVAL_EVALUATION_METHODOLOGY.md): Scientific foundations including AHP-TOPSIS hybrid weighting, contradiction entropy, and interval scoring under uncertainty.
6. [**`docs/FRAMEWORK_INTERACTION_MODEL.md`**](docs/FRAMEWORK_INTERACTION_MODEL.md): Bounding theorems, gated pipeline sequences, and end-to-end evaluation lifecycles.

---

## 📦 Curated 100-Record Archival Collection

The archive contains **100 curated, verified historical and cultural records** spanning over a millennium of heritage across five distinct domains:

1. **Indian Classical Music (20 Records)**:
   - *Carnatic Tradition*: Vocal recordings of M.S. Subbulakshmi, Saint Tyagaraja's *Pancharatna Kritis*, Ariyakudi Ramanuja Iyengar, Dr. L. Subramaniam violin gamaka synthesis.
   - *Hindustani Tradition*: Ustad Bismillah Khan shehnai raga recordings, Pandit Ravi Shankar sitar concerts, Ustad Amir Khan Khayal treatises.
2. **Classical Performing Arts & Dance (20 Records)**:
   - *Kathakali*: 1965 Kerala Kalamandalam *Kalyana Saugandhikam Attakkatha* manuscript detailing *Hasthalakshana Deepika* mudras and *Navarasa* notation.
   - *Bharatanatyam*: Tanjore Quartet choreographic score in *Shankarabharanam*, E. Krishna Iyer anti-nautch revival archives.
   - *Odissi & Kathak*: Mahari temple tradition folios, Natya Shastra Sanskrit commentary, Jaipur and Lucknow gharana footwork (*Tatkar*) treatises.
3. **Temple Architecture & Epigraphy (24 Records)**:
   - Authenticated stone carvings and copper plates: Brihadisvara Temple foundation inscriptions, Kailasanatha Temple Pallava Grantha charters, Ellora rock-cut architectural treatises, Badami Chalukya epigraphy.
4. **Modern Decolonization & Historiography (30 Records)**:
   - *Constitution of India (1950)*: Calligraphed by Prem Behari Narain Raizada, illuminated by Nandalal Bose.
   - Landmark legal and economic works: Dadabhai Naoroji's *Poverty and Un-British Rule in India (1901)*, Bhagat Singh's *Session Court Statement (1929)*, Champaran Satyagraha records.
5. **Framework Diagnostic Benchmark Records (6 Records)**:
   - *PRUTL Gold Standard Benchmark*: Tirumalai Rock Inscription of Rajendra Chola I (1024 CE) — passes all 18 SVT-18 checks (Score: 94.5/100).
   - *PRUTL Anti-Forgery Gate Benchmark*: Purported Copper-Plate of Janamejaya (Spurious 1878 CE) — fails SVT-18 Check 10 palaeographic audit (`BLOCKED / NULL`).
   - *KALKI Civilizational Inflection Benchmark*: Indian Independence Act 1947 — maximum Epochal Shift Index (ESI = 96.4).
   - *KALKI Routine Administrative Benchmark*: Bombay Municipal Sanitation Circular 1894 — routine maintenance control (ESI = 23.1).
   - *AIDHARMA Sacred Data Benchmark*: Shakta Tantric Abhisheka Rahasya (1680 CE) — triggers $P_{\text{sacred}} = 1.0$ Sacred Data Circuit Breaker (`BLOCKED` from generative AI extraction).
   - *PASSIONIT CMM Level 5 Benchmark*: National Archives of India OAIS Consortium Deposit Package — CMM Level 5 Optimizing (Score: 97.2).

---

## 🏗️ System Architecture & Data Flow

```mermaid
flowchart TD
    subgraph IngestionLayer["Ingestion & Batch Subsystem"]
        SRC["Primary Sources (.pdf, .wav, .jpg, .json)"]
        BAGIT["BagIt (ISO 20652) & Manifest Extractor"]
        ZIP_GUARD["Zip-Slip & Path Traversal Guard"]
        SRC --> BAGIT --> ZIP_GUARD
    end

    subgraph ProcessingPipeline["Decoupled AI Pipeline"]
        OCR["OCR & Vision Router (Tesseract / PyMuPDF)"]
        CHUNK["Semantic Sliding Chunker (500 tokens / 50 overlap)"]
        EMBED["Dense Embedder (Gemini API 768-dim Vectors)"]
        ZIP_GUARD --> OCR --> CHUNK --> EMBED
    end

    subgraph AuthoritativeDB["Authoritative Persistence (PostgreSQL 16)"]
        DOCS[("documents & document_metadata")]
        CHUNKS[("document_chunks & chunk_embeddings (pgvector)")]
        GRAPH[("entities & relationships")]
        OUTBOX[("search_outbox (Transactional Outbox)")]
        ASSESS[("assessment_runs & dimension_results")]
        EMBED --> DOCS
        EMBED --> CHUNKS
        EMBED --> GRAPH
        DOCS --> OUTBOX
    end

    subgraph SearchSync["Asynchronous Search Tier"]
        RELAY["Transactional Outbox Relay Worker"]
        ES[("Elasticsearch BM25 Indexer")]
        FALLBACK["PostgreSQL pgvector / Lexical Fallback"]
        OUTBOX --> RELAY --> ES
        ES -.->|Offline Fallback| FALLBACK
    end

    subgraph RetrievalEngine["Unified Search & Retrieval Engine"]
        RRF["Reciprocal Rank Fusion (RRF Algorithm, k=60)"]
        ES --> RRF
        CHUNKS -->|Cosine Distance <=>| RRF
    end

    subgraph PresentationLayer["Interactive Editorial Frontend (Next.js 14)"]
        UI_EXPLORE["/explore (Search & Discovery)"]
        UI_DOC["/documents/[id] (Multi-Modal Viewer + Framework Card)"]
        UI_GOVERN["/assessments (Governance & Diagnostic Registry)"]
        UI_GRAPH["/connections (Knowledge Graph Network)"]
        UI_CURATE["/curate (HITL Curation Queue)"]
        RRF --> UI_EXPLORE
        ASSESS --> UI_DOC
        ASSESS --> UI_GOVERN
        GRAPH --> UI_GRAPH
    end
```

---

## ⚡ Key Technical Capabilities

### 1. Multi-Tenant Security & Access Governance
- Strict tenant isolation across institutions with `TenantContext` and `SecurityScope`.
- **Mandatory Non-Public Default Rule**: Unclassified or newly ingested assets **never default to public**. They strictly default to `RESTRICTED` access, `UNVERIFIED` status, and `RESTRICTED_RIGHTS_RESERVED` licensing.
- Authenticated proxy streaming for sensitive audio and document scans.

### 2. Dual-Engine Hybrid Retrieval (RRF)
- Semantic vector similarity calculated via native `pgvector` cosine distance (`<=>` operator on 768-dim float32 vectors).
- Lexical sparse keyword matching via Elasticsearch BM25 (with seamless in-database full-text search fallback).
- **Reciprocal Rank Fusion (RRF)**:
  $$\text{RRF Score}(d) = \sum_{m \in \{\text{semantic}, \text{keyword}\}} \frac{w_m}{k + r_m(d)}$$
  *(where $k = 60$, dynamically normalized to preserve both deep semantic resonance and exact keyword hits).*

### 3. Transactional Outbox Pattern
- Guarantees zero lost updates or inconsistent search states. Document lifecycle events (`DOCUMENT_CREATED`, `DOCUMENT_UPDATED`, `DOCUMENT_DELETED`) are written inside the same ACID transaction as the database write.
- Monotonic version guards ensure out-of-order background events cannot overwrite newer data.

### 4. International Canonical Metadata Standards
- Decoupled ingest models supporting bi-directional conversion to:
  - **Dublin Core (DCMI 15 Elements)**: Serializes to JSON-LD and OAI-PMH compliant `<oai_dc:dc>` XML.
  - **MODS 3.7**: Library of Congress hierarchical bibliographic schema.
  - **Europeana Data Model (EDM)**: Open cultural heritage interchange model.

---

## 🛠️ Tech Stack

- **Backend**: Python 3.11, FastAPI, Pydantic v2, SQLAlchemy 2.0 (AsyncIO), Alembic, Asyncpg, Pytest.
- **Database & Vectors**: PostgreSQL 16, `pgvector` (0.7+), JSONB, Hierarchical Relational Graph.
- **Search & Indexing**: Elasticsearch 8.x / OpenSearch, PostgreSQL Full-Text Search fallback, Reciprocal Rank Fusion.
- **AI & Embeddings**: Google Gemini API (`gemini-embedding-001`, 768-dim vectors), `gemini-flash-lite`.
- **Storage Layer**: Local filesystem vault (streaming with in-flight SHA-256 fixity audits) + AWS S3 / MinIO provider.
- **Frontend**: Next.js 14 (App Router), React 18, TypeScript, Lucide Icons, Editorial Design System (`Newsreader`, `Inter`, `JetBrains Mono`).
- **Deployment**: Docker, Docker Compose, Vercel, Railway.

---

## 🚀 Quickstart & Local Setup

### 1. Prerequisites
- Python 3.11+
- Node.js 18+ and npm
- PostgreSQL 16 with `pgvector` (or Docker)
- Google Gemini API Key

### 2. Clone and Configure
```bash
git clone https://github.com/Sujay-korde/intelligent-historical-archive.git
cd intelligent-historical-archive

# Configure environment
cp .env.example .env
```

Ensure `.env` contains your Gemini API key and PostgreSQL URL:
```ini
DATABASE_URL="postgresql+asyncpg://postgres:postgres@localhost:5432/historical_archive"
DATABASE_SYNC_URL="postgresql://postgres:postgres@localhost:5432/historical_archive"
GEMINI_API_KEY="your-gemini-api-key"
EMBEDDING_PROVIDER="gemini"
EMBEDDING_MODEL="gemini-embedding-001"
EMBEDDING_DIMENSION=768
STORAGE_BACKEND="local"
```

### 3. Backend Setup
```bash
# Create and activate virtual environment
python -m venv .venv
.\.venv\Scripts\Activate.ps1   # Windows PowerShell
# source .venv/bin/activate    # Linux / macOS

# Install dependencies
pip install -r backend/requirements.txt

# Run database migrations
alembic upgrade head

# Start FastAPI server
uvicorn backend.app.main:app --host 127.0.0.1 --port 8000 --reload
```

### 4. Frontend Setup
```bash
cd frontend
npm install

# Start Next.js development server
npm run dev
```

### 5. Open in Your Browser
- **Next.js Web Console**: [http://localhost:3000](http://localhost:3000)
- **Frameworks Governance Dashboard**: [http://localhost:3000/assessments](http://localhost:3000/assessments)
- **Archive Search & Discovery**: [http://localhost:3000/explore](http://localhost:3000/explore)
- **Knowledge Graph Network**: [http://localhost:3000/connections](http://localhost:3000/connections)
- **FastAPI OpenAPI Swagger**: [http://localhost:8000/api/v1/docs](http://localhost:8000/api/v1/docs)

---

## ☁️ Deployment

### Vercel Deployment (Frontend)
The Next.js frontend is configured for seamless deployment on Vercel:

```bash
cd frontend
npx vercel
```
Set the following environment variable in your Vercel Project Settings so Next.js `/api/*` rewrites proxy to your hosted FastAPI backend:
```ini
BACKEND_INTERNAL_URL=https://your-backend-api-url.com/api/:path*
```
*(Optionally set `NEXT_PUBLIC_API_URL=https://your-backend-api-url.com` to call the backend directly from the browser.)*

### Containerized Deployment (Docker Compose)
To spin up PostgreSQL with `pgvector`, the FastAPI backend, and Next.js frontend together:
```bash
docker-compose up --build -d
```

---

## 🧪 Test Suite

Execute the comprehensive automated test suite across unit, security, migration, and integration tests:

```bash
.venv\Scripts\pytest -v
```

**Results: `114 passed, 1 skipped in 37.93s`**
- Tenancy isolation and RBAC security tests (`tests/test_security_tenancy.py`)
- BagIt extraction and manifest validation tests (`tests/test_batch_ingestion.py`)
- Canonical metadata normalizer & export tests (`tests/test_canonical_metadata.py`)
- Search outbox, pgvector cosine, and RRF ranker tests (`tests/test_processing_and_search.py`)
- Analytical frameworks and rubric gating tests (`tests/test_cultural_and_assessments.py`)

---

## 📜 Key API Endpoints

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `POST` | `/api/v1/search` | Unified hybrid vector + keyword search with RRF ranking |
| `GET` | `/api/v1/documents` | Paginated document listing with metadata and access filtering |
| `GET` | `/api/v1/documents/{id}` | Complete document record, chunks, and media metadata |
| `GET` | `/api/v1/assessments/frameworks` | Registered analytical frameworks (PRUTL, PASSIONIT, etc.) |
| `GET` | `/api/v1/assessments/runs` | Archive-wide assessment runs with status and score filtering |
| `GET` | `/api/v1/assessments/documents/{id}`| Multi-framework evaluations, dimensions, and audit reviews |
| `POST` | `/api/v1/assessments/runs` | Trigger gated assessment evaluation on a document |
| `POST` | `/api/v1/assessments/runs/{id}/review`| Record human-in-the-loop review (`APPROVED`, `FLAGGED`) |
| `GET` | `/api/v1/graph` | Knowledge graph nodes (entities) and edges (relationships) |
| `POST` | `/api/v1/batches/upload` | Ingest custodial BagIt or JSON manifest package |
| `GET` | `/api/v1/health` | Comprehensive health probe (PostgreSQL, pgvector, storage) |

---

## ⚖️ Research Integrity & Citation

This implementation enforces a strict **Refusal to Fabricate** policy:
- No artificial scores or placeholder dimensions are generated.
- If primary evidence is unverified or an anachronism is detected, the assessment status is flagged as `BLOCKED` with `aggregate_score = null`.
- Project adaptations are strictly labeled as `[Project-specific adaptation]` in compliance with scholarly standards.

If you cite or build upon this research architecture:
```bibtex
@software{intelligent_knowledge_archive_2026,
  author = {Sujay Korde},
  title = {Intelligent Historical Archive: AI-Powered Historical Metadata Management & Analytical Framework Implementation},
  year = {2026},
  url = {https://github.com/Sujay-korde/intelligent-historical-archive}
}
```

---

## 📄 License
This project is licensed under the MIT License — see the [LICENSE](LICENSE) file for details.
