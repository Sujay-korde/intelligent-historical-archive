# Framework Interaction Model
## Inter-Framework Dynamics, Layered Architecture, and Technical Feasibility
**Document Reference:** `docs/FRAMEWORK_INTERACTION_MODEL.md`  
**Classification:** Systems Architecture & Integration Specification  
**Project Integration:** AI-Powered Historical Metadata Management & Intelligent Knowledge Archive  
**Version:** 1.0.0  
**Last Updated:** November 2026  

---

## Executive Summary

A critical engineering failure in multi-framework systems is **role ambiguity and overlapping responsibilities**. When frameworks compete to answer the same question, evaluations become contradictory, unmaintainable, and computationally redundant.

This document formally defines the **Framework Interaction Model** governing **PASSIONIT**, **PRUTL**, **KALKI**, and **AIDHARMA**. It establishes:
1. A strict **Four-Tier Architectural Hierarchy** ensuring orthogonal responsibilities.
2. The mathematical **Inter-Framework Dependency and Gating Functions**.
3. A consolidated **Comparative Analysis Matrix**.
4. The **End-to-End Archival Evaluation Pipeline**.
5. A comprehensive **Technical Feasibility and Integration Assessment** for our PostgreSQL, FastAPI, pgvector, and Next.js stack.

---

## 1. The Four-Tier Architectural Hierarchy

To prevent functional overlap, each framework is anchored to a distinct architectural layer and scope of analysis:

```
┌─────────────────────────────────────────────────────────────────────────────┐
│  LAYER 4: META-GOVERNANCE LAYER                                             │
│  AIDHARMA: AI Ethics, Algorithmic Curation Integrity & Cultural Sovereignty │
│  Scope: LLM prompts, embeddings, anti-hallucination, sacred data gating.     │
└─────────────────────────────────────┬───────────────────────────────────────┘
                                      │ Gates & Audits AI Extraction
┌─────────────────────────────────────▼───────────────────────────────────────┐
│  LAYER 3: MACRO-HISTORICAL DYNAMICS LAYER                                   │
│  KALKI: Longitudinal Significance, Epochal Transformation & Crisis Reset   │
│  Scope: Civilizational turning points, causal knowledge graph influence.    │
└─────────────────────────────────────▲───────────────────────────────────────┘
                                      │ Bounded by Authenticity
┌─────────────────────────────────────┴───────────────────────────────────────┐
│  LAYER 1: MICRO-EPISTEMIC LAYER                                             │
│  PRUTL: Provenance, Physical Authenticity & Moral/Axiological Orientation   │
│  Scope: Individual document folios, media fixity, SVT-18 anti-forgery audit.│
└─────────────────────────────────────┬───────────────────────────────────────┘
                                      │ Ingested via Managed Pipelines
┌─────────────────────────────────────▼───────────────────────────────────────┐
│  LAYER 2: MESO-OPERATIONAL LAYER                                            │
│  PASSIONIT: Archival Lifecycle Maturity & Institutional Stewardship         │
│  Scope: Ingestion batches, repository standards (OAIS), 28 process areas.   │
└─────────────────────────────────────────────────────────────────────────────┘
```

### Orthogonal Responsibility Allocation

| Framework | Target Question | Architectural Scope | Primary Entity | Failure Mode Guarded Against |
| :--- | :--- | :--- | :--- | :--- |
| **PRUTL** | *Is this specific historical record authentic, uncorrupted, and trustworthy?* | **Micro** (Record / Folio) | `Document`, `DocumentMediaAsset` | Forged documents, stolen artifacts, severed provenance. |
| **PASSIONIT**| *Is the collection managed with operational rigor, standards, and sustained care?* | **Meso** (Collection / Batch) | `CollectionBatch`, `Institution` | Repository decay, digital obsolescence, unmapped metadata. |
| **KALKI** | *Did the event or text fundamentally transform human society and historical trajectory?*| **Macro** (Epoch / Historical Event) | `Relationship` (Graph), Historical Era | Flat historiography where trivial memos equal declarations of independence. |
| **AIDHARMA** | *Are our AI models and extraction algorithms acting with truth, duty, and cultural respect?*| **Meta** (AI Engine & Algorithmic Guardrails) | `DocumentChunk`, `DocumentMetadata.ai_metadata` | AI hallucinations, colonial bias, sacred desecration, semantic flattening. |

