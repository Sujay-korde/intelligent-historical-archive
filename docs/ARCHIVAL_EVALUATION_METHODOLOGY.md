# Archival Evaluation Methodology
## Mathematical Rigor, Multi-Criteria Decision Analysis, and Uncertainty Modelling in Historical Archives
**Document Reference:** `docs/ARCHIVAL_EVALUATION_METHODOLOGY.md`  
**Classification:** Scientific Methodology & Formal Mathematical Framework  
**Project Integration:** AI-Powered Historical Metadata Management & Intelligent Knowledge Archive  
**Version:** 1.0.0  
**Last Updated:** November 2026  

---

## Executive Summary

Historical knowledge archives present fundamental epistemological challenges that render naive machine learning and arbitrary scoring models unscientific and dangerous. Historical records:
1. Suffer from **systematic epistemic incompleteness** (lost manuscripts, fragmented scrolls).
2. Contain **inherent partisan bias and retrospective propaganda** (colonial narratives, state censorship).
3. Exhibit **conflicting multi-source contradictions** (differing accounts of the same historical event).
4. Require **strict provenance and custody verification** to detect counterfeit documents.

This document establishes the formal **Archival Evaluation Methodology** for our archive. It synthesizes **Multi-Criteria Decision Analysis (MCDA)**, **Dempster-Shafer Evidence Theory**, **Information-Theoretic Contradiction Detection**, and **Interval-Valued Uncertainty Quantification** to provide mathematically reproducible evaluations across the four analytical frameworks (**PASSIONIT**, **PRUTL**, **KALKI**, and **AIDHARMA**).

---

## 1. Epistemological Foundations & The Refusal to Fabricate

> [!IMPORTANT]
> **Archival Cardinal Axiom:** In the absence of verifiable primary evidence or an approved evaluator rubric, the system MUST refuse to generate point scores. The system outputs `aggregate_score = NULL` and status `BLOCKED_AWAITING_OFFICIAL_RUBRIC` or `BLOCKED_INSUFFICIENT_EVIDENCE`. Arbitrary scores, uncalibrated weights, or ungrounded LLM numeric outputs are strictly prohibited.

### Fourfold Epistemological Classification
Every parameter, criterion, and formula in our repository is formally categorized into one of four epistemological states:
- **`[Officially documented]`**: Primary published formulations by Dr. Prakash Sharma / PASSIONIT / Sanatan Labs.
- **`[Source-derived interpretation]`**: Rigorously inferred from official lectures, whitepapers, and public domain materials.
- **`[Project-specific adaptation]`**: Formally designed mathematical models, database mappings, and algorithms created specifically for this historical archive.
- **`[Unverified]`**: Hypothesized weights or scoring rules requiring empirical validation or author confirmation.

---

## 2. Multi-Criteria Decision Analysis (MCDA) Foundations `[Project-specific adaptation]`

Archival evaluation involves competing, multi-dimensional objectives (e.g. historical significance vs. evidential certainty; public accessibility vs. sacred data protection). We employ **Hierarchical Multi-Criteria Decision Analysis (AHP-TOPSIS Hybrid)** to ensure mathematical stability.

```
                  ┌─────────────────────────────────────────┐
                  │       Composite Evaluation Goal         │
                  └────────────────────┬────────────────────┘
                                       │
         ┌─────────────────────────────┼─────────────────────────────┐
         ▼                             ▼                             ▼
┌──────────────────┐          ┌──────────────────┐          ┌──────────────────┐
│ Primary Evidence │          │ Process Rigor    │          │ Cultural Dharma  │
│ Criteria (PRUTL) │          │ (PASSIONIT)      │          │ (AIDHARMA)       │
└────────┬─────────┘          └────────┬─────────┘          └────────┬─────────┘
         │                             │                             │
         └─────────────────────────────┼─────────────────────────────┘
                                       ▼
                       Decision Matrix & Normalization
                                       ▼
                        Ideal Solution Proximity (TOPSIS)
```

