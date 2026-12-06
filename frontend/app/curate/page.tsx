'use client';

import React, { useEffect, useState } from 'react';
import {
  CheckCircle2,
  XCircle,
  Edit3,
  ShieldAlert,
  Sparkles,
  Layers,
  Database,
  ArrowRight,
  Filter,
  Check,
  RotateCcw,
  ExternalLink,
  FileText,
  BookOpen,
} from 'lucide-react';
import {
  fetchPendingCuration,
  submitCurationReview,
  fetchCurationHistory,
  MetadataReviewItem,
} from '../../lib/api';

export default function CurationQueuePage() {
  const [documents, setDocuments] = useState<any[]>([]);
  const [loading, setLoading] = useState<boolean>(true);
  const [selectedDoc, setSelectedDoc] = useState<any | null>(null);
  const [history, setHistory] = useState<MetadataReviewItem[]>([]);
  const [curationField, setCurationField] = useState<string>('title');
  const [correctedValue, setCorrectedValue] = useState<string>('');
  const [rationale, setRationale] = useState<string>('');
  const [actionSuccess, setActionSuccess] = useState<string | null>(null);
  const [isSubmitting, setIsSubmitting] = useState<boolean>(false);

  const loadPending = async () => {
    setLoading(true);
    try {
      const data = await fetchPendingCuration(50, 0);
      setDocuments(data);
      if (data.length > 0 && !selectedDoc) {
        setSelectedDoc(data[0]);
        loadHistory(data[0].id);
      }
    } catch (e: any) {
      console.error('Failed to load curation queue:', e);
    } finally {
      setLoading(false);
    }
  };

  const loadHistory = async (docId: string) => {
    try {
      const h = await fetchCurationHistory(docId);
      setHistory(h);
    } catch (e) {
      setHistory([]);
    }
  };

  useEffect(() => {
    loadPending();
  }, []);

  const handleSelectDoc = (d: any) => {
    setSelectedDoc(d);
    setCurationField('title');
    setCorrectedValue(d.title || '');
    setRationale('');
    loadHistory(d.id);
  };

  const handleAction = async (action: 'APPROVE' | 'CORRECT' | 'REJECT') => {
    if (!selectedDoc) return;
    setIsSubmitting(true);
    setActionSuccess(null);
    try {
      let valToSubmit: any = correctedValue;
      if (curationField === 'subjects' && correctedValue.includes(',')) {
        valToSubmit = correctedValue.split(',').map((s) => s.trim()).filter(Boolean);
      }

      await submitCurationReview({
        document_id: selectedDoc.id,
        target_field: curationField,
        action,
        reviewed_value: action === 'CORRECT' ? valToSubmit : undefined,
        rationale: rationale || `Curator ${action} action applied via HITL portal`,
      });

      setActionSuccess(`Successfully applied ${action} on '${curationField}'. Search outbox synchronized.`);
      await loadHistory(selectedDoc.id);
      await loadPending();
    } catch (e: any) {
      alert(`Curation action failed: ${e.message}`);
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <div style={{ minHeight: '100vh', backgroundColor: 'var(--color-paper-base)' }}>
      <main className="container-research" style={{ paddingTop: '2.5rem', paddingBottom: '6rem' }}>
        {/* Header */}
        <div style={{ marginBottom: '2.5rem' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '0.4rem' }}>
            <Sparkles size={16} color="var(--color-accent-oxblood)" />
            <span
              style={{
                fontSize: '0.75rem',
                fontWeight: 600,
                textTransform: 'uppercase',
                letterSpacing: '0.06em',
                color: 'var(--color-accent-oxblood)',
              }}
            >
              Human-in-the-Loop Curation Portal
            </span>
          </div>
          <h1
            className="font-display"
            style={{ fontSize: '2.4rem', fontWeight: 600, color: 'var(--color-ink-primary)' }}
          >
            Review & Validate AI-Extracted Metadata
          </h1>
          <p style={{ color: 'var(--color-ink-muted)', maxWidth: '780px', marginTop: '0.5rem', fontSize: '0.95rem' }}>
            Inspect AI enrichment proposals, historical periods, and entities. Approve verified metadata, correct transcription errors, or reject hallucinated terms. Every curator action is preserved in the permanent provenance ledger and automatically synchronized to the derived search index.
          </p>
        </div>

        {actionSuccess && (
          <div
            style={{
              padding: '0.9rem 1.25rem',
              backgroundColor: 'var(--color-success-tint)',
              border: '1px solid var(--color-success-border)',
              borderRadius: 'var(--radius-sm)',
              marginBottom: '24px',
              color: 'var(--color-success-on-tint)',
              fontSize: '0.875rem',
              display: 'flex',
              alignItems: 'center',
              gap: '0.5rem',
            }}
          >
            <CheckCircle2 size={16} color="var(--color-success)" />
            <span>{actionSuccess}</span>
          </div>
        )}

        <div style={{ display: 'grid', gridTemplateColumns: '380px 1fr', gap: '2rem', alignItems: 'start' }}>
          {/* Left Column: Documents Pending Review */}
          <div className="archival-panel" style={{ padding: '1.25rem' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1rem' }}>
              <h3 style={{ fontSize: '0.9rem', fontWeight: 600, textTransform: 'uppercase', letterSpacing: '0.04em' }}>
                Pending Queue ({documents.length})
              </h3>
              <button
                type="button"
                onClick={loadPending}
                style={{ background: 'none', border: 'none', cursor: 'pointer', color: 'var(--color-ink-muted)' }}
              >
                <RotateCcw size={14} />
              </button>
            </div>

            {loading ? (
              <p style={{ fontSize: '0.85rem', color: 'var(--color-ink-muted)' }}>Loading documents...</p>
            ) : documents.length === 0 ? (
              <p style={{ fontSize: '0.85rem', color: 'var(--color-ink-muted)' }}>No pending documents in queue.</p>
            ) : (
              <div style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem', maxHeight: '600px', overflowY: 'auto' }}>
                {documents.map((d) => {
                  const isSelected = selectedDoc?.id === d.id;
                  return (
                    <div
                      key={d.id}
                      onClick={() => handleSelectDoc(d)}
                      style={{
                        padding: '12px 16px',
                        borderRadius: 'var(--radius-sm)',
                        backgroundColor: isSelected ? '#FFFFFF' : 'var(--color-paper-base)',
                        border: isSelected ? '1px solid var(--color-accent-oxblood)' : '1px solid var(--color-paper-border)',
                        cursor: 'pointer',
                        transition: 'border-color 120ms ease-out, background-color 120ms ease-out',
                      }}
                    >
                      <div className="meta-mono" style={{ display: 'flex', justifyContent: 'space-between', textTransform: 'uppercase', marginBottom: '4px' }}>
                        <span>{d.record_type}</span>
                        <span>{d.verification_status}</span>
                      </div>
                      <strong className="clamp-2" style={{ fontFamily: 'var(--font-display)', fontSize: '1.05rem', fontWeight: 500, color: 'var(--color-ink-primary)', lineHeight: 1.3 }}>
                        {d.title}
                      </strong>
                    </div>
                  );
                })}
              </div>
            )}
          </div>

          {/* Right Column: Curation Editor & Audit Trail */}
          {selectedDoc ? (
            <div style={{ display: 'flex', flexDirection: 'column', gap: '1.75rem' }}>
              <div className="archival-panel" style={{ padding: '1.75rem' }}>
                <div
                  style={{
                    borderBottom: '1px solid var(--color-paper-border)',
                    paddingBottom: '1rem',
                    marginBottom: '1.25rem',
                    display: 'flex',
                    justifyContent: 'space-between',
                    alignItems: 'flex-start',
                    gap: '1rem',
                    flexWrap: 'wrap',
                  }}
                >
                  <div>
                    <div style={{ fontSize: '0.75rem', color: 'var(--color-accent-oxblood)', fontWeight: 600, textTransform: 'uppercase' }}>
                      Document Under Review • {selectedDoc.verification_status}
                    </div>
                    <h2 className="font-display" style={{ fontSize: '1.6rem', color: 'var(--color-ink-primary)', margin: '0.25rem 0' }}>
                      {selectedDoc.title}
                    </h2>
                    <div style={{ fontSize: '0.8rem', color: 'var(--color-ink-muted)' }}>
                      Source: {selectedDoc.source} • Quality Score: {selectedDoc.quality_score}% • Chunks: {selectedDoc.chunks_count ?? 0} • Entities: {selectedDoc.entities_count ?? 0}
                    </div>
                  </div>

                  <div style={{ display: 'flex', gap: '0.6rem', flexWrap: 'wrap' }}>
                    {selectedDoc.media_storage_key && (
                      <a
                        href={
                          selectedDoc.media_storage_key.startsWith('http://') || selectedDoc.media_storage_key.startsWith('https://')
                            ? selectedDoc.media_storage_key
                            : `${process.env.NEXT_PUBLIC_API_URL || ''}/api/v1/media/${selectedDoc.media_storage_key}`
                        }
                        target="_blank"
                        rel="noreferrer"
                        className="btn-archival btn-oxblood"
                        style={{ fontSize: '0.8rem', padding: '0.45rem 0.9rem', display: 'inline-flex', alignItems: 'center', gap: '0.35rem' }}
                      >
                        <ExternalLink size={14} />
                        <span>View Original Source File</span>
                      </a>
                    )}
                    <a
                      href={`/documents/${selectedDoc.id}`}
                      target="_blank"
                      rel="noreferrer"
                      className="btn-archival btn-parchment"
                      style={{ fontSize: '0.8rem', padding: '0.45rem 0.9rem', display: 'inline-flex', alignItems: 'center', gap: '0.35rem' }}
                    >
                      <BookOpen size={14} />
                      <span>Open Full Record</span>
                    </a>
                  </div>
                </div>

                {/* Archival Content & AI Metadata Inspection Panel */}
                <div
                  style={{
                    backgroundColor: '#FFFFFF',
                    border: '1px solid var(--color-paper-border)',
                    borderRadius: 'var(--radius-sm)',
                    padding: '1.15rem 1.25rem',
                    marginBottom: '1.5rem',
                  }}
                >
                  <div style={{ display: 'flex', alignItems: 'center', gap: '0.4rem', fontSize: '0.78rem', fontWeight: 600, color: 'var(--color-ink-secondary)', textTransform: 'uppercase', letterSpacing: '0.04em', marginBottom: '0.75rem' }}>
                    <FileText size={14} color="var(--color-accent-oxblood)" />
                    <span>Extracted File Content &amp; AI Enrichment Preview</span>
                  </div>

                  {selectedDoc.ai_metadata?.summary && (
                    <div style={{ marginBottom: '0.9rem', fontSize: '0.86rem', color: 'var(--color-ink-primary)', lineHeight: 1.55 }}>
                      <strong style={{ color: 'var(--color-accent-oxblood)' }}>AI Summary: </strong>
                      {selectedDoc.ai_metadata.summary}
                    </div>
                  )}

                  <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(180px, 1fr))', gap: '0.6rem', fontSize: '0.78rem', color: 'var(--color-ink-secondary)', marginBottom: '0.9rem', padding: '0.65rem 0.85rem', backgroundColor: 'var(--color-paper-surface)', borderRadius: 'var(--radius-xs)' }}>
                    <div><strong>Creators:</strong> {(selectedDoc.creators || []).map((c: any) => c.name).join(', ') || selectedDoc.ai_metadata?.creator || 'Unspecified'}</div>
                    <div><strong>Date:</strong> {selectedDoc.date_raw || selectedDoc.ai_metadata?.date || 'Undated'}</div>
                    <div><strong>Period:</strong> {selectedDoc.ai_metadata?.historical_period || 'N/A'}</div>
                    <div><strong>Topics:</strong> {(selectedDoc.ai_metadata?.topics || selectedDoc.subjects || []).slice(0, 4).join(', ') || 'None'}</div>
                  </div>

                  {selectedDoc.extracted_text_preview ? (
                    <div>
                      <div style={{ fontSize: '0.74rem', fontWeight: 600, color: 'var(--color-ink-muted)', textTransform: 'uppercase', marginBottom: '0.35rem' }}>
                        Extracted Document Content (First Chunks)
                      </div>
                      <pre
                        style={{
                          whiteSpace: 'pre-wrap',
                          wordBreak: 'break-word',
                          fontFamily: 'Inter, sans-serif',
                          fontSize: '0.82rem',
                          lineHeight: 1.6,
                          color: 'var(--color-ink-secondary)',
                          backgroundColor: 'var(--color-paper-base)',
                          border: '1px solid var(--color-paper-border)',
                          borderRadius: 'var(--radius-xs)',
                          padding: '0.85rem 1rem',
                          maxHeight: '220px',
                          overflowY: 'auto',
                          margin: 0,
                        }}
                      >
                        {selectedDoc.extracted_text_preview}
                      </pre>
                    </div>
                  ) : (
                    <p style={{ fontSize: '0.82rem', color: 'var(--color-ink-muted)', margin: 0 }}>
                      {selectedDoc.description || 'No extracted text preview available.'}
                    </p>
                  )}
                </div>

                {/* Field Selection */}
                <div style={{ marginBottom: '1.25rem' }}>
                  <label style={{ display: 'block', fontSize: '0.8rem', fontWeight: 600, color: 'var(--color-ink-secondary)', marginBottom: '0.4rem' }}>
                    Target Field to Curate:
                  </label>
                  <select
                    value={curationField}
                    onChange={(e) => {
                      setCurationField(e.target.value);
                      if (e.target.value === 'title') setCorrectedValue(selectedDoc.title || '');
                      else if (e.target.value === 'historical_period') setCorrectedValue(selectedDoc.ai_metadata?.historical_period || '');
                      else setCorrectedValue('');
                    }}
                    style={{
                      width: '100%',
                      padding: '0.6rem 0.85rem',
                      borderRadius: 'var(--radius-sm)',
                      border: '1px solid var(--color-paper-border)',
                      backgroundColor: 'var(--color-paper-surface)',
                      fontSize: '0.875rem',
                    }}
                  >
                    <option value="title">Title (Canonical Document Title)</option>
                    <option value="cultural_tradition">Cultural Tradition (e.g. Carnatic, Kathakali, Chola)</option>
                    <option value="date_raw">Publication / Historical Date</option>
                    <option value="historical_period">AI Historical Period</option>
                    <option value="subjects">Subjects / Descriptive Topics</option>
                  </select>
                </div>

                {/* Correction Input */}
                <div style={{ marginBottom: '1.25rem' }}>
                  <label style={{ display: 'block', fontSize: '0.8rem', fontWeight: 600, color: 'var(--color-ink-secondary)', marginBottom: '0.4rem' }}>
                    Verified / Corrected Value:
                  </label>
                  <input
                    type="text"
                    value={correctedValue}
                    onChange={(e) => setCorrectedValue(e.target.value)}
                    placeholder="Enter curated value..."
                    style={{
                      width: '100%',
                      padding: '0.6rem 0.85rem',
                      borderRadius: 'var(--radius-sm)',
                      border: '1px solid var(--color-paper-border)',
                      backgroundColor: '#FFFFFF',
                      fontSize: '0.875rem',
                    }}
                  />
                </div>

                {/* Archival Rationale */}
                <div style={{ marginBottom: '1.5rem' }}>
                  <label style={{ display: 'block', fontSize: '0.8rem', fontWeight: 600, color: 'var(--color-ink-secondary)', marginBottom: '0.4rem' }}>
                    Curator Rationale / Archival Citation:
                  </label>
                  <textarea
                    rows={2}
                    value={rationale}
                    onChange={(e) => setRationale(e.target.value)}
                    placeholder="Reference catalog, manuscript folio number, or authority record justification..."
                    style={{
                      width: '100%',
                      padding: '0.6rem 0.85rem',
                      borderRadius: 'var(--radius-sm)',
                      border: '1px solid var(--color-paper-border)',
                      backgroundColor: '#FFFFFF',
                      fontSize: '0.875rem',
                    }}
                  />
                </div>

                {/* Actions */}
                <div style={{ display: 'flex', gap: '0.75rem', alignItems: 'center' }}>
                  <button
                    type="button"
                    disabled={isSubmitting}
                    onClick={() => handleAction('APPROVE')}
                    className="btn-archival"
                    style={{
                      backgroundColor: 'var(--color-success)',
                      color: '#FFFFFF',
                      borderColor: 'var(--color-success)',
                      fontSize: '0.85rem',
                      display: 'inline-flex',
                      alignItems: 'center',
                      gap: '0.35rem',
                    }}
                  >
                    <Check size={14} />
                    <span>Approve Value</span>
                  </button>

                  <button
                    type="button"
                    disabled={isSubmitting || !correctedValue.trim()}
                    onClick={() => handleAction('CORRECT')}
                    className="btn-archival btn-oxblood"
                    style={{ fontSize: '0.85rem', display: 'inline-flex', alignItems: 'center', gap: '0.35rem' }}
                  >
                    <Edit3 size={14} />
                    <span>Apply Correction & Sync</span>
                  </button>

                  <button
                    type="button"
                    disabled={isSubmitting}
                    onClick={() => handleAction('REJECT')}
                    className="btn-archival"
                    style={{
                      backgroundColor: '#FFFFFF',
                      color: '#DC2626',
                      borderColor: '#FCA5A5',
                      fontSize: '0.85rem',
                      display: 'inline-flex',
                      alignItems: 'center',
                      gap: '0.35rem',
                    }}
                  >
                    <XCircle size={14} />
                    <span>Reject AI Proposal</span>
                  </button>
                </div>
              </div>

              {/* History Audit Trail */}
              <div className="archival-panel" style={{ padding: '1.5rem' }}>
                <h3 style={{ fontSize: '0.85rem', fontWeight: 600, textTransform: 'uppercase', letterSpacing: '0.04em', marginBottom: '1rem' }}>
                  Curation Audit Trail ({history.length} events)
                </h3>
                {history.length === 0 ? (
                  <p style={{ fontSize: '0.8rem', color: 'var(--color-ink-muted)' }}>
                    No curation actions recorded yet for this document.
                  </p>
                ) : (
                  <div style={{ display: 'flex', flexDirection: 'column', gap: '0.65rem' }}>
                    {history.map((h) => (
                      <div
                        key={h.id}
                        style={{
                          padding: '0.75rem 1rem',
                          borderRadius: 'var(--radius-sm)',
                          backgroundColor: 'var(--color-paper-surface)',
                          border: '1px solid var(--color-paper-border)',
                          fontSize: '0.8rem',
                        }}
                      >
                        <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '0.2rem' }}>
                          <strong style={{ color: 'var(--color-ink-primary)' }}>
                            {h.action} on &apos;{h.target_field}&apos;
                          </strong>
                          <span style={{ color: 'var(--color-ink-muted)', fontSize: '0.725rem' }}>
                            {new Date(h.created_at).toLocaleString()}
                          </span>
                        </div>
                        <div style={{ color: 'var(--color-ink-secondary)', fontSize: '0.75rem' }}>
                          By: {h.reviewer_id} ({h.reviewer_role}) • Rationale: {h.rationale || 'N/A'}
                        </div>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            </div>
          ) : (
            <div className="archival-panel" style={{ padding: '3rem', textAlign: 'center', color: 'var(--color-ink-muted)' }}>
              Select a document from the queue to inspect and curate its metadata.
            </div>
          )}
        </div>
      </main>
    </div>
  );
}
