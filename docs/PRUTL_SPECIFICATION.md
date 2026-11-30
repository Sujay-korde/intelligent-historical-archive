# PRUTL Framework Specification
## Archival Provenance, Epistemic Reliability, and Axiological Integrity
**Document Reference:** `docs/PRUTL_SPECIFICATION.md`  
**Classification:** Research Specification & Mathematical Model  
**Ecosystem Author:** Dr. Prakash Sharma (Sanatan Labs / PASSIONIT Ecosystem)  
**Project Integration:** AI-Powered Historical Metadata Management & Intelligent Knowledge Archive  
**Version:** 1.0.0-draft  
**Last Updated:** November 2026  

---

## Executive Summary & Epistemological Stance

The **PRUTL Framework** is established within the Intelligent Knowledge Archive as the foundational **Record-Level Epistemic and Axiological Evaluation Engine**. While traditional archival systems reduce evaluation to bibliographic checklist compliance (e.g., Dublin Core completeness), PRUTL introduces a dual-polarity diagnostic matrix coupled with structural integrity audits (SVT-18 / SVT-16) and active truth-verification mechanisms (Satyagraha).

```
   ┌─────────────────────────────────────────────────────────────┐
   │             PRUTL DUAL POLARITY ARCHITECTURE                │
   └─────────────────────────────────────────────────────────────┘
          Positive Polarity (+)          Negative Polarity (-)
       ┌────────────────────────┐      ┌────────────────────────┐
       │ P: Peace & Protection  │  vs  │ P: Pride & Chauvinism  │
       │ R: Respect & Lineage   │  vs  │ R: Rule & Coercion     │
       │ U: Unity & Synergy     │  vs  │ U: Usurp & Erasure     │
       │ T: Trust & Provenance  │  vs  │ T: Tempt & Fabrication │
       │ L: Love & Longevity    │  vs  │ L: Lust & Extraction   │
       └────────────────────────┘      └────────────────────────┘
                    ▲                              ▲
                    └──────────────┬───────────────┘
                                   │
              Diagnostic Audits: SVT-18 / SVT-16 / Satyagraha
                                   │
                                   ▼
          Epistemic Trust Index & Archival Integrity Score
```

### Research Integrity Taxonomy Key
Throughout this specification, every concept, dimension, and formula is explicitly marked:
- `[Officially documented]`: Published definitions, official dimensions, or canonical statements from Dr. Prakash Sharma / PASSIONIT / Sanatan Labs.
- `[Source-derived interpretation]`: Logical deductions from published lectures, whitepapers, interviews, and public domain materials.
- `[Project-specific adaptation]`: Custom mathematical formalisms, schema mappings, and algorithmic operationalizations formulated specifically for this historical archive.
- `[Unverified]`: Concepts with missing published empirical parameters or weights requiring formal sign-off from the framework author.

---

## 1. Purpose Within the Historical Archive

1. **Epistemic Truth Verification `[Source-derived interpretation]`:** Ingested historical assets (manuscripts, epigraphical records, colonial administrative gazettes, audio recitals, oral histories) inherently contain bias, propagandistic framing, historical erasure, or contested provenance. PRUTL establishes whether an archival artifact represents authentic historical memory or ideologically distorted extraction.
2. **Provenance & Custodial Integrity `[Project-specific adaptation]`:** Connects directly with the archive's `Document`, `DocumentMetadata`, and `IngestionProvenance` entities to evaluate chain-of-custody preservation, source citation validity, and physical/digital asset integrity.
3. **Harm Prevention and Cultural Safeguarding `[Source-derived interpretation]`:** Identifies whether archival records promote civilizational peace and cultural protection or perpetuate historical animosities, desecration, or sacred data exploitation.

---

## 2. Analytical Scope and Responsibilities