### 2.1. Vector Normalization
Let $X = [x_{ij}]_{m \times n}$ be the decision matrix where $m$ is the number of historical records and $n$ is the number of evaluation criteria. To eliminate dimensional distortion across disparate units (e.g., centuries of age, byte counts, citation frequencies):
$$r_{ij} = \frac{x_{ij}}{\sqrt{\sum_{k=1}^{m} x_{kj}^2}}$$
For criteria where smaller values represent higher quality (e.g., hallucination rate, colonial bias index):
$$r_{ij}^* = \frac{\min_k x_{kj}}{x_{ij} + \epsilon}$$

### 2.2. Analytic Hierarchy Process (AHP) Weight Derivation
Where official numerical weights are pending, we derive baseline weights through Saaty's pairwise comparison matrix $A = [a_{ij}]$:
$$a_{ij} \cdot a_{ji} = 1, \quad a_{ii} = 1$$
The priority weight vector $w$ is the principal eigenvector of $A$:
$$A w = \lambda_{\max} w$$
Consistency is strictly enforced by calculating the Consistency Ratio ($CR$):
$$CI = \frac{\lambda_{\max} - n}{n - 1}, \quad CR = \frac{CI}{RI}$$
Where $RI$ is the Random Consistency Index. Any rubric weight distribution with $CR > 0.10$ is mathematically rejected as inconsistent.

---

## 3. Evidence Weighting & Dempster-Shafer Combination `[Project-specific adaptation]`

In historical archives, individual pieces of evidence rarely yield certainty; they provide partial belief with varying degrees of confidence and credibility.

### 3.1. Basic Probability Assignment (BPA)
Let frame of discernment $\Theta = \{\text{Authentic (A)}, \text{Fabricated (F)}\}$. For each piece of archival evidence $e_k$:
- Mass of belief in authenticity: $m_k(\{A\}) = c_k \cdot r_k$
- Mass of belief in fabrication: $m_k(\{F\}) = c_k \cdot (1 - r_k)$
- Epistemic uncertainty (mass assigned to whole frame): $m_k(\Theta) = 1 - c_k$

Where:
- $c_k \in [0, 1]$ is the source confidence factor (Primary official seal = 0.95; Secondary scholarly collation = 0.80; Uncorroborated oral tradition = 0.45; AI-extracted inference = 0.30).
- $r_k \in [0, 1]$ is the internal evidential score.

### 3.2. Dempster's Rule of Combination
When two independent archival sources $e_1$ and $e_2$ provide evidence on document authenticity:
$$m_{1,2}(\{A\}) = \frac{m_1(\{A\}) m_2(\{A\}) + m_1(\{A\}) m_2(\Theta) + m_1(\Theta) m_2(\{A\})}{1 - K}$$
Where $K$ measures the degree of severe archival contradiction between the two sources:
$$K = m_1(\{A\}) m_2(\{F\}) + m_1(\{F\}) m_2(\{A\})$$
- **Contradiction Threshold:** If $K > 0.65$, sources are in **direct historical conflict**. The combination is halted, aggregate scoring is suppressed, and a `CONTRADICTORY_HISTORICAL_EVIDENCE` review flag is raised.

---

## 4. Contradiction and Consistency Detection `[Project-specific adaptation]`

Historical documents frequently disagree (e.g. casualty figures, exact treaties, dates of battle). Rather than artificially averaging contradictions, the archive must explicitly detect, quantify, and represent historical divergence.

### 4.1. Semantic Cosine Divergence
For two conflicting textual claims $c_1$ and $c_2$ extracted from independent document chunks:
Let $v_1, v_2 \in \mathbb{R}^{768}$ be their normalized Gemini embeddings in pgvector:
$$\text{Sim}(v_1, v_2) = \frac{v_1 \cdot v_2}{\|v_1\| \|v_2\|}$$
If semantic similarity is high ($\text{Sim} > 0.75$) but named entity values (dates, numbers, actors) conflict:
$$\text{Divergence}(c_1, c_2) = 1.0 - \text{Overlap}(\text{Entities}(c_1), \text{Entities}(c_2))$$

