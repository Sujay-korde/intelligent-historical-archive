'use client';

import React, { useEffect, useState } from 'react';
import {
  ShieldCheck,
  ShieldAlert,
  Award,
  AlertTriangle,
  CheckCircle2,
  XCircle,
  Info,
  ChevronDown,
  ChevronUp,
  FileText,
  UserCheck,
  RefreshCw,
  Sparkles,
  BookOpen,
  Send,
} from 'lucide-react';
import {
  AssessmentRunItem,
  fetchDocumentAssessments,
  triggerAssessment,
} from '../lib/api';

interface FrameworkAssessmentViewProps {
  documentId: string;
}

type FrameworkTab = 'PRUTL' | 'PASSIONIT' | 'KALKI' | 'AIDHARMA';

const FRAMEWORK_METADATA: Record<
  FrameworkTab,
  {
    title: string;
    subtitle: string;
    scope: string;
    description: string;
    diagnosticModel: string;
    color: string;
  }
> = {
  PRUTL: {
    title: 'PRUTL Reliability & Anti-Forgery',
    subtitle: 'Micro-Level Epistemic Authenticity',
    scope: 'Atomic Document Record',
    description:
      'Evaluates source authenticity, scribal integrity, material fixity, and absence of fabrications using the SVT-18 (Sarva-Vyuha Tantra) 18-point anti-forgery diagnostic matrix and Dempster-Shafer evidence fusion.',
    diagnosticModel: 'SVT-18 Matrix + Dempster-Shafer Combination',
    color: 'var(--color-accent-oxblood)',
  },
  PASSIONIT: {
    title: 'PASSIONIT Archival Maturity',
    subtitle: 'Meso-Level Operational Process CMM',
    scope: 'Institutional Batch & Pipeline',
    description:
      'Measures institutional digitization, custodial governance, preservation protocols, and metadata completeness across 7 Dimensions (P-A-S-S-I-O-N) and 28 Process Areas mapped to CMM Levels 0–5.',
    diagnosticModel: '28 Process Areas (CMM 0–5) + Shannon Entropy H(M)',
    color: 'var(--color-success)',
  },
  KALKI: {
    title: 'KALKI Longitudinal Impact',
    subtitle: 'Macro-Level Epochal Inflection',
    scope: 'Historical & Civilizational Significance',
    description:
      'Quantifies historical transformative resonance, institutional dissolution (Laya), paradigm emergence (Krama), and long-term citation cascades through the Epochal Shift Index (ESI) and knowledge graph centrality.',
    diagnosticModel: 'Epochal Shift Index (ESI) + Katz/PageRank Centrality',
    color: 'var(--color-accent-gold)',
  },
  AIDHARMA: {
    title: 'AIDHARMA Ethical AI Guardrails',
    subtitle: 'Meta-Level Dharmic Stewardship',
    scope: 'AI Model Safety & Sacred Heritage',
    description:
      'Governs ethical AI presentation, strict NLI entailment faithfulness (Satya), proper custodial attribution (Asteya), and cultural non-harm (Ahimsa), enforcing circuit breakers for sacred/initiatic heritage.',
    diagnosticModel: 'NLI Faithfulness Gate + Sacred Data Circuit Breaker (Psacred)',
    color: 'var(--color-accent-gold)',
  },
};

