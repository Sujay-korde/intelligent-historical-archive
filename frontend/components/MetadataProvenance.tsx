'use client';

import React, { useState } from 'react';
import { Sparkles, Database, ExternalLink, Lock, AlertCircle, Edit3, ChevronDown, ChevronUp } from 'lucide-react';
import { DocumentDetailResponse } from '../lib/api';

interface MetadataProvenanceProps {
  doc: DocumentDetailResponse;
}

export default function MetadataProvenance({ doc }: MetadataProvenanceProps) {
  const [showTechnicalDetails, setShowTechnicalDetails] = useState(false);
  const meta = doc.metadata;
  const aiMeta = meta?.ai_metadata || {};
  const creators = meta?.creators || [];
  const subjects = meta?.subjects || [];
  const locations = meta?.locations || [];
  const provenance = meta?.provenance?.[0] || {};

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '1.25rem' }}>
      {/* 1. Core Archival Metadata */}
      <section
        className="archival-panel"
        style={{
          padding: '1.5rem',
        }}
      >
        <div
          style={{
            display: 'flex',
            alignItems: 'center',
            gap: '0.45rem',
            borderBottom: '1px solid var(--color-paper-border)',
            paddingBottom: '0.75rem',
            marginBottom: '1rem',
          }}
        >
          <Database size={16} color="var(--color-accent-oxblood)" />
          <h3
            style={{
              fontSize: '0.8125rem',
              fontWeight: 600,
              textTransform: 'uppercase',
              letterSpacing: '0.06em',
              color: 'var(--color-ink-primary)',
            }}
          >
            Archival Metadata
          </h3>
        </div>

        <dl
          style={{
            display: 'grid',
            gridTemplateColumns: '125px 1fr',
            rowGap: '0.75rem',
            columnGap: '1rem',
            fontSize: '0.875rem',
          }}
        >
          <dt style={{ color: 'var(--color-ink-muted)', fontWeight: 500 }}>Author:</dt>
          <dd style={{ color: 'var(--color-ink-primary)', fontWeight: 600 }}>
            {creators.length > 0 ? creators.map((c) => c.name).join(', ') : 'Unknown / Unspecified'}
          </dd>

          <dt style={{ color: 'var(--color-ink-muted)', fontWeight: 500 }}>Date:</dt>
          <dd style={{ color: 'var(--color-ink-primary)' }}>
            {meta?.date_raw || meta?.date_start || 'Circa 19th Century'}
            {meta?.date_is_circa ? ' (Circa)' : ''}
          </dd>

          <dt style={{ color: 'var(--color-ink-muted)', fontWeight: 500 }}>Repository:</dt>
          <dd style={{ color: 'var(--color-ink-primary)', textTransform: 'capitalize' }}>
            {doc.source?.replace(/_/g, ' ')}
          </dd>

          <dt style={{ color: 'var(--color-ink-muted)', fontWeight: 500 }}>Format:</dt>
          <dd style={{ color: 'var(--color-ink-primary)', textTransform: 'capitalize' }}>
            {doc.record_type}
          </dd>

          <dt style={{ color: 'var(--color-ink-muted)', fontWeight: 500 }}>Language:</dt>
          <dd style={{ color: 'var(--color-ink-primary)' }}>
            {meta?.language || 'English'}
          </dd>

          {aiMeta.historical_period && (
            <>
              <dt style={{ color: 'var(--color-ink-muted)', fontWeight: 500 }}>Historical Era:</dt>
              <dd style={{ color: 'var(--color-ink-primary)' }}>
                {aiMeta.historical_period}
              </dd>
            </>
          )}

          {locations.length > 0 && (
            <>
              <dt style={{ color: 'var(--color-ink-muted)', fontWeight: 500 }}>Locations:</dt>
              <dd style={{ color: 'var(--color-ink-secondary)' }}>
                {locations.join(', ')}
              </dd>
            </>
          )}

          {subjects.length > 0 && (
            <>
              <dt style={{ color: 'var(--color-ink-muted)', fontWeight: 500 }}>Subjects:</dt>
              <dd style={{ display: 'flex', gap: '0.35rem', flexWrap: 'wrap' }}>
                {subjects.map((s, i) => (
                  <span
                    key={i}
                    style={{
                      backgroundColor: '#FFFFFF',
                      border: '1px solid var(--color-paper-border)',
                      padding: '0.15rem 0.5rem',
                      borderRadius: 'var(--radius-xs)',
                      fontSize: '0.75rem',
                      color: 'var(--color-ink-secondary)',
                    }}
                  >
                    {s}
                  </span>
                ))}
              </dd>
            </>
          )}

          {doc.source_url && (
            <>
              <dt style={{ color: 'var(--color-ink-muted)', fontWeight: 500 }}>Source Record:</dt>
              <dd>
                <a
                  href={doc.source_url}
                  target="_blank"
                  rel="noreferrer"
                  style={{
                    color: 'var(--color-accent-oxblood)',
                    textDecoration: 'none',
                    display: 'inline-flex',
                    alignItems: 'center',
                    gap: '0.3rem',
                    fontSize: '0.8125rem',
                    fontWeight: 500,
                  }}
                >
                  <span>View in Original Repository</span>
                  <ExternalLink size={13} />
                </a>
              </dd>
            </>
          )}
        </dl>
      </section>

      {/* 2. Collapsible Provenance & Technical Details Drawer */}
      <section
        style={{
          backgroundColor: '#FFFFFF',
          border: '1px solid var(--color-paper-border)',
          borderRadius: 'var(--radius-md)',
          overflow: 'hidden',
        }}
      >
        <button
          type="button"
          onClick={() => setShowTechnicalDetails((prev) => !prev)}
          aria-expanded={showTechnicalDetails}
          style={{
            width: '100%',
            display: 'flex',
            justifyContent: 'space-between',
            alignItems: 'center',
            padding: '1rem 1.25rem',
            backgroundColor: showTechnicalDetails ? 'var(--color-paper-surface)' : '#FFFFFF',
            border: 'none',
            cursor: 'pointer',
            textAlign: 'left',
            transition: 'background-color 150ms ease',
          }}
        >
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
            <Sparkles size={15} color="var(--color-accent-gold)" />
            <span
              style={{
                fontSize: '0.8125rem',
                fontWeight: 600,
                textTransform: 'uppercase',
                letterSpacing: '0.05em',
                color: 'var(--color-ink-primary)',
              }}
            >
              Provenance &amp; Technical Details
            </span>
          </div>
          {showTechnicalDetails ? (
            <ChevronUp size={16} color="var(--color-ink-muted)" />
          ) : (
            <ChevronDown size={16} color="var(--color-ink-muted)" />
          )}
        </button>

        {showTechnicalDetails && (
          <div
            style={{
              padding: '1.25rem',
              borderTop: '1px solid var(--color-paper-border)',
              display: 'flex',
              flexDirection: 'column',
              gap: '1.25rem',
            }}
          >
            {/* AI Enrichment & Provenance Envelope */}
            <div>
              <div
                style={{
                  display: 'flex',
                  justifyContent: 'space-between',
                  alignItems: 'center',
                  marginBottom: '0.75rem',
                }}
              >
                <span className="meta-mono" style={{ textTransform: 'uppercase', letterSpacing: '0.05em' }}>
                  AI Enrichment &amp; Pipeline
                </span>
                <span
                  className="meta-mono"
                  style={{
                    fontSize: '0.6875rem',
                    color: 'var(--color-accent-gold-on-tint)',
                    backgroundColor: 'var(--color-accent-gold-subtle)',
                    padding: '2px 8px',
                    borderRadius: 'var(--radius-xs)',
                    border: '1px solid var(--color-accent-gold-border)',
                  }}
                >
                  PROVENANCE: AI
                </span>
              </div>

              <dl
                style={{
                  display: 'grid',
                  gridTemplateColumns: '130px 1fr',
                  rowGap: '0.6rem',
                  columnGap: '0.75rem',
                  fontSize: '0.8125rem',
                }}
              >
                <dt style={{ color: 'var(--color-ink-muted)' }}>Repository ID:</dt>
                <dd className="font-mono" style={{ color: 'var(--color-ink-primary)', fontSize: '0.75rem' }}>
                  {doc.source}:{doc.source_id}
                </dd>

                <dt style={{ color: 'var(--color-ink-muted)' }}>Standardized Title:</dt>
                <dd style={{ color: 'var(--color-ink-primary)' }}>
                  {aiMeta.title || doc.title}
                </dd>

                <dt style={{ color: 'var(--color-ink-muted)' }}>Model Attribution:</dt>
                <dd className="font-mono" style={{ color: 'var(--color-ink-secondary)', fontSize: '0.75rem' }}>
                  {provenance.provider || 'Gemini'} ({provenance.model || 'gemini-flash-lite-latest'})
                </dd>

                <dt style={{ color: 'var(--color-ink-muted)' }}>Extraction Date:</dt>
                <dd className="font-mono" style={{ color: 'var(--color-ink-secondary)', fontSize: '0.75rem' }}>
                  {provenance.timestamp || doc.updated_at || 'Recorded'}
                </dd>

                <dt style={{ color: 'var(--color-ink-muted)' }}>Confidence Score:</dt>
                <dd style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                  <div
                    style={{
                      width: '100px',
                      height: '6px',
                      backgroundColor: 'var(--color-paper-surface)',
                      borderRadius: '3px',
                      overflow: 'hidden',
                      border: '1px solid var(--color-paper-border)',
                    }}
                  >
                    <div
                      style={{
                        width: `${Math.round((meta?.confidence || 0.95) * 100)}%`,
                        height: '100%',
                        backgroundColor: 'var(--color-accent-gold)',
                      }}
                    />
                  </div>
                  <span className="font-mono" style={{ fontSize: '0.75rem', fontWeight: 600, color: 'var(--color-accent-gold)' }}>
                    {Math.round((meta?.confidence || 0.95) * 100)}%
                  </span>
                </dd>

                <dt style={{ color: 'var(--color-ink-muted)' }}>Pipeline Stage:</dt>
                <dd className="font-mono" style={{ color: 'var(--color-ink-secondary)', fontSize: '0.75rem' }}>
                  {doc.processing_stage || 'INDEXED'} · {doc.chunks_count ?? 0} chunks · {doc.entities_count ?? 0} entities
                </dd>

                <dt style={{ color: 'var(--color-ink-muted)' }}>Vector Index:</dt>
                <dd style={{ color: 'var(--color-ink-secondary)', fontSize: '0.75rem' }}>
                  768 float32 dense embeddings via pgvector
                </dd>
              </dl>
            </div>

            {/* Governance & Curation Link */}
            <div
              style={{
                paddingTop: '0.9rem',
                borderTop: '1px solid var(--color-paper-border)',
                display: 'flex',
                flexDirection: 'column',
                gap: '0.6rem',
              }}
            >
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.4rem', fontSize: '0.75rem', color: 'var(--color-ink-muted)' }}>
                <Lock size={13} color="var(--color-accent-oxblood)" />
                <span>Evaluation rubrics (PRUTL, PASSIONIT, KALKI, AIDHARMA) available below.</span>
              </div>
              <a
                href="/curate"
                className="btn-archival btn-parchment"
                style={{
                  fontSize: '0.8rem',
                  minHeight: '36px',
                  width: '100%',
                  justifyContent: 'center',
                }}
              >
                <Edit3 size={14} />
                <span>Open Human-in-the-Loop Curation Queue →</span>
              </a>
            </div>
          </div>
        )}
      </section>
    </div>
  );
}