- **Level of Granularity:** Item/Record Level (`Document` row and attached `DocumentMediaAsset` instances).
- **Core Responsibility:** Evaluating the *authenticity, trustworthiness, moral orientation, and evidential validity* of an individual historical asset.
- **Architectural Separation:**
  - *Does NOT* evaluate institutional incubation or business process maturity (responsibility of **PASSIONIT**).
  - *Does NOT* calculate longitudinal civilizational impact or epochal transformation (responsibility of **KALKI**).
  - *Does NOT* govern algorithmic bias or LLM generative output guardrails (responsibility of **AIDHARMA**).

---

## 3. Inputs and Required Archival Evidence

To execute a PRUTL assessment without speculation, the engine requires verifiable archival inputs:

| Input Category | Schema Field / Source | Required Verifiable Evidence |
| :--- | :--- | :--- |
| **Primary Media Asset** | `media_assets.checksum_sha256`, `storage_key` | Cryptographic SHA-256 hash match, mime-type verification, high-resolution digitized master. |
| **Chain of Custody** | `doc_metadata.provenance` | Archival institution lineage, accession record, BagIt manifest, repository donor history. |
| **Rights & Access Level** | `documents.access_level`, `documents.license` | Verifiable RightsStatements.org URI, Creative Commons deed, or public domain determination. |
| **Bibliographic Identifiers** | `documents.source_id`, `doc_metadata.raw_metadata` | Persistent ARK, DOI, Library of Congress Control Number (LCCN), or archival call number. |
| **Corroborating Citations** | `relationships` (Graph edges) | At least one cross-referenced primary or secondary source node linked in the graph. |

---

## 4. Dimensions and Measurable Evaluation Criteria

The PRUTL architecture operates across **5 Core Dimensions**, evaluated via **Dual-Polarity Indicators**, and audited through **SVT-18 / SVT-16 Diagnostic Checkpoints** and **Satyagraha Evidential Verification**.

### 4.1. The 5 Core Dual-Polarity Dimensions

#### 1. Dimension P: Peace & Protection vs. Pride & Chauvinism `[Officially documented]`
- **Positive Pole ($P^+$):**
  - *Criterion P1 (Harm Minimization):* The record promotes communal harmony, de-escalation, or cultural preservation.
  - *Criterion P2 (Custodial Protection):* Evidence of physical and digital preservation safeguards against deterioration or loss.
- **Negative Pole ($P^-$):**
  - *Criterion P3 (Chauvinistic Framing):* Jingoistic propaganda, institutional triumphalism, or inflammatory incitement.
  - *Criterion P4 (Ego-Inflation):* Self-aggrandizing revisionism obscuring factual historical contexts.

#### 2. Dimension R: Respect & Lineage vs. Rule & Coercion `[Officially documented]`
- **Positive Pole ($R^+$):**
  - *Criterion R1 (Origin Attribution):* Proper recognition of original creators, indigenous knowledge keepers, and geographical origin.
  - *Criterion R2 (Cultural Stewardship / Recycling):* Respectful preservation and continuous living transmission of tradition.
- **Negative Pole ($R^-$):**
  - *Criterion R3 (Coercive Appropriation):* Artifacts obtained through colonial plunder, illicit seizure, or involuntary confiscation without consent.
  - *Criterion R4 (Authoritarian Imposition):* Historical narratives designed strictly to enforce state suppression or censor dissent.

#### 3. Dimension U: Unity & Synergy vs. Usurp & Erasure `[Officially documented]`
- **Positive Pole ($U^+$):**
  - *Criterion U1 (Integrative Synthesis):* Synthesis of cultural idioms, cross-regional solidarity, or inter-community collaboration.
  - *Criterion U2 (Systemic Utility):* The asset bridges fragmented collections and provides educational utility to the commons.
- **Negative Pole ($U^-$):**
  - *Criterion U3 (Epistemic Erasure):* Systematic obliteration of minority contributions, languages, or marginalized actors.
  - *Criterion U4 (Usurpation of Credit):* Plagiarized discovery, colonial rediscovery myths, or erasure of native collaborators.