export default function FrameworkAssessmentView({
  documentId,
}: FrameworkAssessmentViewProps) {
  const [runs, setRuns] = useState<AssessmentRunItem[]>([]);
  const [loading, setLoading] = useState<boolean>(true);
  const [activeTab, setActiveTab] = useState<FrameworkTab>('PRUTL');
  const [triggering, setTriggering] = useState<boolean>(false);
  const [reviewOpen, setReviewOpen] = useState<boolean>(false);
  const [reviewAction, setReviewAction] = useState<string>('APPROVED');
  const [reviewComments, setReviewComments] = useState<string>('');
  const [actionMessage, setActionMessage] = useState<string | null>(null);

  const loadAssessments = async () => {
    setLoading(true);
    try {
      const data = await fetchDocumentAssessments(documentId);
      setRuns(data);
      // Auto-select tab with active run if available
      if (data.length > 0) {
        const matchingTab = (['PRUTL', 'PASSIONIT', 'KALKI', 'AIDHARMA'] as FrameworkTab[]).find(
          (t) => data.some((r) => r.framework_code === t),
        );
        if (matchingTab) setActiveTab(matchingTab);
      }
    } catch (e: any) {
      console.error('Failed to load document assessments:', e);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (documentId) {
      loadAssessments();
    }
  }, [documentId]);

  const handleTrigger = async (code: FrameworkTab) => {
    setTriggering(true);
    setActionMessage(null);
    try {
      await triggerAssessment(documentId, code, 'curator-dashboard-user');
      setActionMessage(`Evaluation run initiated for ${code}.`);
      await loadAssessments();
    } catch (err: any) {
      setActionMessage(`Error: ${err.message || 'Trigger failed'}`);
    } finally {
      setTriggering(false);
    }
  };

  const currentRun = runs.find((r) => r.framework_code === activeTab);
  const meta = FRAMEWORK_METADATA[activeTab];

  return (
    <section
      className="archival-panel"
      style={{
        padding: '2rem 2.25rem',
        marginTop: '3rem',
        border: '1px solid var(--color-paper-border)',
        borderRadius: 'var(--radius-sm)',
        backgroundColor: 'var(--color-paper-base)',
      }}
    >
      {/* Header */}
      <div
        style={{
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'flex-start',
          borderBottom: '1px solid var(--color-paper-border)',
          paddingBottom: '1.25rem',
          marginBottom: '1.75rem',
        }}
      >
        <div>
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
              marginBottom: '0.35rem',
            }}
          >
            <Sparkles size={15} />
            <span>Analytical Frameworks Evaluation Engine</span>
          </div>
          <h2
            className="font-display"
            style={{
              fontSize: '1.9rem',
              fontWeight: 600,
              color: 'var(--color-ink-primary)',
              margin: 0,
            }}
          >
            Multi-Tier Epistemic & Cultural Assessments
          </h2>
          <p
            style={{
              fontSize: '0.875rem',
              color: 'var(--color-ink-muted)',
              marginTop: '0.35rem',
              maxWidth: '750px',
            }}
          >
            Formal evaluation under Dr. Prakash Sharma &amp; Sanatan Labs research frameworks:
            PRUTL, PASSIONIT, KALKI, and AIDHARMA. Enforces strict mathematical models and gated execution.
          </p>
        </div>

        <button
          type="button"
          onClick={loadAssessments}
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
          <span>Refresh</span>
        </button>
      </div>

      {actionMessage && (
        <div
          style={{
            padding: '0.75rem 1rem',
            marginBottom: '1.5rem',
            backgroundColor: 'var(--color-accent-gold-subtle)',
            border: '1px solid var(--color-accent-gold-border)',
            borderRadius: 'var(--radius-xs)',
            fontSize: '0.85rem',
            color: 'var(--color-ink-primary)',
          }}
        >
          {actionMessage}
        </div>
      )}

      {/* 4 Framework Tabs */}
      <div
        style={{
          display: 'grid',
          gridTemplateColumns: 'repeat(4, 1fr)',
          gap: '0.75rem',
          marginBottom: '2rem',
        }}
      >
        {(['PRUTL', 'PASSIONIT', 'KALKI', 'AIDHARMA'] as FrameworkTab[]).map((tab) => {
          const tabMeta = FRAMEWORK_METADATA[tab];
          const hasRun = runs.find((r) => r.framework_code === tab);
          const isSelected = activeTab === tab;
          const isBlocked = hasRun?.run_status === 'BLOCKED';

          return (
            <button
              key={tab}
              type="button"
              onClick={() => setActiveTab(tab)}
              style={{
                textAlign: 'left',
                padding: '1rem 1.15rem',
                backgroundColor: isSelected
                  ? 'var(--color-paper-surface)'
                  : 'var(--color-paper-base)',
                border: isSelected
                  ? `2px solid ${tabMeta.color}`
                  : '1px solid var(--color-paper-border)',
                borderRadius: 'var(--radius-xs)',
                cursor: 'pointer',
                transition: 'all 0.15s ease',
                position: 'relative',
              }}
            >
              <div
                style={{
                  display: 'flex',
                  justifyContent: 'space-between',
                  alignItems: 'center',
                  marginBottom: '0.35rem',
                }}
              >
                <span
                  style={{
                    fontSize: '1rem',
                    fontWeight: 700,
                    letterSpacing: '0.04em',
                    color: isSelected ? tabMeta.color : 'var(--color-ink-primary)',
                  }}
                >
                  {tab}
                </span>

                {hasRun && (
                  <span
                    style={{
                      fontSize: '0.65rem',
                      fontWeight: 700,
                      textTransform: 'uppercase',
                      padding: '0.15rem 0.45rem',
                      borderRadius: 'var(--radius-xs)',
                      backgroundColor: isBlocked ? 'var(--color-accent-oxblood-subtle)' : 'var(--color-success-tint)',
                      color: isBlocked ? 'var(--color-accent-oxblood)' : 'var(--color-success)',
                      border: `1px solid ${isBlocked ? 'rgba(124,29,38,0.22)' : 'var(--color-success-border)'}`,
                    }}
                  >
                    {isBlocked ? 'BLOCKED' : 'COMPLETED'}
                  </span>
                )}
              </div>

              <div
                style={{
                  fontSize: '0.75rem',
                  color: 'var(--color-ink-muted)',
                  lineHeight: 1.3,
                }}
              >
                {tabMeta.subtitle}
              </div>

              {hasRun && hasRun.aggregate_score !== null && (
                <div
                  style={{
                    marginTop: '0.6rem',
                    fontSize: '1.1rem',
                    fontWeight: 700,
                    color: tabMeta.color,
                    fontFamily: 'monospace',
                  }}
                >
                  {hasRun.aggregate_score.toFixed(1)}
                  <span style={{ fontSize: '0.75rem', color: 'var(--color-ink-muted)' }}>
                    {' '}
                    / 100
                  </span>
                </div>
              )}
            </button>
          );
        })}
      </div>

      {/* Selected Framework Panel Details */}
      <div
        style={{
          border: '1px solid var(--color-paper-border)',
          borderRadius: 'var(--radius-xs)',
          backgroundColor: 'var(--color-paper-surface)',
          padding: '1.75rem',
        }}
      >
        {/* Framework Header Banner */}
        <div
          style={{
            display: 'flex',
            justifyContent: 'space-between',
            alignItems: 'flex-start',
            borderBottom: '1px solid var(--color-paper-border)',
            paddingBottom: '1.25rem',
            marginBottom: '1.5rem',
          }}
        >
          <div>
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
              <span
                style={{
                  fontSize: '0.75rem',
                  fontWeight: 600,
                  textTransform: 'uppercase',
                  padding: '0.2rem 0.5rem',
                  backgroundColor: 'var(--color-paper-elevated)',
                  borderRadius: 'var(--radius-xs)',
                  color: 'var(--color-ink-secondary)',
                }}
              >
                Scope: {meta.scope}
              </span>
              <span style={{ fontSize: '0.75rem', color: 'var(--color-ink-muted)' }}>
                • Methodology: {meta.diagnosticModel}
              </span>
            </div>

            <h3
              className="font-display"
              style={{
                fontSize: '1.5rem',
                fontWeight: 600,
                color: 'var(--color-ink-primary)',
                marginTop: '0.5rem',
                marginBottom: '0.25rem',
              }}
            >
              {meta.title}
            </h3>
            <p
              style={{
                fontSize: '0.85rem',
                color: 'var(--color-ink-secondary)',
                margin: 0,
                maxWidth: '780px',
                lineHeight: 1.45,
              }}
            >
              {meta.description}
            </p>
          </div>

          {!currentRun && (
            <button
              type="button"
              onClick={() => handleTrigger(activeTab)}
              disabled={triggering}
              className="btn-archival btn-oxblood"
              style={{ fontSize: '0.825rem', padding: '0.55rem 1rem' }}
            >
              {triggering ? 'Evaluating...' : `Run ${activeTab} Assessment`}
            </button>
          )}
        </div>

        {/* Assessment Run Content */}
        {currentRun ? (
          <div>
            {/* Run Outcome Header Card */}
            <div
              style={{
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'space-between',
                padding: '1.25rem 1.5rem',
                borderRadius: 'var(--radius-xs)',
                backgroundColor:
                  currentRun.run_status === 'BLOCKED'
                    ? 'var(--color-accent-oxblood-subtle)'
                    : '#FFFFFF',
                border:
                  currentRun.run_status === 'BLOCKED'
                    ? '1px solid rgba(124,29,38,0.25)'
                    : '1px solid var(--color-paper-border)',
                marginBottom: '1.75rem',
              }}
            >
              <div style={{ display: 'flex', alignItems: 'center', gap: '1rem' }}>
                {currentRun.run_status === 'BLOCKED' ? (
                  <ShieldAlert size={34} color="var(--color-accent-oxblood)" />
                ) : (
                  <ShieldCheck size={34} color="var(--color-success)" />
                )}

                <div>
                  <div
                    style={{
                      display: 'flex',
                      alignItems: 'center',
                      gap: '0.6rem',
                      marginBottom: '0.25rem',
                    }}
                  >
                    <strong
                      style={{
                        fontSize: '1rem',
                        color:
                          currentRun.run_status === 'BLOCKED'
                            ? 'var(--color-accent-oxblood)'
                            : 'var(--color-ink-primary)',
                      }}
                    >
                      {currentRun.run_status === 'BLOCKED'
                        ? 'EXECUTION GATED / BLOCKED'
                        : 'ASSESSMENT EVALUATION COMPLETED'}
                    </strong>
                    <span
                      style={{
                        fontSize: '0.75rem',
                        color: 'var(--color-ink-muted)',
                        fontFamily: 'monospace',
                      }}
                    >
                      Model: {currentRun.model_version || 'v1.0-draft'}
                    </span>
                  </div>

                  <p
                    style={{
                      fontSize: '0.85rem',
                      color: 'var(--color-ink-secondary)',
                      margin: 0,
                      maxWidth: '680px',
                    }}
                  >
                    {currentRun.evaluation_summary}
                  </p>
                </div>
              </div>

              {currentRun.aggregate_score !== null ? (
                <div style={{ textAlign: 'right' }}>
                  <div
                    style={{
                      fontSize: '2.2rem',
                      fontWeight: 700,
                      color: meta.color,
                      fontFamily: 'monospace',
                      lineHeight: 1,
                    }}
                  >
                    {currentRun.aggregate_score.toFixed(1)}
                  </div>
                  <span
                    style={{
                      fontSize: '0.725rem',
                      textTransform: 'uppercase',
                      letterSpacing: '0.05em',
                      color: 'var(--color-ink-muted)',
                    }}
                  >
                    Aggregate Index
                  </span>
                </div>
              ) : (
                <div style={{ textAlign: 'right' }}>
                  <div
                    style={{
                      fontSize: '1.25rem',
                      fontWeight: 700,
                      color: 'var(--color-accent-oxblood)',
                      fontFamily: 'monospace',
                    }}
                  >
                    NULL
                  </div>
                  <span
                    style={{
                      fontSize: '0.7rem',
                      textTransform: 'uppercase',
                      color: 'var(--color-accent-oxblood)',
                      fontWeight: 600,
                    }}
                  >
                    Score Suppressed
                  </span>
                </div>
              )}
            </div>

            {/* Circuit Breaker Reason Box (If Gated) */}
            {currentRun.execution_blocked_reason && (
              <div
                style={{
                  padding: '1.15rem 1.35rem',
                  backgroundColor: '#FFF8F8',
                  border: '1px solid #F1BDBD',
                  borderLeft: '4px solid var(--color-accent-oxblood)',
                  borderRadius: 'var(--radius-xs)',
                  marginBottom: '1.75rem',
                }}
              >
                <div
                  style={{
                    display: 'flex',
                    alignItems: 'center',
                    gap: '0.4rem',
                    color: 'var(--color-accent-oxblood)',
                    fontWeight: 700,
                    fontSize: '0.85rem',
                    marginBottom: '0.4rem',
                    textTransform: 'uppercase',
                    letterSpacing: '0.04em',
                  }}
                >
                  <AlertTriangle size={15} />
                  <span>Circuit Breaker / Gating Constraint Triggered</span>
                </div>
                <p
                  style={{
                    fontSize: '0.875rem',
                    color: 'var(--color-ink-primary)',
                    margin: 0,
                    lineHeight: 1.45,
                  }}
                >
                  {currentRun.execution_blocked_reason}
                </p>
                <div
                  style={{
                    fontSize: '0.75rem',
                    color: 'var(--color-ink-muted)',
                    marginTop: '0.5rem',
                    fontStyle: 'italic',
                  }}
                >
                  Rule: Strict refusal to fabricate scores under uncorroborated, spurious, or sacred restricted conditions.
                </div>
              </div>
            )}

            {/* Evaluated Dimensions */}
            {currentRun.dimensions && currentRun.dimensions.length > 0 && (
              <div style={{ marginBottom: '2rem' }}>
                <h4
                  style={{
                    fontSize: '0.85rem',
                    fontWeight: 700,
                    textTransform: 'uppercase',
                    letterSpacing: '0.05em',
                    color: 'var(--color-ink-primary)',
                    marginBottom: '1rem',
                  }}
                >
                  Evaluated Dimensions &amp; Evidence Citations
                </h4>

                <div
                  style={{
                    display: 'grid',
                    gridTemplateColumns: 'repeat(auto-fit, minmax(300px, 1fr))',
                    gap: '1rem',
                  }}
                >
                  {currentRun.dimensions.map((dim, idx) => (
                    <div
                      key={idx}
                      style={{
                        backgroundColor: 'var(--color-paper-base)',
                        border: '1px solid var(--color-paper-border)',
                        borderRadius: 'var(--radius-xs)',
                        padding: '1rem 1.15rem',
                      }}
                    >
                      <div
                        style={{
                          display: 'flex',
                          justifyContent: 'space-between',
                          alignItems: 'center',
                          marginBottom: '0.4rem',
                        }}
                      >
                        <span
                          style={{
                            fontWeight: 700,
                            fontSize: '0.875rem',
                            textTransform: 'capitalize',
                            color: 'var(--color-ink-primary)',
                          }}
                        >
                          {dim.name}
                        </span>

                        <span
                          style={{
                            fontFamily: 'monospace',
                            fontWeight: 700,
                            fontSize: '0.9rem',
                            color:
                              dim.score !== null && dim.score > 0
                                ? meta.color
                                : 'var(--color-accent-oxblood)',
                          }}
                        >
                          {dim.score !== null ? `${dim.score.toFixed(1)} / 100` : 'BLOCKED'}
                        </span>
                      </div>

                      {/* Progress Bar */}
                      <div
                        style={{
                          height: '5px',
                          backgroundColor: 'var(--color-paper-border)',
                          borderRadius: '2px',
                          overflow: 'hidden',
                          marginBottom: '0.6rem',
                        }}
                      >
                        <div
                          style={{
                            height: '100%',
                            width: `${dim.score || 0}%`,
                            backgroundColor:
                              dim.score && dim.score > 70
                                ? meta.color
                                : dim.score && dim.score > 30
                                ? 'var(--color-accent-gold)'
                                : 'var(--color-accent-oxblood)',
                          }}
                        />
                      </div>

                      <div
                        style={{
                          display: 'flex',
                          justifyContent: 'space-between',
                          fontSize: '0.725rem',
                          color: 'var(--color-ink-muted)',
                        }}
                      >
                        <span>
                          Confidence: {dim.confidence ? `${Math.round(dim.confidence * 100)}%` : 'N/A'}
                        </span>
                        {dim.notes && (
                          <span style={{ color: 'var(--color-accent-oxblood)', fontWeight: 600 }}>
                            {dim.notes}
                          </span>
                        )}
                      </div>

                      {/* Evidence Citations */}
                      {dim.evidence_snippets && dim.evidence_snippets.length > 0 && (
                        <div
                          style={{
                            marginTop: '0.65rem',
                            paddingTop: '0.65rem',
                            borderTop: '1px dashed var(--color-paper-border)',
                            fontSize: '0.75rem',
                            color: 'var(--color-ink-secondary)',
                            fontStyle: 'italic',
                          }}
                        >
                          &ldquo;{dim.evidence_snippets[0].excerpt || JSON.stringify(dim.evidence_snippets[0])}&rdquo;
                        </div>
                      )}
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* Human Audit Reviews */}
            <div>
              <div
                style={{
                  display: 'flex',
                  justifyContent: 'space-between',
                  alignItems: 'center',
                  marginBottom: '0.85rem',
                }}
              >
                <h4
                  style={{
                    fontSize: '0.85rem',
                    fontWeight: 700,
                    textTransform: 'uppercase',
                    letterSpacing: '0.05em',
                    color: 'var(--color-ink-primary)',
                    margin: 0,
                  }}
                >
                  Human-in-the-Loop Audit Reviews
                </h4>

                <span
                  style={{
                    fontSize: '0.75rem',
                    color: 'var(--color-ink-muted)',
                  }}
                >
                  Governed by Archival Reviewers
                </span>
              </div>

              {currentRun.reviews && currentRun.reviews.length > 0 ? (
                <div style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem' }}>
                  {currentRun.reviews.map((rev) => (
                    <div
                      key={rev.id}
                      style={{
                        padding: '0.9rem 1.15rem',
                        backgroundColor: 'var(--color-paper-base)',
                        border: '1px solid var(--color-paper-border)',
                        borderRadius: 'var(--radius-xs)',
                        display: 'flex',
                        alignItems: 'flex-start',
                        gap: '0.75rem',
                      }}
                    >
                      <UserCheck size={18} color="var(--color-accent-oxblood)" />
                      <div style={{ flex: 1 }}>
                        <div
                          style={{
                            display: 'flex',
                            justifyContent: 'space-between',
                            alignItems: 'center',
                            marginBottom: '0.25rem',
                          }}
                        >
                          <span style={{ fontWeight: 600, fontSize: '0.825rem', color: 'var(--color-ink-primary)' }}>
                            Reviewer: {rev.reviewer_id}
                          </span>
                          <span
                            style={{
                              fontSize: '0.675rem',
                              fontWeight: 700,
                              textTransform: 'uppercase',
                              padding: '0.15rem 0.45rem',
                              borderRadius: 'var(--radius-xs)',
                              backgroundColor:
                                rev.action === 'APPROVED'
                                  ? '#EAF4EC'
                                  : rev.action === 'FLAGGED'
                                  ? '#FBEBEB'
                                  : 'var(--color-paper-elevated)',
                              color:
                                rev.action === 'APPROVED'
                                  ? '#2D5A3F'
                                  : rev.action === 'FLAGGED'
                                  ? 'var(--color-accent-oxblood)'
                                  : 'var(--color-ink-secondary)',
                            }}
                          >
                            {rev.action}
                          </span>
                        </div>
                        <p
                          style={{
                            fontSize: '0.825rem',
                            color: 'var(--color-ink-secondary)',
                            margin: 0,
                            lineHeight: 1.4,
                          }}
                        >
                          &ldquo;{rev.comments || 'No comments provided.'}&rdquo;
                        </p>
                      </div>
                    </div>
                  ))}
                </div>
              ) : (
                <p style={{ fontSize: '0.825rem', color: 'var(--color-ink-muted)', fontStyle: 'italic' }}>
                  No human audit reviews recorded yet for this assessment run.
                </p>
              )}
            </div>
          </div>
        ) : (
          <div
            style={{
              textAlign: 'center',
              padding: '3rem 1.5rem',
              backgroundColor: 'var(--color-paper-base)',
              border: '1px dashed var(--color-paper-border)',
              borderRadius: 'var(--radius-xs)',
            }}
          >
            <BookOpen size={36} color="var(--color-ink-muted)" style={{ margin: '0 auto 0.75rem' }} />
            <h4
              style={{
                fontSize: '1.05rem',
                fontWeight: 600,
                color: 'var(--color-ink-primary)',
                marginBottom: '0.35rem',
              }}
            >
              No Assessment Recorded for {activeTab}
            </h4>
            <p
              style={{
                fontSize: '0.85rem',
                color: 'var(--color-ink-muted)',
                maxWidth: '480px',
                margin: '0 auto 1.5rem',
              }}
            >
              This archival record has not yet been processed under the {activeTab} v1.0-draft specification.
              Click below to initiate the evaluation.
            </p>
            <button
              type="button"
              onClick={() => handleTrigger(activeTab)}
              disabled={triggering}
              className="btn-archival btn-oxblood"
              style={{ fontSize: '0.85rem', padding: '0.6rem 1.25rem' }}
            >
              {triggering ? 'Triggering...' : `Initiate ${activeTab} Evaluation`}
            </button>
          </div>
        )}
      </div>
    </section>
  );
}

