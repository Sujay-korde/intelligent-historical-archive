'use client';

import React, { useEffect, useState } from 'react';
import {
  ShieldCheck,
  ShieldAlert,
  Award,
  AlertTriangle,
  Layers,
  Sparkles,
  Filter,
  RefreshCw,
  ExternalLink,
  BookOpen,
  CheckCircle2,
  XCircle,
  FileText,
  UserCheck,
} from 'lucide-react';
import {
  ArchiveAssessmentRunSummary,
  AssessmentFrameworkItem,
  fetchAllAssessmentRuns,
  fetchAssessmentFrameworks,
} from '../../lib/api';

const FRAMEWORK_SPECS = [
  {
    code: 'PRUTL',
    name: 'PRUTL Provenance & Reliability',
    level: 'Micro-Level (Atomic Record)',
    color: 'var(--color-accent-oxblood)',
    bgColor: 'var(--color-accent-oxblood-subtle)',
    borderColor: '#E8C5C5',
    model: 'SVT-18 Matrix + Dempster-Shafer Evidence Combination',
    dimensions: 'Peace, Respect, Unity, Trust (0.30), Love',
    gate: 'Fails SVT-18 Check 10 (Absence of Forgery) → Aggregate Score BLOCKED / NULL',
    summary:
      'Evaluates epistemic reliability, material fixity, scribal lineage, and absence of fabrications. Prevents forged artifacts from polluting downstream retrieval.',
  },
  {
    code: 'PASSIONIT',
    name: 'PASSIONIT Archival Maturity',
    level: 'Meso-Level (Institutional Batch)',
    color: 'var(--color-success)',
    bgColor: 'var(--color-success-tint)',
    borderColor: 'var(--color-paper-border)',
    model: '7 Dimensions, 28 Process Areas (CMM 0–5) + Shannon Entropy H(M)',
    dimensions: 'Probing, Acting, Scoping, Setting, Innovating, Owning, Nurturing',
    gate: 'Maturity < CMM Level 2 restricts automated open-access certification',
    summary:
      'Quantifies operational maturity of custodial workflows, ISO 14721 OAIS conformance, BagIt fixity verification, and Shannon entropy over metadata field population.',
  },
  {
    code: 'KALKI',
    name: 'KALKI Longitudinal Impact',
    level: 'Macro-Level (Civilizational Horizon)',
    color: 'var(--color-accent-gold)',
    bgColor: 'var(--color-accent-gold-subtle)',
    borderColor: 'var(--color-accent-gold-border)',
    model: 'Epochal Shift Index (ESI) + Katz / PageRank Eigenvector Centrality',
    dimensions: 'Kala (0.25), Avatara (0.25), Laya (0.20), Krama (0.15), Itihasa (0.15)',
    gate: 'ESI < 50.0 classified as Routine Administrative Maintenance (Zero Epochal Inflection)',
    summary:
      'Measures historical transformative agency, paradigm dissolution (Laya), systemic reorganization (Krama), and long-term citation cascades in the historical knowledge graph.',
  },
  {
    code: 'AIDHARMA',
    name: 'AIDHARMA Ethical AI Guardrails',
    level: 'Meta-Level (AI Model & Ethics)',
    color: 'var(--color-accent-gold)',
    bgColor: 'var(--color-accent-gold-subtle)',
    borderColor: 'var(--color-accent-gold-border)',
    model: 'NLI Entailment Faithfulness (Ffaith) + Sacred Data Circuit Breaker (Psacred)',
    dimensions: 'Satya (0.30), Asteya (0.25), Ahimsa (0.20), Swadharma (0.15), Aparigraha (0.10)',
    gate: 'Psacred = 1.0 (Sacred/Initiatic Data) → BLOCKS direct AI generation & public indexing',
    summary:
      'Ensures AI models respect sacred customary boundaries, practice truthfulness (Satya) with zero hallucination, attribute custodial lineages (Asteya), and prevent cultural harm (Ahimsa).',
  },
];

