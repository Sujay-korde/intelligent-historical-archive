# PASSIONIT Framework Specification
## Archival Lifecycle Maturity, Institutional Stewardship, and Operational Excellence
**Document Reference:** `docs/PASSIONIT_SPECIFICATION.md`  
**Classification:** Research Specification & Mathematical Model  
**Ecosystem Author:** Dr. Prakash Sharma (PCOMBINATOR / PASSION Framework / Sanatan Labs)  
**Project Integration:** AI-Powered Historical Metadata Management & Intelligent Knowledge Archive  
**Version:** 1.0.0-draft  
**Last Updated:** November 2026  

---

## Executive Summary & Epistemological Stance

The **PASSIONIT Framework** (derived from the **PASSION Framework** developed by Dr. Prakash Sharma in his doctoral research and enterprise incubation programs) is operationalized within our Intelligent Knowledge Archive as the **Archival Lifecycle Maturity and Institutional Excellence Assessment Engine**. 

While individual records are verified for evidential veracity by **PRUTL**, an archive cannot function sustainably without systematic collection stewardship, sound ingestion pipelines, standards alignment, and continuous community nurturing. PASSIONIT evaluates the **operational, custodial, and methodological health** of collections, batches, and custodial institutions across **7 Dimensions** and **28 Process Areas**.

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                    PASSIONIT 7-DIMENSION ARCHITECTURE                       │
├───────────────┬─────────────────────────────────────────────────────────────┤
│ P: Probing    │ Archival Discovery, Dark Archive Identification, Gap Mining │
│ A: Acting     │ Active Preservation, Digital Capture, Pipeline Ingestion    │
│ S: Scoping    │ Schema Formalization, Controlled Vocabularies, Collection   │
│ S: Setting    │ Standards Compliance (OAIS/Dublin Core/BagIt), Benchmarking │
│ I: Innovating │ AI-Enrichment, Multi-Modal Analysis, Knowledge Graph Linkage│
│ O: Owning     │ Custodial Accountability, Rights Transparency, Provenance   │
│ N: Nurturing  │ Sustained Curation, Public Access, Inter-Generational Care  │
└───────────────┴─────────────────────────────────────────────────────────────┘
```

### Research Integrity Taxonomy Key
- `[Officially documented]`: Canonical definitions from Dr. Prakash Sharma’s published framework (e.g., 7 Dimensions, 28 Process Areas).
- `[Source-derived interpretation]`: Deductions from PCOMBINATOR audit methodologies and startup/institution operational assessment practices.
- `[Project-specific adaptation]`: Custom adaptation to OAIS ISO-14721 standards, batch/institution PostgreSQL schemas, and mathematical maturity scoring.
- `[Unverified]`: Process area weight distributions and aggregation coefficients awaiting explicit author sign-off.

---

## 1. Purpose Within the Historical Archive

1. **Collection Lifecycle Governance `[Source-derived interpretation]`:** Ingesting historical data is not a one-off database insert. It requires assessing whether a collection possesses ongoing institutional backing, regular integrity scans, and adequate descriptive depth.
2. **Batch & Institutional Benchmarking `[Project-specific adaptation]`:** Evaluates institutional repositories (e.g., Library of Congress, Internet Archive, State Archives, Universities) and incoming `collection_batches` to quantify their preservation readiness and metadata reliability.
3. **Pipeline Bottleneck Identification `[Project-specific adaptation]`:** Pinpoints operational weaknesses in the ingestion and enrichment pipeline (e.g., weak OCR verification, unmapped subjects, missing rights licenses).

---

## 2. Analytical Scope and Responsibilities

- **Level of Granularity:** Collection, Ingestion Batch, and Institutional Entity Level (`collection_batches`, `institutions`, aggregated across `documents`).
- **Core Responsibility:** Measuring the *operational maturity, procedural rigor, stewardship sustainability, and technical completeness* of historical collections.
- **Architectural Separation:**
  - *Does NOT* verify the micro-epistemic truth or anti-forgery of an individual folio (responsibility of **PRUTL**).
  - *Does NOT* determine the macro-epochal historical legacy or civilizational turning point (responsibility of **KALKI**).
  - *Does NOT* enforce ethical boundaries on AI models or LLM token prompts (responsibility of **AIDHARMA**).

---

## 3. Inputs and Required Archival Evidence

PASSIONIT assessments draw from both system-level telemetry and archival metadata:

| Input Category | Schema Field / Source | Required Verifiable Evidence |
| :--- | :--- | :--- |
| **Institutional Lineage** | `institutions.slug`, `institutions.name`, `institutions.verified_domain` | Verified institutional identity, registered repository identifier (e.g., ROR, ISNI). |
| **Batch Ingestion Manifest** | `collection_batches.total_records`, `collection_batches.status` | Checksummed BagIt manifest (`manifest-sha256.txt`), complete file inventory. |
| **Metadata Completeness** | `document_metadata.is_complete`, `completeness_score` | Proportion of mandatory canonical fields populated (title, creator, date, rights, language). |
| **Processing Pipeline Logs** | `processing_jobs.stage`, `processing_jobs.error_log` | Error-free execution of PyMuPDF text parsing, Tesseract OCR, and Gemini chunking. |
| **Rights Transparency** | `documents.rights_statement`, `documents.license` | Standardized rights classification compliant with RightsStatements.org or Creative Commons. |

---

## 4. Dimensions and 28 Process Areas

The 7 Dimensions of PASSIONIT `[Officially documented]` are mapped to 28 specific Archival Process Areas `[Project-specific adaptation of 28 Process Areas]`:

### Dimension 1: Probing (P) `[Officially documented]`
*Exploration of root challenges, uncovering forgotten archives, and identifying historical knowledge gaps.*
- **PA 1.1 — Dark Archive Discovery:** Systematic identification of uncatalogued, non-digitized, or endangered archival holdings.
- **PA 1.2 — Historiographical Gap Analysis:** Auditing collections to identify missing historical perspectives, marginalized voices, or underrepresented periods.
- **PA 1.3 — Source Materiality Audit:** Pre-ingestion inspection of physical media degradation, acidity, audio-tape decay, or photographic fading.
- **PA 1.4 — Ingestion Requirements Discovery:** Technical discovery of legacy file formats, encodings, and required extraction tools.

### Dimension 2: Acting (A) `[Officially documented]`
*Decisive operational execution, high-fidelity capture, and active digital preservation.*
- **PA 2.1 — Digitization Execution:** Adherence to ISO/FADGI imaging guidelines (optical resolution, color calibration, uncompressed master TIFF/WAV).
- **PA 2.2 — Automated Pipeline Ingestion:** Reliable extraction via multi-format routers (PDF, OCR, Audio, Video, IIIF).
- **PA 2.3 — Checksum & Fixity Verification:** Continuous cyclic SHA-256 fixity audits ensuring bit-level integrity over time.
- **PA 2.4 — Error Recovery & Resilience:** Robust handling of failed ingestion jobs without data corruption or orphan records.

### Dimension 3: Scoping (S) `[Officially documented]`
*Setting clear structural boundaries, metadata schema formalization, and taxonomic mapping.*
- **PA 3.1 — Canonical Schema Mapping:** Accurate translation from disparate schemas (MARC21, Dublin Core, MODS, EAD) into canonical storage.
- **PA 3.2 — Temporal & Spatial Boundaries:** Formal normalization of uncertain dates (ISO 8601 interval, BCE/CE, circa markers) and coordinates.
- **PA 3.3 — Controlled Vocabulary Alignment:** Linking subjects, professions, and genres to standardized authorities (Library of Congress Subject Headings, Getty AAT, Wikidata).
- **PA 3.4 — Collection Boundary Definition:** Clear scoping of collection provenance to prevent contaminated cross-collection mixing.

### Dimension 4: Setting (S) `[Officially documented]`
*Establishing operational benchmarks, standards compliance, and performance metrics.*
- **PA 4.1 — OAIS ISO 14721 Compliance:** Structuring data flows into Open Archival Information System packages (SIP, AIP, DIP).
- **PA 4.2 — SLA & Indexing Throughput:** Enforcing latency and performance benchmarks for ingestion, vector generation, and search indexing.
- **PA 4.3 — Metadata Completeness Standards:** Setting strict numeric completeness floors (e.g., minimum 85% completeness for public indexing).
- **PA 4.4 — Preservation Auditing:** Scheduled auditing of storage tiers (Hot PostgreSQL $\to$ Warm Elasticsearch $\to$ Cold Object Storage).

### Dimension 5: Innovating (I) `[Officially documented]`
*Deploying cutting-edge AI, multi-modal analysis, and dynamic knowledge graph generation.*
- **PA 5.1 — Multi-Modal Deep Analysis:** Distinguishing speech transcription from musicological raga analysis; choreographic mudra recognition in manuscripts.
- **PA 5.2 — Semantic Entity & Relation Extraction:** Automated extraction of typed entities (Person, Place, Organization, Event) via Gemini Flash.
- **PA 5.3 — Dynamic Knowledge Graph Construction:** Automated discovery of implicit historical relationships across disparate documents.
- **PA 5.4 — Hybrid Vector Search:** Combining dense 768-dim embeddings with sparse BM25 lexical match via Reciprocal Rank Fusion (RRF).

### Dimension 6: Owning (O) `[Officially documented]`
*Accountability, institutional stewardship, governance, and transparent access rights.*
- **PA 6.1 — Custodial Lineage Transparency:** Complete attribution of donating archives, accession dates, and custodial chain-of-title.
- **PA 6.2 — Rights Governance:** Strict enforcement of public, restricted, confidential, or embargoed access controls.
- **PA 6.3 — Intellectual Property & License Clarity:** Legally unambiguous licensing and public domain certifications.
- **PA 6.4 — Security & Tenancy Isolation:** Cryptographic multi-tenant separation preventing unauthorized leaks across institutions.

### Dimension 7: Nurturing (N) `[Officially documented]`
*Cultivating sustained access, human curation, community engagement, and trans-generational preservation.*
- **PA 7.1 — Human-in-the-Loop (HITL) Curation:** Active review, correction, and sign-off on automated AI annotations via `/curate` portal.
- **PA 7.2 — Public Discoverability & Open Access:** Providing responsive Next.js exploration interfaces for scholars, students, and citizens.
- **PA 7.3 — Community Feedback & Correction Loop:** Mechanisms for external subject-matter experts to propose provenance corrections.
- **PA 7.4 — Long-Term Sustainability Strategy:** Multi-decade institutional commitment to format migrations and permanent preservation.

---

## 5. Logical and Mathematical Evaluation Methodology `[Project-specific adaptation]`

PASSIONIT evaluates maturity on a multi-tiered **Capability Maturity Model (CMM)** scale combined with **Shannon Entropy-based Completeness Weighting**.

### 5.1. Maturity Level Scale (0 to 5)
Each of the 28 Process Areas is evaluated on a discrete 5-level maturity scale:
- **Level 0 (Absent):** Process is not performed; data is completely absent.
- **Level 1 (Ad-Hoc / Initial):** Performed informally without standardized documentation or consistency.
- **Level 2 (Repeatable / Managed):** Basic procedural consistency; basic metadata present.
- **Level 3 (Defined / Standardized):** Formally documented, validated against schemas (Dublin Core / BagIt), automated ingestion.
- **Level 4 (Quantitatively Managed):** Monitored with automated metrics, fixity verification, and automated completeness scores.
- **Level 5 (Optimizing / Adaptive):** Continuous AI-driven enrichment, dynamic knowledge graph linking, multi-modal integration.

### 5.2. Mathematical Aggregation Model

Let $P_{d,j} \in [0, 5]$ be the maturity rating of Process Area $j \in \{1, 2, 3, 4\}$ under Dimension $d \in \{1, \dots, 7\}$.

#### 1. Dimension Maturity Score
$$D_d = \frac{1}{4} \sum_{j=1}^{4} P_{d,j}$$
Where $D_d \in [0, 5]$.

The normalized percentage score for dimension $d$ is:
$$\hat{D}_d = \left(\frac{D_d}{5.0}\right) \times 100$$

#### 2. Entropy-Weighted Metadata Completeness Modulation
Let $H(M)$ be the normalized Shannon information entropy of the metadata fields across collection $C$:
$$H(M) = -\frac{1}{\log(K)} \sum_{k=1}^{K} p_k \log(p_k)$$
Where $p_k$ is the populated ratio of field $k$ across the collection, and $K$ is the number of mandatory canonical metadata fields. If metadata is uniformly missing or empty, $H(M) \to 0$.

#### 3. Overall Archival Maturity Index (AMI)
$$\text{AMI}(C) = \left(\sum_{d=1}^{7} \beta_d \hat{D}_d\right) \cdot \left(0.5 + 0.5 \cdot H(M)\right)$$
Where:
- $\beta_d$ is the weight of Dimension $d$, with $\sum_{d=1}^{7} \beta_d = 1.0$.
- The entropy factor ensures that high procedural scores cannot mask fundamentally vacant metadata.

---

## 6. Scoring Scale, Weights, and Formulas `[Project-specific adaptation]`

> [!IMPORTANT]
> The weights below represent a **Project-Specific Engineering Baseline** derived from archival systems architecture and CMMI maturity frameworks. They are unverified until confirmed by Dr. Sharma.

### Baseline Dimension Weights

| Dimension | Focus | Baseline Weight ($\beta_d$) | Sensitivity Range |
| :--- | :--- | :---: | :---: |
| **Probing (P)** | Archival discovery & gap analysis | **0.10** | $[0.08, 0.15]$ |
| **Acting (A)** | Digital preservation & pipeline fixity | **0.20** | $[0.15, 0.25]$ |
| **Scoping (S)** | Metadata schemas & controlled vocabularies | **0.15** | $[0.10, 0.20]$ |
| **Setting (S)** | Standards compliance (OAIS, SLAs) | **0.15** | $[0.10, 0.20]$ |
| **Innovating (I)** | AI extraction & knowledge graph | **0.15** | $[0.10, 0.20]$ |
| **Owning (O)** | Custodial governance & rights | **0.15** | $[0.10, 0.20]$ |
| **Nurturing (N)** | HITL curation & long-term care | **0.10** | $[0.08, 0.15]$ |

### PASSIONIT Maturity Tiers
- **Maturity Level 5 ($\text{AMI} \ge 85.0$):** *World-Class Digital Repository* (Equivalent to CoreTrustSeal certified repository).
- **Maturity Level 4 ($70.0 \le \text{AMI} < 85.0$):** *Institutional Production Archive* (Full OAIS compliance, active AI enrichment).
- **Maturity Level 3 ($55.0 \le \text{AMI} < 70.0$):** *Standard Archive* (Standardized metadata, ad-hoc AI features).
- **Maturity Level 2 ($40.0 \le \text{AMI} < 55.0$):** *Emerging Collection* (Incomplete schemas, missing fixity checks).
- **Maturity Level 1 ($\text{AMI} < 40.0$):** *Fragile / At-Risk Repository* (Significant metadata gaps, high risk of digital obsolescence).

---

## 7. Expected Outputs and Interpretations

Executing a PASSIONIT audit yields an operational scorecard stored in `assessment_runs` and `assessment_dimension_results`:

```json
{
  "framework_code": "PASSIONIT",
  "target_entity": "collection_batch_cultural_heritage_2026",
  "aggregate_score": 78.6,
  "maturity_level": 4,
  "dimension_breakdown": {
    "Probing": { "score": 75.0, "maturity": 3.75, "gaps_identified": 2 },
    "Acting": { "score": 85.0, "maturity": 4.25, "fixity_pass_rate": 1.0 },
    "Scoping": { "score": 80.0, "maturity": 4.0, "schema_alignment": 0.95 },
    "Setting": { "score": 75.0, "maturity": 3.75, "oais_compliance": 0.88 },
    "Innovating": { "score": 85.0, "maturity": 4.25, "graph_density": 0.42 },
    "Owning": { "score": 80.0, "maturity": 4.0, "rights_clearance": 1.0 },
    "Nurturing": { "score": 70.0, "maturity": 3.5, "hitl_review_pct": 0.65 }
  },
  "bottlenecks": [
    "Nurturing: Only 65% of AI-extracted entities have been reviewed by a human curator."
  ],
  "recommendations": [
    "Prioritize HITL queue clearance in /curate before publishing batch to external IIIF mirrors."
  ]
}
```

---

## 8. Evidence, Provenance, and Traceability Requirements

1. **Telemetry Traceability:** Each process area rating must point to empirical system logs (e.g., checksum fixity logs in `storage/`, Celery processing job execution metrics, or PostgreSQL query telemetry).
2. **Batch Audit Records:** When a batch ingestion completes, PASSIONIT metrics are serialized into `collection_batches.metadata` for archival transparency.
3. **Reproducibility:** Re-running the PASSIONIT evaluation against identical repository database states must yield identical scores within a tolerance of $\pm 0.01$.

---

## 9. Validation and Human-Review Requirements

- PASSIONIT is an **administrative diagnostic tool** intended for head archivists, technical directors, and repository auditors.
- Automated system audits must be complemented by annual institutional self-assessments to verify off-line physical security and legal governance.

---

## 10. Practical Project Data Examples

### Example: Verified Cultural Heritage Collection (`ingestion/cultural/dataset.py`)
- **Collection Scope:** 6 multi-modal records spanning Carnatic audio, Hindustani audio, Kathakali manuscripts, Bharatanatyam treatises, Chola Bronzes, and Mughal miniatures.
- **PASSIONIT Evaluation:**
  - *Probing (P = 85.0):* Identifies rare regional forms (Kathakali Attakkatha, lost-wax bronze casting) and addresses classical arts documentation gaps.
  - *Acting (A = 95.0):* Pristine SHA-256 fixity hashes for all media assets, high-res audio and PDF storage paths configured.
  - *Scoping (S = 90.0):* Canonical schema mappings complete, distinct handling of `music_analysis` vs speech transcription, precise era mapping (`1010 CE`, `1570 CE`).
  - *Setting (S = 85.0):* Clean BagIt/IIIF access methods defined, 100% item-level rights clearance (`CC-BY-NC-4.0`, `CC0-1.0`).
  - *Innovating (I = 90.0):* Multi-modal feature extraction, Gemini semantic entity linking, RRF search integration.
  - *Owning (O = 95.0):* Unambiguous creator attribution (Annamacharya, Rukmini Devi Arundale, Bismillah Khan, Mir Sayyid Ali).
  - *Nurturing (N = 80.0):* Integrated into Next.js `/explore` and `/documents/[id]` viewers with dynamic graph discovery.
  - **Net Archival Maturity Index (AMI):** **88.5 / 100** — *Maturity Level 5 (World-Class Digital Repository Collection)*.

---

## 11. Author Clarification Log & Unresolved Questions `[Unverified]`

1. *Official 28 Process Area Definitions:* Does Dr. Sharma's original doctoral dissertation define formal mathematical formulas for the 28 process areas, or are they structured as qualitative audit checklists?
2. *Scoring Standardization:* Is there an official certification threshold in the PASSION framework (analogous to CMMI Levels 1–5) that should be strictly preserved?
3. *Weight Invariance:* Should institutional weights differ across collection types (e.g., audio archives vs. epigraphic paper records)?