---

## 2. Mathematical Inter-Framework Dependencies & Gating

The four frameworks do not execute in isolation; their mathematical outputs constrain and gate one another.

```mermaid
flowchart TD
    subgraph Ingestion["1. Ingestion & Ingestion Governance"]
        PASS["PASSIONIT: Batch & Pipeline Audit"]
        AID_GATE["AIDHARMA: Modality & Cultural Gating"]
    end

    subgraph RecordAuth["2. Record Authentication"]
        PRUTL["PRUTL: SVT-18 & Epistemic Trust (ATI)"]
    end

    subgraph Enrichment["3. AI Enrichment & Graph Building"]
        AID_FAITH["AIDHARMA: Faithfulness & Grounding (ADSS)"]
        GRAPH["Knowledge Graph & Relation Extraction"]
    end

    subgraph HistoricalSignificance["4. Macro-Historical Analysis"]
        KALKI["KALKI: Epochal Shift Index (ESI)"]
    end

    PASS -->|"Validates Ingest Pipeline"| AID_GATE
    AID_GATE -->|"Modality Approved"| PRUTL
    PRUTL -->|"Trust Gate: ATI >= 50.0"| AID_FAITH
    PRUTL -.->|"Fails Forgery Check"| BLOCKED["EXECUTION BLOCKED"]
    AID_FAITH -->|"Faithfulness >= 0.80"| GRAPH
    GRAPH --> KALKI
    PRUTL -->|"ATI Bounding Coefficient"| KALKI
```

### Formal Gating Theorems

#### 1. The Authenticity Bounding Theorem (PRUTL $\to$ KALKI)
A historical record cannot be credited with authentic epochal transformation if the document itself is forged or epistemically unreliable.
$$\text{ESI}_{\text{certified}}(d) = \text{ESI}_{\text{raw}}(d) \cdot \left(\frac{\text{ATI}(d)}{100}\right)$$
- If document authenticity is contested ($\text{ATI} = 20.0$), an apparent "revolutionary decree" has its certified historical shift discounted by 80%, reclassifying it as *Historical Propaganda or Forgery Analysis* rather than genuine political transformation.

#### 2. The Algorithmic Gating Theorem (AIDHARMA $\to$ PASSIONIT & Search)
No automated AI metadata extraction can advance a collection's PASSIONIT Innovating score ($I$) if it breaches AIDHARMA ethical guardrails:
$$\text{Score}_{\text{Innovating}}(C) = \text{Score}_{\text{raw}}(C) \cdot \mathbb{I}\left(\min_{d \in C} \text{ADSS}(d) \ge 75.0\right)$$
- If an AI model hallucinates or desecrates sacred material ($P_{\text{sacred}} = 1$), the Innovating maturity level drops to 0, and indexing is suspended.

#### 3. The Modality Alignment Theorem (PASSIONIT $\to$ AIDHARMA)
The PASSIONIT Scoping dimension ($S$) dictates the required AIDHARMA evaluation modality:
$$\text{Modality}(d) = 
\begin{cases} 
\text{Musicological Analysis (Raga/Tala)} & \text{if } d.\text{record\_type} = \text{'audio'} \land d.\text{cultural\_tradition} = \text{'Carnatic'}, \\
\text{Choreographic Semiotics} & \text{if } d.\text{analysis\_type} = \text{'dance\_movement'}, \\
\text{Standard OCR Transcription} & \text{otherwise.}
\end{cases}$$
- Prevents applying speech-to-text models to classical instrumental performances.

---

## 3. Consolidated 4-Framework Comparison Matrix