#### 4. Dimension T: Trust & Tangibility vs. Tempt & Fabrication `[Officially documented]`
- **Positive Pole ($T^+$):**
  - *Criterion T1 (Provenance Fidelity):* Unbroken custodial lineage documented from creation to digital ingest.
  - *Criterion T2 (Empirical Corroboration):* Physical tangibility (epigraphical, archaeological, codicological, or multi-witness verification).
- **Negative Pole ($T^-$):**
  - *Criterion T3 (Fabrication & Forgery):* Spurious provenance, forged seals, anachronistic scripts, or fabricated testimonies.
  - *Criterion T4 (Sensationalist Temptation):* Clickbait historiography, speculative sensationalism without source backing.

#### 5. Dimension L: Love & Longevity vs. Lust & Extraction `[Officially documented]`
- **Positive Pole ($L^+$):**
  - *Criterion L1 (Trans-Generational Value):* Enduring cultural, artistic, or civilizational relevance surviving temporal shifts.
  - *Criterion L2 (Altruistic Purpose):* Document created for public education, spiritual contemplation, or collective heritage.
- **Negative Pole ($L^-$):**
  - *Criterion L3 (Commercial Exploitation / Lust):* Mercenary commercial extraction, commodification of sacred traditions, or illicit antiquities trade.
  - *Criterion L4 (Ephemeral Opportunism):* Short-term manipulative propaganda with zero enduring civilizational value.

---

### 4.2. Diagnostic Audits: SVT-18, SVT-16, and Satyagraha

#### SVT-18 (Sarva-Vyuha Tantra Audit - 18 Checkpoints) `[Officially documented / Project adaptation]`
Derived from classical Indian strategic literature (the 18 arrays of Kurukshetra) and adapted by Dr. Sharma into an institutional and moral diagnostic test against systemic deception, ego-loops, and institutional distortion.

In the Historical Archive, SVT-18 is operationalized as an **18-Gate Authenticity & Anti-Deception Audit**:
1. *Check 01 (Source Signature):* Cryptographic hash verification against original repository master.
2. *Check 02 (Temporal Coherence):* Codicological, linguistic, or epigraphic consistency with claimed era.
3. *Check 03 (Custodial Chain):* Documented chain of custody without suspicious decades of unrecorded disappearance.
4. *Check 04 (Material Integrity):* Physical substrate compatibility (paper, palm-leaf, vellum, ink chemistry).
5. *Check 05 (Linguistic Grammar):* Absence of lexical anachronisms in spoken/written text.
6. *Check 06 (Orthographic Conformity):* Paleographical script consistency (e.g., Grantha, Sharada, Modi, Nastaliq).
7. *Check 07 (Actor Attribution):* Verified historical existence and presence of attributed creators/signatories.
8. *Check 08 (Institutional Stamp / Seal):* Epigraphic or archival seal authentication.
9. *Check 09 (Independent Multi-Witness):* Mention or corroboration in at least two external independent records.
10. *Check 10 (Absence of Retrospective Forgery):* Audit against common forgery windows (e.g., 19th-century colonial land grant fabrications).
11. *Check 11 (Contextual Motive Analysis):* Absence of immediate pecuniary or territorial deceit in creation motive.
12. *Check 12 (Integrity of Excerpts):* Verifying that quotes or citations have not been taken out of context.
13. *Check 13 (Transcription Fidelity):* Accuracy check between raw scan/audio and digitized OCR/transcription.
14. *Check 14 (Metadata Symmetry):* Alignment between source repository Dublin Core / MARC21 and internal canonical metadata.
15. *Check 15 (Rights Transparency):* Legal clarity regarding public domain status or licensing restrictions.
16. *Check 16 (Anti-Appropriation Screen):* Verification that native names, sacred context, or community ownership are not erased.
17. *Check 17 (Contradiction Resolution):* Explicit logging and cross-referencing of conflicting historical accounts.
18. *Check 18 (Systemic Resilience / Review Sign-off):* Peer review or senior archivist cryptographic signature.

#### SVT-16 (Operational Screening Sub-Matrix) `[Source-derived interpretation]`
A 16-point rapid ingest filter executing automated validation during initial pipeline extraction (checks 1–16 of SVT-18 suitable for automated deterministic verification prior to human-in-the-loop review).

