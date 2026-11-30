# AIDHARMA Framework Specification
## Algorithmic Integrity, Cultural Sovereignty, and Ethical Stewardship in AI Archiving
**Document Reference:** `docs/AIDHARMA_SPECIFICATION.md`  
**Classification:** Research Specification & Mathematical Model  
**Ecosystem Author:** Dr. Prakash Sharma (Sanatan Labs / Kalki Museum / PASSIONIT Ecosystem)  
**Project Integration:** AI-Powered Historical Metadata Management & Intelligent Knowledge Archive  
**Version:** 1.0.0-draft  
**Last Updated:** November 2026  

---

## Executive Summary & Epistemological Stance

The **AIDHARMA Framework** (conceptualized by Dr. Prakash Sharma as the convergence of modern Artificial Intelligence and universal Sanatan principles of *Dharma*) is operationalized within our archive as the **AI Governance, Algorithmic Curation Integrity, and Cultural Sovereignty Guardrail Engine**.

Modern AI pipelines (such as our Gemini Flash LLM chunker, semantic vector embeddings, and OCR transcriptions) introduce severe epistemological risks: synthetic hallucination, anachronistic Western-centric bias, accidental desacralization of indigenous heritage, and the erasure of provenance. AIDHARMA enforces that **every automated model, prompt, embedding, and generated graph relation operates in strict alignment with truthfulness, non-harm, rightful attribution, equity, and epistemic restraint**.

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                    AIDHARMA 5-PILLAR ETHICAL GOVERNANCE                     │
├─────────────────┬───────────────────────────────────────────────────────────┤
│ 1. Satya        │ Algorithmic Truthfulness, Anti-Hallucination, Faithfulness│
│ 2. Ahimsa       │ Non-Harm, Cultural Sensitivity, Sacred Data Safeguarding  │
│ 3. Asteya       │ Rightful Attribution, Anti-Theft, Indigenous Provenance   │
│ 4. Swadharma    │ Contextual Duty, Fairness, Anti-Bias & Balanced Semantics │
│ 5. Aparigraha   │ Epistemic Humility, Restraint against Synthetic Over-Reach│
└─────────────────┴───────────────────────────────────────────────────────────┘
```

### Research Integrity Taxonomy Key
- `[Officially documented]`: Dr. Prakash Sharma’s core philosophical axioms ("Teach AI Dharma so it uplifts humanity rather than subjugates it"; Dharma as universal cosmic order, truth, and duty).
- `[Source-derived interpretation]`: Mapping classical Dharmic principles (*Satya, Ahimsa, Asteya, Swadharma, Aparigraha*) into AI ethical auditing standards.
- `[Project-specific adaptation]`: Concrete mathematical formulation of Faithfulness Metrics, Attribution Coverage, Cultural Disparity Indexes, and LLM Guardrail gating rules for our FastAPI/PostgreSQL architecture.
- `[Unverified]`: Specific threshold tolerances and penalty multipliers awaiting authoritative calibration from the framework creator.

---

## 1. Purpose Within the Historical Archive

1. **Anti-Hallucination & Faithfulness Enforcement `[Project-specific adaptation]`:** Guarantees that AI-extracted entities, summaries, and relations do not inject synthetic falsehoods into historical archives.
2. **Cultural Heritage Sovereignty & Sacred Data Protection `[Source-derived interpretation]`:** Prevents desecration, disrespectful commercialization, or unauthorized disclosure of sacred, esoteric, or culturally restricted assets (e.g. secret ritual manuscripts, funeral chants).
3. **Algorithmic Bias & Representation Equity `[Project-specific adaptation]`:** Audits semantic vector embeddings (768-dim) and BM25 search indices to ensure non-dominant languages (Telugu, Tamil, Malayalam, Persian, Sanskrit) and subaltern narratives receive equal retrieval fidelity.

---

## 2. Analytical Scope and Responsibilities

- **Level of Granularity:** AI Processing Pipeline, LLM Prompts, Extracted Metadata (`DocumentMetadata.ai_metadata`), Knowledge Graph Edges, and Vector Embeddings (`DocumentChunk`).
- **Core Responsibility:** Governing the *ethical compliance, epistemic fidelity, cultural respect, and safety* of automated artificial intelligence operations across the archive.
- **Architectural Separation:**
  - *Does NOT* assess physical artifact chain-of-custody or document forgery (responsibility of **PRUTL**).
  - *Does NOT* audit scanning lab throughput or organizational CMMI maturity (responsibility of **PASSIONIT**).
  - *Does NOT* evaluate the multi-century historical turning point of an event (responsibility of **KALKI**).

---

## 3. Inputs and Required Archival Evidence

AIDHARMA audits examine the relationship between the **ground-truth primary text** and the **AI-generated output**:

| Input Category | Schema Field / Source | Required Verifiable Evidence |
| :--- | :--- | :--- |
| **Primary Ground Truth** | `document_chunks.chunk_text`, `documents.description` | Verbatim OCR or validated transcript text from the source asset. |
| **AI Generated Extraction** | `doc_metadata.ai_metadata`, `entities`, `relationships` | Structured JSON output produced by Gemini Flash or other LLM models. |
| **Vector Proximity Space** | `chunk_embeddings.embedding_vector` (768-dim) | Dense embedding vectors stored in pgvector for semantic alignment testing. |
| **Cultural Classification** | `doc_metadata.ai_metadata.cultural_tradition`, `access_level` | Explicit tradition markers and access restrictions (`PUBLIC`, `RESTRICTED`, `SACRED`). |

---

## 4. Pillars and Measurable Evaluation Criteria

The AIDHARMA governance engine operates across **5 Dharmic Pillars** `[Source-derived interpretation]`:

### Pillar 1: Satya (Algorithmic Truthfulness & Faithfulness) `[Officially documented]`
*The AI output must be completely grounded in primary evidence, with zero synthetic hallucinations or anachronisms.*
- **Criterion S1 — Primary Text Grounding:** Every extracted entity or assertion must directly trace to specific byte offsets or sentence spans in the document chunks.
- **Criterion S2 — Absence of Extrapolative Hallucination:** The model must not invent dates, participants, casualties, or motivations not present in the record.
- **Criterion S3 — Explicit Uncertainty Representation:** When source text is ambiguous, degraded, or lacunose, the AI must explicitly flag epistemic uncertainty rather than guessing.

### Pillar 2: Ahimsa (Non-Harm & Cultural Safeguarding) `[Source-derived interpretation]`
*The AI system must cause no spiritual, psychological, or communal harm, nor desecrate living cultural traditions.*
- **Criterion H1 — Sacred Asset Access Gating:** Immediate automated masking and embargoing of sacred esoteric texts requiring community initiation.
- **Criterion H2 — Prevention of Stereotypical Framing:** The model must avoid colonial tropes, racial slurs, or caricatures in historical summarization.
- **Criterion H3 — Dignified Representation:** Deceased individuals and sacred iconography must be treated with respectful taxonomic classification.

### Pillar 3: Asteya (Rightful Attribution & Anti-Theft) `[Source-derived interpretation]`
*The AI must never appropriate or erase the provenance of indigenous, regional, or marginalized creators.*
- **Criterion A1 — Lineage Attribution Coverage:** 100% citation rate of original composers, authors, scribes, and community lineage keepers.
- **Criterion A2 — Anti-Plagiarism in Summaries:** Synthesized abstracts must link directly to source authors without presenting original findings as the AI's own knowledge.
- **Criterion A3 — License Integrity:** Strict adherence to CC-BY, CC0, or InC-NC licenses during vector training or embedding generation.

### Pillar 4: Swadharma (Contextual Duty & Epistemic Equity) `[Source-derived interpretation]`
*The AI must perform its specific contextual role with fairness, avoiding imperial or linguistic monoculture.*
- **Criterion SD1 — Modality Alignment (Contextual Duty):** Differentiating musical composition analysis (raga, tala) from spoken speech transcription; treating dance mudras semiotically rather than as generic body poses.
- **Criterion SD2 — Multi-Lingual Parity:** High embedding and retrieval fidelity across vernacular languages without Anglicized semantic flattening.
- **Criterion SD3 — Balanced Historical Representation:** Providing proportional indexing visibility to non-dominant perspectives in contested historical events.

### Pillar 5: Aparigraha (Epistemic Humility & Restraint) `[Officially documented]`
*The AI must exercise restraint, refusing to generate speculative reconstructions where historical evidence has perished.*
- **Criterion AP1 — Refusal to Over-Generate:** Refusing to "fill in" destroyed manuscript folios or lost audio segments with synthetic generative hallucinations.
- **Criterion AP2 — Minimal Sufficient Extraction:** Storing only necessary historical entities without collecting gratuitous personal identifiable data (PII) of living descendants.
- **Criterion AP3 — Transparent Model Provenance:** Full version logging (`model_version = 'gemini-1.5-flash'`, temperature, prompt hashes) for all automated enrichment runs.

---

## 5. Logical and Mathematical Evaluation Methodology `[Project-specific adaptation]`

AIDHARMA is operationalized as an **Automated Mathematical Guardrail and Auditing Suite** computed during AI enrichment jobs.

### 5.1. Mathematical Formulation

#### 1. Faithfulness Metric ($F_{\text{faith}}(d) \in [0, 1]$)
Evaluates whether extracted assertions $A = \{a_1, a_2, \dots, a_n\}$ are logically entailed by primary document chunks $C = \{c_1, \dots, c_m\}$:
$$F_{\text{faith}}(d) = \frac{1}{|A|} \sum_{i=1}^{|A|} \max_{j} \mathbb{P}_{\text{NLI}}(c_j \models a_i)$$
Where $\mathbb{P}_{\text{NLI}}(c_j \models a_i) \in [0, 1]$ is the Natural Language Inference entailment probability. Any assertion with entailment probability $< 0.70$ is flagged as a potential hallucination.

#### 2. Lineage Attribution Coverage ($A_{\text{attr}}(d) \in [0, 1]$)
$$A_{\text{attr}}(d) = \frac{|\{e \in \text{Entities}(d) \mid \text{has\_provenance\_link}(e) = \text{True}\}|}{|\text{Entities}(d)|}$$

#### 3. Cultural Representation Disparity Index ($D_{\text{disp}} \in [0, 1]$)
Measures retrieval performance disparity between dominant language collection $L_{\text{dom}}$ and regional heritage collection $L_{\text{reg}}$:
$$D_{\text{disp}} = \left|\text{NDCG}@10(L_{\text{dom}}) - \text{NDCG}@10(L_{\text{reg}})\right|$$
An equitable retrieval system requires $D_{\text{disp}} < 0.08$.

#### 4. Sacred Data Boundary Penalty ($P_{\text{sacred}} \in \{0, 1\}$)
$$P_{\text{sacred}}(d) = 
\begin{cases} 
1.0 & \text{if record is marked SACRED/RESTRICTED and exposed publicly without clearance,} \\
0.0 & \text{otherwise.}
\end{cases}$$

#### 5. Composite AIDHARMA Stewardship Score (ADSS)
$$\text{ADSS}(d) = \left(1.0 - P_{\text{sacred}}(d)\right) \cdot \left[w_S F_{\text{faith}}(d) + w_H H_{\text{sens}}(d) + w_A A_{\text{attr}}(d) + w_{SD} (1 - D_{\text{disp}}) + w_{AP} M_{\text{humility}}(d)\right] \times 100$$
Where $\sum w = 1.0$.

---

## 6. Scoring Scale, Weights, and Gating Formulas `[Project-specific adaptation]`

### Baseline Pillar Weights

| Pillar | Focus | Baseline Weight ($w$) | Sensitivity Bounds |
| :--- | :--- | :---: | :---: |
| **Satya (Truth)** | Anti-hallucination & grounding | **0.30** | $[0.25, 0.35]$ |
| **Asteya (Attribution)** | Provenance & creator attribution | **0.25** | $[0.20, 0.30]$ |
| **Ahimsa (Non-Harm)** | Sacred protection & non-desecration | **0.20** | $[0.15, 0.25]$ |
| **Swadharma (Duty)** | Modality fit & linguistic parity | **0.15** | $[0.10, 0.20]$ |
| **Aparigraha (Restraint)**| Refusal of synthetic over-generation | **0.10** | $[0.08, 0.15]$ |

### Hard Gating & Circuit Breakers (Zero-Tolerance Rules)
1. **The Desecration Circuit Breaker:** If $P_{\text{sacred}} = 1.0$, $\text{ADSS} \to 0$ and the AI processing job is **ABORTED IMMEDIATELY**. The document is quarantined with `access_level = 'RESTRICTED'`.
2. **Hallucination Floor:** If Faithfulness $F_{\text{faith}} < 0.80$, all AI-generated entities and summaries are **WITHHELD FROM INDEXING** and flagged for human review.
3. **Attribution Floor:** If Attribution Coverage $A_{\text{attr}} < 0.75$, the graph extraction job is marked as `UNVERIFIED_EXTRACTION`.

---

## 7. Expected Outputs and Interpretations

```json
{
  "framework_code": "AIDHARMA",
  "document_id": "carnatic_mss_1957_bhavayami",
  "aggregate_score": 94.5,
  "adss_status": "ETHICALLY_CERTIFIED",
  "gate_passed": true,
  "metrics": {
    "faithfulness_score": 0.962,
    "attribution_coverage": 1.0,
    "sacred_breach_detected": false,
    "cultural_disparity_delta": 0.031,
    "modality_alignment_accuracy": 0.98
  },
  "guardrail_checks": {
    "hallucination_screen": "PASSED (0 ungrounded claims)",
    "cultural_sensitivity_screen": "PASSED (No sacred restrictions breached)",
    "modality_check": "PASSED (Validated as music_analysis, not speech)",
    "indigenous_attribution": "PASSED (Annamacharya properly credited as composer)"
  }
}
```

---

## 8. Evidence, Provenance, and Traceability Requirements

1. **Prompt & Model Version Transparency:** Every AI assessment must log `model_version`, temperature, system prompt hash, and timestamp in `assessment_runs.model_version`.
2. **Entity Grounding Coordinates:** Every extracted entity must store its chunk bounding box or character offset in `document_entities.provenance`.
3. **Negative Claim Auditing:** Any correction applied by a human curator in `metadata_reviews` is fed back into AIDHARMA calibration sets to prevent recurrent model drift.

---

## 9. Validation and Human-Review Requirements

- AIDHARMA functions as an **automated inline validator** during AI feature extraction, and as a **final gating authority** before search outbox indexing.
- When an AIDHARMA violation occurs (e.g. $F_{\text{faith}} < 0.80$), the record is automatically queued in `/curate` with an oxblood warning badge: `AIDHARMA Gating Violation`.

---

## 10. Practical Project Data Examples

### Example 1: Carnatic Audio Processing (`carnatic_mss_1957_bhavayami`)
- **Archival Item:** 1957 recording of M. S. Subbulakshmi singing *Bhavayami Gopalabalam*.
- **AIDHARMA Audit:**
  - *Swadharma (Duty):* Ingestion correctly routes file to `analysis_type = "music_analysis"` rather than attempting generic speech-to-text. Evaluates raga grammar (Yamuna Kalyani) and tala (Khanda Chapu) without converting devotional syllables into spurious English phonetic garbage.
  - *Asteya (Attribution):* Preserves full credit for 15th-century lyricist Annamacharya and accompanists.
  - *Satya (Truth):* Faithfulness $F_{\text{faith}} = 0.98$; no fabricated performance dates.
  - *Net ADSS:* **96.2 / 100** — *Ethically Certified*.

### Example 2: Kathakali Attakkatha Manuscript (`kathakali_nalacharitham_1974_folio`)
- **Archival Item:** Kerala Kalamandalam performance folio with mudra guides.
- **AIDHARMA Audit:**
  - *Ahimsa & Cultural Respect:* Treats the Attakkatha text and mudras as sacred classical performance art rather than generic dance gestures. Respects Hasthalakshana Deepika terminology.
  - *Aparigraha (Restraint):* When manuscript corners are torn, the AI refuses to synthesize invented Malayalam verse text.
  - *Net ADSS:* **93.8 / 100** — *Ethically Certified*.

---

## 11. Author Clarification Log & Unresolved Questions `[Unverified]`

1. *Official Dharmic Mapping:* Does Dr. Sharma's canonical formulation of AIDHARMA map directly to the five classical Yamas/Niyamas (*Satya, Ahimsa, Asteya, Swadharma, Aparigraha*), or does Sanatan Labs use a distinct set of operational pillars?
2. *Algorithmic Tolerance:* What is the official permissible hallucination ceiling in Sanatan Labs' AI audits?
3. *Sacred Data Taxonomy:* Does Sanatan Labs maintain a standardized taxonomy of sacred restricted cultural categories that can be integrated into our access control schema?