| Dimension / Aspect | PRUTL | PASSIONIT | KALKI | AIDHARMA |
| :--- | :--- | :--- | :--- | :--- |
| **Origin & Lineage** | Dr. Prakash Sharma (Sanatan Labs) `[Officially documented]` | Dr. Prakash Sharma (Ph.D. / PCOMBINATOR) `[Officially documented]` | Dr. Prakash Sharma (Kalki Museum) `[Officially documented]` | Dr. Prakash Sharma (Sanatan Labs) `[Officially documented]` |
| **Primary Meaning in Archive** | Record-level authenticity, provenance fidelity, and moral polarity. | Collection-level operational maturity, stewardship, and lifecycle standards. | Longitudinal historical significance, epochal shifts, and crisis navigation. | AI ethics, anti-hallucination guardrails, and cultural sovereignty. |
| **Architectural Layer** | Micro (Item/Record) | Meso (Collection/Batch) | Macro (Epoch/Event Graph) | Meta (AI Model & Pipeline) |
| **Target Question** | *Can this specific folio/recording be trusted?* | *Is this repository managed sustainably and rigorously?* | *Did this event permanently reset the civilizational trajectory?* | *Is our AI acting with truthfulness, non-harm, and respect?* |
| **Core Dimensions / Pillars** | Peace, Respect, Unity, Trust, Love (+ Dual Polarity) | Probing, Acting, Scoping, Setting, Innovating, Owning, Nurturing | Knowledge, Action, Leadership, Karma/Justice, Integrity | Satya, Ahimsa, Asteya, Swadharma, Aparigraha |
| **Associated Diagnostic Tools** | **SVT-18**, **SVT-16**, **Satyagraha** | **28 Process Areas**, CMM Levels 0–5 | **Satyagraha**, Temporal Inflection Detection | **Faithfulness NLI**, Sacred Data Gating |
| **Mathematical Formulation** | Dual-Polarity Vector Aggregation & Dempster-Shafer BPA | Capability Maturity Aggregation modulated by Shannon Entropy | Graph Centrality (Katz/PageRank) $\times$ Power-Law Temporal Resonance | Faithfulness Entailment $\times$ Attribution Coverage $\times$ Sacred Penalty |
| **Key Output Metric** | Archival Trust Index ($\text{ATI} \in [0, 100]$) | Archival Maturity Index ($\text{AMI} \in [0, 100]$) | Epochal Shift Index ($\text{ESI} \in [0, 100]$) | AIDHARMA Stewardship Score ($\text{ADSS} \in [0, 100]$) |
| **Hard Gating Rule** | SVT-18 Check 10 fail $\to \text{ATI} = 0$ (Forgery) | Completeness $< 85\% \to$ Block Public Index | $\text{ATI} < 50 \to$ ESI Discounted (Propaganda) | Hallucination $> 20\% \lor P_{\text{sacred}} = 1 \to$ Abort Ingest |
| **Primary Database Target** | `documents`, `media_assets` | `collection_batches`, `institutions` | `relationships`, `entities` | `document_chunks`, `ai_metadata` |
| **Human Review Gating (HITL)** | Mandatory if SVT-18 pass ratio $< 0.80$ | Mandatory during annual institutional self-audit | Mandatory if $\text{ESI} > 80.0$ (High Significance) | Mandatory if Faithfulness $F_{\text{faith}} < 0.80$ |
| **Epistemological Status** | Officially documented concepts; Project-adapted math | Officially documented 7D/28PA; Project-adapted math | Officially documented pillars; Project-adapted math | Officially documented axioms; Project-adapted math |

---

## 4. End-to-End Archival Evaluation Pipeline Architecture

```mermaid
sequenceDiagram
    autonumber
    actor Curator as Archival Curator / Ingestion Engineer
    participant Ingest as Ingestion Service (FastAPI)
    participant PASS as PASSIONIT Evaluator
    participant AID as AIDHARMA Guardrail Engine
    participant PRUTL as PRUTL Engine (SVT-18)
    participant AI as Gemini 1.5 Flash & pgvector
    participant KALKI as KALKI Graph Engine
    participant DB as PostgreSQL 16 + JSONB

    Curator->>Ingest: Submit Archival Batch (Manifest + Media)
    Ingest->>PASS: Audit Batch Setup (Probing, Scoping, OAIS)
    PASS-->>Ingest: Maturity Level Approved (Level >= 3)
    
    Ingest->>AID: Verify Media Modality & Cultural Rights
    AID-->>Ingest: Modality Validated (e.g. Carnatic Music Analysis)
    
    Ingest->>PRUTL: Execute Ingest Screening (SVT-16 & Checksums)
    PRUTL-->>Ingest: Checksums Verified, Source Authentic
    
    Ingest->>AI: Trigger Semantic Chunker & Entity Extraction
    AI-->>AID: Extracted Chunks, Entities, and Embeddings
    
    AID->>AID: Compute Faithfulness NLI & Sacred Data Check
    alt Faithfulness Breach or Sacred Violation
        AID->>DB: Quarantine Record (status='RESTRICTED', gate='FAILED')
        AID->>Curator: Queue in /curate (AIDHARMA Violation)
    else Ethically Grounded
        AID->>DB: Persist Validated Entities & Vectors
        DB->>PRUTL: Execute Full SVT-18 Epistemic Audit
        PRUTL-->>DB: Persist ATI & Uncertainty Intervals
        DB->>KALKI: Update Causal Graph & Calculate ESI
        KALKI-->>DB: Persist Epochal Shift Index & Relationships
        DB->>Curator: Signal Ingestion & Assessment Complete
    end
```