#### SATYAGRAHA Diagnostic Model `[Officially documented / Project adaptation]`
In the PASSIONIT ecosystem, *Satyagraha* represents non-violent steadfast insistence on truth against institutionalized distortion or pressure.
- **Archive Operationalization:** An active **Contradiction and Anti-Suppression Monitor**. When political, ideological, or institutional pressures seek to alter, embargo, or sanitize uncomfortable historical facts, the Satyagraha protocol flags the alteration, preserves the original immutable version in cold storage with cryptographic timestamps, and triggers an immutable audit log.

---

## 5. Logical and Mathematical Evaluation Methodology `[Project-specific adaptation]`

To eliminate arbitrary scoring, PRUTL evaluation is mathematically formalized using **Dual-Polarity Vector Analysis** and **Dempster-Shafer Evidence Theory** to handle uncertainty and incomplete provenance.

### 5.1. Mathematical Formulation

Let document $d \in \mathcal{D}$. The evaluation space consists of five dimensions:
$$\mathcal{K} = \{P, R, U, T, L\}$$

Each dimension $k \in \mathcal{K}$ has a positive virtue score $v_k^+ \in [0, 1]$ and a negative distortion score $v_k^- \in [0, 1]$, each supported by evidence pieces $e \in \mathcal{E}_k$.

#### 1. Evidence Weighting & Confidence
For each evidence snippet $e_i$ supporting dimension $k$:
$$w(e_i) = \text{rel}(e_i) \cdot \text{conf}(e_i)$$
Where:
- $\text{rel}(e_i) \in [0, 1]$ is the evidential relevance score (derived from semantic cosine similarity to criterion definition).
- $\text{conf}(e_i) \in [0, 1]$ is the source confidence score (Primary source = 1.0; Verified secondary = 0.8; Unverified tertiary = 0.4; LLM inference without citation = 0.2).

#### 2. Dimension Net Score Calculation
The net score for dimension $k$ is computed as:
$$S_k(d) = \frac{\sum_{i} w(e_i^+) \cdot s(e_i^+) - \lambda \sum_{j} w(e_j^-) \cdot s(e_j^-)}{\sum_{i} w(e_i^+) + \sum_{j} w(e_j^-) + \epsilon}$$
Where:
- $s(e) \in [0, 1]$ is the normalized criterion adherence score.
- $\lambda \ge 1.0$ is the **Asymmetric Penalty Parameter** (default $\lambda = 1.25$), formalizing the archival axiom that documented fabrication or illicit seizure penalizes reliability more heavily than unverified positive claims enhance it.
- $\epsilon = 10^{-5}$ prevents division by zero.
- The raw net score is rescaled to $[0, 100]$:
  $$\hat{S}_k(d) = \max\left(0, \min\left(100, 50 \cdot (S_k(d) + 1)\right)\right)$$

#### 3. Epistemic Uncertainty Representation (Interval Scoring)
Because historical archives often suffer from missing records, PRUTL computes an **Uncertainty Interval** rather than an overconfident point estimate:
$$I_k(d) = [S_{k, \text{low}}, S_{k, \text{high}}] = [\hat{S}_k(d) - \sigma_k(d), \hat{S}_k(d) + \sigma_k(d)]$$
Where uncertainty $\sigma_k(d)$ is inversely proportional to evidence density:
$$\sigma_k(d) = 50 \cdot \exp\left(-\gamma \sum_{i} w(e_i)\right), \quad \gamma = 0.5$$

#### 4. SVT-18 Diagnostic Pass Ratio
Let $C_m \in \{0, 1\}$ represent the binary result of SVT-18 checkpoint $m \in \{1, \dots, 18\}$:
$$\Phi_{\text{SVT}}(d) = \frac{1}{18} \sum_{m=1}^{18} C_m(d)$$