export default function FrameworksGovernancePage() {
  const [frameworks, setFrameworks] = useState<AssessmentFrameworkItem[]>([]);
  const [runs, setRuns] = useState<ArchiveAssessmentRunSummary[]>([]);
  const [loading, setLoading] = useState<boolean>(true);
  const [selectedFramework, setSelectedFramework] = useState<string>('ALL');
  const [selectedStatus, setSelectedStatus] = useState<string>('ALL');

  const loadData = async () => {
    setLoading(true);
    try {
      const [fws, rns] = await Promise.all([
        fetchAssessmentFrameworks().catch(() => []),
        fetchAllAssessmentRuns({ limit: 100 }).catch(() => []),
      ]);
      setFrameworks(fws);
      setRuns(rns);
    } catch (err) {
      console.error('Failed to load frameworks governance data:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();
  }, []);

  const filteredRuns = runs.filter((r) => {
    const matchFw = selectedFramework === 'ALL' || r.framework_code === selectedFramework;
    const matchStatus = selectedStatus === 'ALL' || r.run_status === selectedStatus;
    return matchFw && matchStatus;
  });

  const completedCount = runs.filter((r) => r.run_status === 'COMPLETED').length;
  const blockedCount = runs.filter((r) => r.run_status === 'BLOCKED').length;

  return (
    <div style={{ minHeight: '100vh', backgroundColor: 'var(--color-paper-base)' }}>
      <main className="container-research" style={{ paddingTop: '2.5rem', paddingBottom: '5rem' }}>
        {/* Header Hero */}
        <div style={{ marginBottom: '2.5rem' }}>
          <div
            style={{
              display: 'flex',
              alignItems: 'center',
              gap: '0.5rem',
              fontSize: '0.75rem',
              fontWeight: 600,
              textTransform: 'uppercase',
              letterSpacing: '0.06em',
              color: 'var(--color-accent-oxblood)',
              marginBottom: '0.4rem',
            }}
          >
            <ShieldCheck size={16} />
            <span>Analytical Architecture &amp; Epistemic Governance</span>
          </div>

          <h1
            className="font-display"
            style={{
              fontSize: '2.4rem',
              fontWeight: 600,
              color: 'var(--color-ink-primary)',
              margin: '0 0 0.5rem',
            }}
          >
            The Four Analytical Frameworks
          </h1>
          <p
            style={{
              fontSize: '1rem',
              color: 'var(--color-ink-secondary)',
              maxWidth: '880px',
              lineHeight: 1.5,
              margin: 0,
            }}
          >
            Authoritative implementation of Dr. Prakash Sharma, Sanatan Labs, and Kalki Museum research
            ecosystem. Unifies micro epistemic verification (<strong>PRUTL</strong>), institutional maturity (<strong>PASSIONIT</strong>),
            epochal impact (<strong>KALKI</strong>), and ethical AI stewardship (<strong>AIDHARMA</strong>) under formal mathematical models and strict gated execution.
          </p>
        </div>

        {/* Global Governance Metrics Banner */}
        <div
          style={{
            display: 'grid',
            gridTemplateColumns: 'repeat(4, 1fr)',
            gap: '1rem',
            marginBottom: '2.5rem',
          }}
        >
          <div
            style={{
              backgroundColor: 'var(--color-paper-surface)',
              border: '1px solid var(--color-paper-border)',
              borderRadius: 'var(--radius-xs)',
              padding: '1.25rem 1.4rem',
            }}
          >
            <span style={{ fontSize: '0.75rem', color: 'var(--color-ink-muted)', textTransform: 'uppercase' }}>
              Active Frameworks
            </span>
            <div
              style={{
                fontSize: '1.8rem',
                fontWeight: 700,
                color: 'var(--color-ink-primary)',
                fontFamily: 'monospace',
                marginTop: '0.2rem',
              }}
            >
              4 Active
            </div>
            <span style={{ fontSize: '0.75rem', color: 'var(--color-success)', fontWeight: 600 }}>
              v1.0-draft Specification
            </span>
          </div>

          <div
            style={{
              backgroundColor: 'var(--color-paper-surface)',
              border: '1px solid var(--color-paper-border)',
              borderRadius: 'var(--radius-xs)',
              padding: '1.25rem 1.4rem',
            }}
          >
            <span style={{ fontSize: '0.75rem', color: 'var(--color-ink-muted)', textTransform: 'uppercase' }}>
              Completed Evaluations
            </span>
            <div
              style={{
                fontSize: '1.8rem',
                fontWeight: 700,
                color: 'var(--color-success)',
                fontFamily: 'var(--font-mono)',
                marginTop: '0.2rem',
              }}
            >
              {completedCount}
            </div>
            <span style={{ fontSize: '0.75rem', color: 'var(--color-ink-muted)' }}>
              Mathematically Scored
            </span>
          </div>

          <div
            style={{
              backgroundColor: 'var(--color-paper-surface)',
              border: '1px solid var(--color-paper-border)',
              borderRadius: 'var(--radius-xs)',
              padding: '1.25rem 1.4rem',
            }}
          >
            <span style={{ fontSize: '0.75rem', color: 'var(--color-ink-muted)', textTransform: 'uppercase' }}>
              Gated / Suppressed Runs
            </span>
            <div
              style={{
                fontSize: '1.8rem',
                fontWeight: 700,
                color: 'var(--color-accent-oxblood)',
                fontFamily: 'monospace',
                marginTop: '0.2rem',
              }}
            >
              {blockedCount}
            </div>
            <span style={{ fontSize: '0.75rem', color: 'var(--color-accent-oxblood)', fontWeight: 600 }}>
              Circuit Breakers Enforced
            </span>
          </div>

          <div
            style={{
              backgroundColor: 'var(--color-paper-surface)',
              border: '1px solid var(--color-paper-border)',
              borderRadius: 'var(--radius-xs)',
              padding: '1.25rem 1.4rem',
            }}
          >
            <span style={{ fontSize: '0.75rem', color: 'var(--color-ink-muted)', textTransform: 'uppercase' }}>
              Archival Records Ready
            </span>
            <div
              style={{
                fontSize: '1.8rem',
                fontWeight: 700,
                color: 'var(--color-accent-gold)',
                fontFamily: 'monospace',
                marginTop: '0.2rem',
              }}
            >
              100 Records
            </div>
            <span style={{ fontSize: '0.75rem', color: 'var(--color-ink-muted)' }}>
              103 768-dim Embeddings
            </span>
          </div>
        </div>

        {/* 4 Framework Specification Cards */}
        <section style={{ marginBottom: '3.5rem' }}>
          <div style={{ marginBottom: '1.25rem' }}>
            <h2
              className="font-display"
              style={{
                fontSize: '1.6rem',
                fontWeight: 600,
                color: 'var(--color-ink-primary)',
                margin: 0,
              }}
            >
              Architectural Specifications &amp; Gating Constraints
            </h2>
            <p style={{ fontSize: '0.85rem', color: 'var(--color-ink-muted)', marginTop: '0.25rem' }}>
              Orthogonal division of responsibilities with zero cross-framework role overlap.
            </p>
          </div>

          <div
            style={{
              display: 'grid',
              gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))',
              gap: '1.25rem',
            }}
          >
            {FRAMEWORK_SPECS.map((fw) => (
              <div
                key={fw.code}
                style={{
                  backgroundColor: 'var(--color-paper-base)',
                  border: `1px solid ${fw.borderColor}`,
                  borderRadius: 'var(--radius-xs)',
                  padding: '1.5rem',
                  display: 'flex',
                  flexDirection: 'column',
                  justifyContent: 'space-between',
                  boxShadow: 'var(--shadow-sm)',
                }}
              >
                <div>
                  <div
                    style={{
                      display: 'flex',
                      justifyContent: 'space-between',
                      alignItems: 'center',
                      marginBottom: '0.5rem',
                    }}
                  >
                    <span
                      style={{
                        fontSize: '1.15rem',
                        fontWeight: 700,
                        color: fw.color,
                        letterSpacing: '0.04em',
                      }}
                    >
                      {fw.code}
                    </span>
                    <span
                      style={{
                        fontSize: '0.65rem',
                        fontWeight: 700,
                        textTransform: 'uppercase',
                        padding: '0.15rem 0.45rem',
                        borderRadius: 'var(--radius-xs)',
                        backgroundColor: fw.bgColor,
                        color: fw.color,
                      }}
                    >
                      {fw.level}
                    </span>
                  </div>

                  <h3
                    style={{
                      fontSize: '0.95rem',
                      fontWeight: 600,
                      color: 'var(--color-ink-primary)',
                      marginBottom: '0.6rem',
                    }}
                  >
                    {fw.name}
                  </h3>

                  <p
                    style={{
                      fontSize: '0.825rem',
                      color: 'var(--color-ink-secondary)',
                      lineHeight: 1.45,
                      marginBottom: '1rem',
                    }}
                  >
                    {fw.summary}
                  </p>

                  <div
                    style={{
                      fontSize: '0.75rem',
                      color: 'var(--color-ink-muted)',
                      borderTop: '1px solid var(--color-paper-border)',
                      paddingTop: '0.75rem',
                      display: 'flex',
                      flexDirection: 'column',
                      gap: '0.35rem',
                    }}
                  >
                    <div>
                      <strong style={{ color: 'var(--color-ink-primary)' }}>Dimensions: </strong>
                      {fw.dimensions}
                    </div>
                    <div>
                      <strong style={{ color: 'var(--color-ink-primary)' }}>Model: </strong>
                      {fw.model}
                    </div>
                  </div>
                </div>

                <div
                  style={{
                    marginTop: '1.25rem',
                    padding: '0.65rem 0.85rem',
                    backgroundColor: 'var(--color-paper-surface)',
                    border: '1px dashed var(--color-paper-border)',
                    borderRadius: 'var(--radius-xs)',
                    fontSize: '0.725rem',
                    color: fw.color,
                    fontWeight: 500,
                  }}
                >
                  ⚠️ <strong>Constraint: </strong>
                  {fw.gate}
                </div>
              </div>
            ))}
          </div>
        </section>

        {/* Live Evaluation Audit Runs Log */}
        <section>
          <div
            style={{
              display: 'flex',
              justifyContent: 'space-between',
              alignItems: 'center',
              borderBottom: '1px solid var(--color-paper-border)',
              paddingBottom: '1rem',
              marginBottom: '1.5rem',
            }}
          >
            <div>
              <h2
                className="font-display"
                style={{
                  fontSize: '1.6rem',
                  fontWeight: 600,
                  color: 'var(--color-ink-primary)',
                  margin: 0,
                }}
              >
                Archive Assessment Runs &amp; Audit Log
              </h2>
              <p style={{ fontSize: '0.85rem', color: 'var(--color-ink-muted)', marginTop: '0.2rem' }}>
                Inspect real-time evaluation runs, circuit breaker interventions, and human-in-the-loop reviews.
              </p>
            </div>

            <button
              type="button"
              onClick={loadData}
              disabled={loading}
              style={{
                display: 'inline-flex',
                alignItems: 'center',
                gap: '0.4rem',
                background: 'none',
                border: '1px solid var(--color-paper-border)',
                borderRadius: 'var(--radius-xs)',
                padding: '0.45rem 0.75rem',
                fontSize: '0.8rem',
                color: 'var(--color-ink-secondary)',
                cursor: 'pointer',
              }}
            >
              <RefreshCw size={13} className={loading ? 'animate-spin' : ''} />
              <span>Refresh Log</span>
            </button>
          </div>

          {/* Filters Bar */}
          <div
            style={{
              display: 'flex',
              justifyContent: 'space-between',
              alignItems: 'center',
              marginBottom: '1.5rem',
              fontSize: '0.825rem',
            }}
          >
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
              <span style={{ color: 'var(--color-ink-muted)', fontWeight: 500 }}>Framework:</span>
              {['ALL', 'PRUTL', 'PASSIONIT', 'KALKI', 'AIDHARMA'].map((code) => (
                <button
                  key={code}
                  type="button"
                  onClick={() => setSelectedFramework(code)}
                  style={{
                    background: selectedFramework === code ? 'var(--color-accent-oxblood)' : 'none',
                    color: selectedFramework === code ? '#FFF' : 'var(--color-ink-secondary)',
                    border: '1px solid var(--color-paper-border)',
                    borderRadius: 'var(--radius-xs)',
                    padding: '0.25rem 0.65rem',
                    cursor: 'pointer',
                    fontWeight: 600,
                    fontSize: '0.75rem',
                  }}
                >
                  {code}
                </button>
              ))}
            </div>

            <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
              <span style={{ color: 'var(--color-ink-muted)', fontWeight: 500 }}>Status:</span>
              {['ALL', 'COMPLETED', 'BLOCKED'].map((st) => (
                <button
                  key={st}
                  type="button"
                  onClick={() => setSelectedStatus(st)}
                  style={{
                    background: selectedStatus === st ? 'var(--color-ink-primary)' : 'none',
                    color: selectedStatus === st ? '#FFF' : 'var(--color-ink-secondary)',
                    border: '1px solid var(--color-paper-border)',
                    borderRadius: 'var(--radius-xs)',
                    padding: '0.25rem 0.65rem',
                    cursor: 'pointer',
                    fontWeight: 600,
                    fontSize: '0.75rem',
                  }}
                >
                  {st}
                </button>
              ))}
            </div>
          </div>

          {/* Runs Table */}
          {filteredRuns.length > 0 ? (
            <div
              style={{
                backgroundColor: 'var(--color-paper-base)',
                border: '1px solid var(--color-paper-border)',
                borderRadius: 'var(--radius-xs)',
                overflow: 'hidden',
              }}
            >
              <table style={{ width: '100%', borderCollapse: 'collapse', textAlign: 'left', fontSize: '0.85rem' }}>
                <thead>
                  <tr
                    style={{
                      backgroundColor: 'var(--color-paper-surface)',
                      borderBottom: '1px solid var(--color-paper-border)',
                      color: 'var(--color-ink-muted)',
                      fontSize: '0.75rem',
                      textTransform: 'uppercase',
                      letterSpacing: '0.04em',
                    }}
                  >
                    <th style={{ padding: '0.85rem 1.25rem' }}>Framework</th>
                    <th style={{ padding: '0.85rem 1.25rem' }}>Document Record</th>
                    <th style={{ padding: '0.85rem 1rem' }}>Status</th>
                    <th style={{ padding: '0.85rem 1rem' }}>Score</th>
                    <th style={{ padding: '0.85rem 1rem' }}>Dimensions</th>
                    <th style={{ padding: '0.85rem 1rem' }}>Human Review</th>
                    <th style={{ padding: '0.85rem 1.25rem', textAlign: 'right' }}>Actions</th>
                  </tr>
                </thead>
                <tbody>
                  {filteredRuns.map((r, i) => {
                    const isBlocked = r.run_status === 'BLOCKED';
                    return (
                      <tr
                        key={r.run_id}
                        style={{
                          borderBottom: i < filteredRuns.length - 1 ? '1px solid var(--color-paper-border)' : 'none',
                          backgroundColor: i % 2 === 0 ? 'var(--color-paper-base)' : 'var(--color-paper-surface)',
                        }}
                      >
                        <td style={{ padding: '1rem 1.25rem' }}>
                          <span
                            style={{
                              fontWeight: 700,
                              color:
                                r.framework_code === 'PRUTL'
                                  ? 'var(--color-accent-oxblood)'
                                  : r.framework_code === 'PASSIONIT'
                                  ? '#2D5A3F'
                                  : r.framework_code === 'KALKI'
                                  ? 'var(--color-accent-gold)'
                                  : '#593D88',
                            }}
                          >
                            {r.framework_code}
                          </span>
                        </td>

                        <td style={{ padding: '1rem 1.25rem', maxWidth: '320px' }}>
                          <a
                            href={`/documents/${r.document_id}`}
                            style={{
                              color: 'var(--color-ink-primary)',
                              textDecoration: 'none',
                              fontWeight: 600,
                              display: 'block',
                              overflow: 'hidden',
                              textOverflow: 'ellipsis',
                              whiteSpace: 'nowrap',
                            }}
                          >
                            {r.document_title}
                          </a>
                          <span
                            style={{
                              fontSize: '0.725rem',
                              color: 'var(--color-ink-muted)',
                              display: 'block',
                              overflow: 'hidden',
                              textOverflow: 'ellipsis',
                              whiteSpace: 'nowrap',
                              marginTop: '0.15rem',
                            }}
                          >
                            {r.evaluation_summary}
                          </span>
                        </td>

                        <td style={{ padding: '1rem 1rem' }}>
                          <span
                            style={{
                              fontSize: '0.675rem',
                              fontWeight: 700,
                              textTransform: 'uppercase',
                              padding: '0.15rem 0.5rem',
                              borderRadius: 'var(--radius-xs)',
                              backgroundColor: isBlocked ? 'var(--color-accent-oxblood-subtle)' : 'var(--color-success-tint)',
                              color: isBlocked ? 'var(--color-accent-oxblood)' : 'var(--color-success)',
                              border: `1px solid ${isBlocked ? '#E8C5C5' : '#C5E0CC'}`,
                            }}
                          >
                            {r.run_status}
                          </span>
                        </td>

                        <td style={{ padding: '1rem 1rem', fontFamily: 'monospace', fontWeight: 700 }}>
                          {r.aggregate_score !== null ? (
                            <span style={{ color: 'var(--color-ink-primary)' }}>
                              {r.aggregate_score.toFixed(1)} / 100
                            </span>
                          ) : (
                            <span style={{ color: 'var(--color-accent-oxblood)' }}>NULL (Gated)</span>
                          )}
                        </td>

                        <td style={{ padding: '1rem 1rem', color: 'var(--color-ink-secondary)' }}>
                          {r.dimensions_count} evaluated
                        </td>

                        <td style={{ padding: '1rem 1rem' }}>
                          {r.reviews_count > 0 ? (
                            <span style={{ color: '#2D5A3F', fontWeight: 600, fontSize: '0.75rem' }}>
                              ✓ Audited ({r.reviews_count})
                            </span>
                          ) : (
                            <span style={{ color: 'var(--color-ink-muted)', fontSize: '0.75rem' }}>
                              Pending
                            </span>
                          )}
                        </td>

                        <td style={{ padding: '1rem 1.25rem', textAlign: 'right' }}>
                          <a
                            href={`/documents/${r.document_id}`}
                            className="btn-archival btn-oxblood"
                            style={{ fontSize: '0.75rem', padding: '0.35rem 0.65rem' }}
                          >
                            Inspect →
                          </a>
                        </td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
          ) : (
            <div
              style={{
                textAlign: 'center',
                padding: '3rem 1rem',
                backgroundColor: 'var(--color-paper-base)',
                border: '1px dashed var(--color-paper-border)',
                borderRadius: 'var(--radius-xs)',
                color: 'var(--color-ink-muted)',
              }}
            >
              No evaluation runs match the selected filters.
            </div>
          )}
        </section>
      </main>
    </div>
  );
}