### 4.2. Historiographical Conflict Entropy
Let a historical event $E$ have $M$ competing narrative accounts across our collection, with normalized source authority proportions $p_1, p_2, \dots, p_M$ where $\sum p_m = 1$:
$$H_{\text{conflict}}(E) = -\sum_{m=1}^{M} p_m \log_2(p_m)$$
- If $H_{\text{conflict}}(E) \approx 0$: Uniform historical consensus.
- If $H_{\text{conflict}}(E) > 1.5$: Highly contested historiographical debate. The system displays a multi-perspective split viewer in the frontend rather than declaring a single "truth".

---

## 5. Epistemic Uncertainty Representation `[Project-specific adaptation]`

A single scalar score (e.g., "78.4%") falsely implies precision in historical analysis. We formalize all dimension results as **Interval-Valued Scores** or **Beta Probability Distributions**.

```
    Score Density
         │
         │             Point Estimate: 78.4
         │                    ▼
         │                 ╭──────╮
         │               ╭─╯      ╰─╮
         │             ╭─╯          ╰─╮
         │           ╭─╯              ╰─╮
         └───────────┴────────┴────────┴─────────► Score Scale
                    65.0     78.4     87.0
                    [──── Uncertainty ────]
                           Interval
```

### 5.1. Interval Scoring Formulation
For any evaluated dimension score $S_k$:
$$\mathbf{S}_k = [S_k^{\text{lower}}, S_k^{\text{upper}}] = [S_k - \delta_k, S_k + \delta_k]$$
Where half-width $\delta_k$ is computed from evidence density and contradiction level:
$$\delta_k = \frac{\Delta_{\max}}{1 + \ln(1 + \sum w_i)} + \beta \cdot H_{\text{conflict}}$$
- For pristine records with abundant multi-witness archives, $\delta_k \to 2.5$ points.
- For damaged ancient fragments with single-source testimony, $\delta_k \to 25.0$ points.

### 5.2. Beta Distribution Representation
Where parametric probability density is required for Bayesian filtering:
$$f(s; \alpha, \beta) = \frac{1}{\text{B}(\alpha, \beta)} s^{\alpha - 1} (1 - s)^{\beta - 1}, \quad s \in [0, 1]$$
- $\alpha = 1 + \sum \text{Positive Evidence Weight}$
- $\beta = 1 + \sum \text{Negative Distortion Weight}$

The Expected Score and Variance are:
$$\mathbb{E}[S] = \frac{\alpha}{\alpha + \beta}, \quad \text{Var}(S) = \frac{\alpha \beta}{(\alpha + \beta)^2 (\alpha + \beta + 1)}$$

---

## 6. Threshold-Based Classification & Hard Gating `[Project-specific adaptation]`

Evaluation results are mapped into discrete archival classifications governed by strict mathematical gating predicates:

| Classification | Hard Gating Predicates | Action / Platform Display |
| :--- | :--- | :--- |
| **Archival Gold Standard** | $\text{ATI} \ge 85.0 \;\land\; \text{SVT-18} \ge 17 \;\land\; \delta \le 5.0 \;\land\; P_{\text{sacred}} = 0$ | Full public discovery, IIIF manifest certified, knowledge graph anchor node. |
| **Substantiated Record** | $70.0 \le \text{ATI} < 85.0 \;\land\; \text{SVT-18} \ge 15 \;\land\; \delta \le 12.0$ | Standard indexing in `/explore`, verified metadata badge. |
| **Contested Historical Record** | $H_{\text{conflict}} > 1.2 \;\lor\; K_{\text{contradiction}} > 0.5$ | Display dual-column historiographical controversy view with opposing citations. |
| **Epistemically Blocked** | Evidence Weight $\sum w_i < 0.5 \;\lor\; \text{Rubric Pending}$ | Aggregate score suppressed (`NULL`); status `BLOCKED`; awaiting human curation. |
| **Quarantined / Sacred** | $P_{\text{sacred}} = 1.0 \;\lor\; \text{SVT-18 Check 10 Fails (Forgery)}$ | Automatic revocation of public access; access level set to `RESTRICTED`. |

---

## 7. Mathematical Rigor: Parameter Specification Table

The following table formally defines every mathematical variable, assumption, scale, interpretation, limitation, and validation protocol across all four frameworks:

| Variable | Framework | Mathematical Domain | Operational Meaning | Core Assumptions | Failure Mode / Limitation | Validation Protocol | Status |
| :--- | :--- | :---: | :--- | :--- | :--- | :--- | :--- |
| $\text{ATI}(d)$ | PRUTL | $[0, 100]$ | Archival Trust Index | Multi-criteria weights sum to 1.0; SVT-18 pass ratio scales score. | Sensitive to uncalibrated weights $\alpha_k$. | Blind testing against known forged vs genuine manuscripts. | `[Project-specific adaptation]` |
| $\Phi_{\text{SVT}}(d)$ | PRUTL | $[0, 1]$ | SVT-18 Diagnostic Pass Ratio | 18 checkpoints are equally weighted in screening. | Some checks require subjective paleographic judgment. | Inter-rater curator agreement ($>0.85$ Cohen's kappa). | `[Officially documented / Project adaptation]` |
| $\lambda$ | PRUTL | $[1.0, 2.0]$ | Asymmetric Penalty Parameter | Fabricated evidence degrades trust more than positive evidence builds it. | If $\lambda$ is set too high, single minor clerical errors destroy score. | Sensitivity analysis across varying penalty thresholds. | `[Project-specific adaptation]` |
| $\text{AMI}(C)$ | PASSIONIT | $[0, 100]$ | Archival Maturity Index | 28 process areas follow CMM Levels 0–5; modulated by entropy. | Assumes institutional self-reports reflect ground truth. | Fixity audit log verification in automated storage layer. | `[Project-specific adaptation]` |
| $H(M)$ | PASSIONIT | $[0, 1]$ | Metadata Shannon Entropy | Measures uniform presence of mandatory Dublin Core fields. | High completeness of false metadata still yields high entropy. | Cross-check with PRUTL Trust score. | `[Project-specific adaptation]` |
| $\text{ESI}(d)$ | KALKI | $[0, 100]$ | Epochal Shift Index | Graph centrality and long-tail temporal resonance measure historical turning points. | Historiographical bias in graph density (Eurocentric / colonial density). | Normalization across regional collection subgraphs. | `[Project-specific adaptation]` |
| $\mu$ | KALKI | $[0.1, 2.0]$ | Civilizational Memory Exponent | Power-law resonance decay exponent across elapsed centuries. | Hard to calibrate for events under 50 years old. | Historical retrospective citation analysis. | `[Project-specific adaptation]` |
| $F_{\text{faith}}(d)$ | AIDHARMA | $[0, 1]$ | AI Faithfulness Metric | Natural Language Inference (NLI) entailment between chunk and extracted JSON. | NLI models themselves can have subtle reasoning failures. | Human curator sample audit of 500 generated extractions. | `[Project-specific adaptation]` |
| $D_{\text{disp}}$ | AIDHARMA | $[0, 1]$ | Cultural Disparity Index | Disparity in retrieval NDCG@10 between dominant and vernacular languages. | Assumes test queries are culturally representative. | Bilingual historical domain expert test suites. | `[Project-specific adaptation]` |
| $P_{\text{sacred}}$ | AIDHARMA | $\{0, 1\}$ | Sacred Data Breach Flag | Binary indicator of sacred/restricted cultural asset exposure. | Depends on accurate cultural tradition tagging during ingest. | Mandatory curator review before classification change. | `[Source-derived interpretation / Project adaptation]` |

---

## 8. Validation Protocols & Reproducibility Standards

To ensure scientific validity before deploying these models in production:
1. **Gold Benchmark Test Suite:** Assemble an annotated benchmark of 100 historical documents spanning verified genuine items, disputed colonial accounts, and known historical forgeries.
2. **Monte Carlo Sensitivity Analysis:** Perturb criteria weights by $\pm 20\%$ to verify that document ranking remains stable (Spearman rank correlation $\rho > 0.90$).
3. **Curator Inter-Rater Reliability:** Compute Fleiss' Kappa across three independent human curators evaluating identical documents. The model is considered valid only if automated scoring matches human consensus within the 95% confidence band.