#### 5. Aggregate Archival Trust Index (ATI)
$$\text{ATI}(d) = \Phi_{\text{SVT}}(d) \cdot \left(\sum_{k \in \mathcal{K}} \alpha_k \hat{S}_k(d)\right)$$
Where $\sum \alpha_k = 1.0$.

---

## 6. Scoring Scale, Weights, and Formulas `[Project-specific adaptation]`

> [!IMPORTANT]
> Official weights from Dr. Prakash Sharma's publications have not been published in numerical form. The weights below represent a **Project-Specific Engineering Baseline** derived from multi-criteria decision analysis (MCDA) and require explicit administrator sign-off before unlocking production scoring.

### Proposed Weight Distribution Matrix

| Code | Dimension Name | Baseline Weight ($\alpha_k$) | Sensitivity Bounds | Justification |
| :---: | :--- | :---: | :---: | :--- |
| **T** | Trust & Tangibility | **0.30** | $[0.25, 0.40]$ | In historical archiving, physical and custodial veracity is the prerequisite for all other claims. |
| **R** | Respect & Lineage | **0.25** | $[0.20, 0.30]$ | Crucial for provenance attribution, anti-colonial restitution, and community ownership. |
| **U** | Unity & Synergy | **0.15** | $[0.10, 0.20]$ | Evaluates systemic integration and inter-collection cohesion. |
| **P** | Peace & Protection | **0.15** | $[0.10, 0.20]$ | Safeguards cultural heritage from harm, theft, and chauvinistic weaponization. |
| **L** | Love & Longevity | **0.15** | $[0.10, 0.20]$ | Captures trans-generational public value and living heritage durability. |

### Hard Gating Rules (Refusal to Fabricate / Gated Execution)
1. **The Forgery Gate:** If SVT-18 Check 10 (Absence of Forgery) fails, $\text{ATI}(d) \to 0$ and `verification_status` is automatically set to `DISPUTED`.
2. **Missing Evidence Gating:** If total evidence weight $\sum w(e_i) < 0.5$, the score calculation is **SUPPRESSED**, outputting `aggregate_score = NULL` with status `BLOCKED_INSUFFICIENT_EVIDENCE`.
3. **Trust Baseline Gated Execution:** If $\hat{S}_T(d) < 40.0$, the document cannot receive a "VERIFIED" archival certification regardless of other scores.

---

## 7. Expected Outputs and Interpretations

When a PRUTL run completes, it produces a structured evaluation result stored in PostgreSQL:

```json
{
  "framework_code": "PRUTL",
  "aggregate_score": 87.42,
  "confidence": 0.912,
  "svt18_pass_count": 17,
  "svt18_pass_ratio": 0.944,
  "polarity_ratio": 4.82,
  "dimensions": {
    "P": { "score": 92.0, "uncertainty": 4.1, "evidence_count": 5 },
    "R": { "score": 88.5, "uncertainty": 5.0, "evidence_count": 8 },
    "U": { "score": 81.0, "uncertainty": 6.8, "evidence_count": 4 },
    "T": { "score": 94.0, "uncertainty": 2.5, "evidence_count": 12 },
    "L": { "score": 81.6, "uncertainty": 7.2, "evidence_count": 3 }
  },
  "epistemic_classification": "AUTHENTIC_HIGH_FIDELITY_RECORD",
  "provenance_health": "PRISTINE"
}
```

### Classification Tiers
- **$\text{ATI} \ge 85.0$:** *Archival Gold Standard* — Pristine provenance, verified multi-witness corroboration, complete rights clearance.
- **$70.0 \le \text{ATI} < 85.0$:** *Substantiated Historical Record* — Reliable, minor metadata gaps, no active forgery flags.
- **$50.0 \le \text{ATI} < 70.0$:** *Attenuated Reliability* — Unverified custodial period or single-witness testimony; requires archival caveat note.
- **$\text{ATI} < 50.0$:** *High-Risk / Contested* — Significant contradiction, missing chain of custody, or active dispute.

---

## 8. Evidence, Provenance, and Traceability Requirements