---

## 5. Technical Feasibility & System Integration Assessment

### 5.1. Integration with Existing PostgreSQL Schema
The repository’s existing migration `database/migrations/versions/005_cultural_assessments.py` already provisions the foundational tables:
- `assessment_frameworks`
- `assessment_rubrics`
- `assessment_runs`
- `assessment_dimension_results`
- `assessment_reviews`
- `metadata_reviews`

#### Required Schema Extensions (Recommended for Implementation Phase)
No tables need deletion. The existing JSONB structures naturally accommodate the mathematical specifications:
1. **`assessment_dimension_results.evidence_snippets` (JSONB):** Stores evidential quotations, byte ranges, confidence factors $c_i$, and polarities (`POSITIVE` vs `NEGATIVE`).
2. **`assessment_runs.evaluation_summary` (JSONB / Text):** Stores structured uncertainty intervals $[S_{\text{low}}, S_{\text{high}}]$ and SVT-18 pass counts.
3. **`collection_batches` & `institutions`:** Add foreign key linkage to `assessment_runs` so PASSIONIT batch-level evaluations can be registered directly.

### 5.2. Integration with AI Processing & Ingestion Engine
- **PyMuPDF & Tesseract OCR (`processing/`):** Output feeds directly into PRUTL SVT-18 Checks 1–6 (material and paleographic checks).
- **Gemini Flash LLM Chunker (`ai/`):** Outputs are intercepted by the AIDHARMA validator before committing to `document_chunks`.
- **pgvector Cosine Distance (768-dim):** Used directly by the contradiction detection engine to compute semantic divergence between conflicting historical accounts.
- **Elasticsearch BM25 & RRF (`backend/app/services/search_service.py`):** Integrates the composite Archival Trust Index ($\text{ATI}$) into search ranking boosts:
$$\text{Score}_{\text{final}}(q, d) = \text{RRF}(q, d) \cdot \left(0.7 + 0.3 \cdot \frac{\text{ATI}(d)}{100}\right)$$

### 5.3. Frontend Integration (Next.js 14)
- **`/documents/[id]`:** Embeds an **Analytical Framework Inspection Drawer** displaying the 4-Framework Radar Chart, SVT-18 checklist status, and uncertainty error bars.
- **`/curate`:** Already implemented HITL queue (`frontend/app/curate/page.tsx`) seamlessly handles human-review gating for disputed assessments.
- **`/connections`:** Visualizes KALKI epochal hubs with proportional node sizing driven by the Epochal Shift Index ($\text{ESI}$).

---

## 6. Execution Gating Summary: From "BLOCKED" to Production

Currently, all four frameworks are correctly initialized in the database as:
`is_enabled = False`, `status = 'BLOCKED_AWAITING_OFFICIAL_RUBRIC'`.

### Path to Production Enablement
1. **Phase 1 (Complete):** Formalization of mathematical definitions and scientific specifications (this document suite).
2. **Phase 2 (Author Alignment):** Submit Author Clarification Logs to Dr. Prakash Sharma to validate weights, parameters, and canonical acronym expansions.
3. **Phase 3 (Rubric Registration):** Execute `AssessmentService.register_rubric()` with the approved JSON schemas for PRUTL-v1.0, PASSIONIT-v1.0, KALKI-v1.0, and AIDHARMA-v1.0.
4. **Phase 4 (Benchmark Calibration):** Run automated test suite against the 100-document historical benchmark.
5. **Phase 5 (Activation):** Update `assessment_frameworks.is_enabled = True` and transition status to `ACTIVE_PRODUCTION`.