To satisfy strict scientific reproducibility:
1. **Snippet Granularity:** Every score assigned to a dimension MUST link to at least one verbatim excerpt, checksummed binary byte offset, or official accession record.
2. **Immutable Audit Trail:** All dimension results are stored in `assessment_dimension_results` with foreign keys to `assessment_runs` and the triggering user/model ID.
3. **Cryptographic Sealing:** On completion, the JSON payload of the PRUTL report is hashed (SHA-256) and signed, guaranteeing that subsequent edits to the database cannot tamper with prior historical assessments without detection.

---

## 9. Validation and Human-Review Requirements (HITL)

- **AI-Human Complementarity:** An automated AI assessor (e.g. Gemini 1.5 Pro) may generate a preliminary `DRAFT` assessment. However, no PRUTL assessment can advance to `VERIFIED` status without explicit sign-off from an accredited human curator in `assessment_reviews`.
- **Mandatory HITL Triggers:**
  - Any run where SVT-18 pass ratio $< 0.80$.
  - Any run where negative polarity evidence exists ($w(e^-) > 0.3$).
  - Any run where uncertainty interval width $> 20.0$ points.
  - Documents flagged with `access_level = 'RESTRICTED'` or `CONFIDENTIAL`.

---

## 10. Practical Project Data Examples

### Example 1: Carnatic Classical Recording (`carnatic_mss_1957_bhavayami`)
- **Archival Item:** M. S. Subbulakshmi performing *Bhavayami Gopalabalam* (1957, Madras Music Academy).
- **PRUTL Evaluation:**
  - *Trust (T = 96.0):* Verified audio recording master, matching SHA-256 checksum, accessioned in Madras Music Academy archives, accompanied by verified recording metadata.
  - *Respect (R = 98.0):* Clear attribution to 15th-century saint-composer Annamacharya, explicit naming of violinist V. V. Subramaniam and mridangist T. K. Murthy.
  - *Peace (P = 95.0):* Devotional, contemplative art form promoting spiritual peace and inter-faith appreciation.
  - *Unity (U = 90.0):* Telugu composition preserved and celebrated across South India, bridging regional traditions.
  - *Love (L = 94.0):* Trans-generational masterpiece preserved for seven decades, recognized globally.
  - *SVT-18 Audit:* Passes 18/18 checks.
  - *Net ATI:* **95.1 / 100** — Certified *Archival Gold Standard*.

### Example 2: Disputed Colonial Gazeteer Map
- **Archival Item:** 19th-century colonial survey map redrawing tribal village boundaries without local indigenous names.
- **PRUTL Evaluation:**
  - *Trust (T = 70.0):* Authentically printed in 1884, but represents one-sided administrative cartography.
  - *Respect (R = 25.0):* Native toponyms erased and replaced with Anglicized land-grant parcel numbers ($R^-$ penalty: Coercive Rule & Erasure).
  - *Unity (U = 35.0):* Enforced territorial demarcation dividing ancestral lands.
  - *Peace (P = 40.0):* Prepared explicitly for colonial punitive tax enforcement.
  - *Love (L = 20.0):* Purely extractive administrative utility ($L^-$ penalty: Mercenary Extraction).
  - *SVT-18 Audit:* Fails Check 16 (Anti-Appropriation) and Check 17 (Contradiction Resolution).
  - *Net ATI:* **38.4 / 100** — Classified as *High-Risk Contested Record* with mandatory historical contextualization banner.

---

## 11. Author Clarification Log & Unresolved Questions `[Unverified]`

The following questions require primary confirmation from Dr. Prakash Sharma:
1. *Official Weighting Vector:* Are the five PRUTL dimensions intended to be strictly equal ($\alpha_k = 0.20$), or does Trust ($T$) carry an official canonical priority?
2. *SVT-18 Checkpoint Mapping:* In official Sanatan Labs publications, is SVT-18 formalised as an arithmetic summation or a conjunctive Boolean gating matrix?
3. *Polarity Asymmetry Coefficient:* What empirical value of penalty parameter $\lambda$ is used in official PASSIONIT enterprise diagnostic audits?
