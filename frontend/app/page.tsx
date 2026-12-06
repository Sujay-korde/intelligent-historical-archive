'use client';

import React, { useEffect, useState } from 'react';
import { useRouter } from 'next/navigation';
import Link from 'next/link';
import { ArrowRight, Database, Layers } from 'lucide-react';
import ArchiveSearchInput from '../components/ArchiveSearchInput';
import { ArchiveStats, DocumentSummary, getArchiveStats, listDocuments } from '../lib/api';

function cleanDescription(text?: string | null): string {
  if (!text) return '';
  return text
    .replace(/https?:\/\/\S+/gi, '')
    .replace(/www\.\S+/gi, '')
    .replace(/[_|=]{3,}/g, ' ')
    .replace(/\s+/g, ' ')
    .trim();
}

export default function HomePage() {
  const router = useRouter();
  const [stats, setStats] = useState<ArchiveStats | null>(null);
  const [featuredDocs, setFeaturedDocs] = useState<DocumentSummary[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    Promise.all([
      getArchiveStats().catch(() => null),
      listDocuments({ pageSize: 4, status: 'READY' }).catch(() => null),
    ]).then(([s, docsResp]) => {
      if (s) setStats(s);
      if (docsResp && docsResp.items) setFeaturedDocs(docsResp.items);
      setLoading(false);
    });
  }, []);

  const handleSearch = (query: string, searchType: string) => {
    router.push(`/explore?q=${encodeURIComponent(query)}&type=${searchType}`);
  };

  return (
    <div style={{ paddingBottom: '4rem' }}>
      {/* Editorial Masthead & Hero */}
      <section
        style={{
          padding: '80px 16px 72px',
          textAlign: 'center',
          borderBottom: '1px solid var(--color-paper-border)',
          backgroundColor: 'var(--color-paper-base)',
        }}
      >
        <div className="container-editorial">
          <div
            style={{
              display: 'inline-flex',
              alignItems: 'center',
              gap: '12px',
              marginBottom: '24px',
            }}
          >
            <span
              style={{
                width: '24px',
                height: '1px',
                backgroundColor: 'var(--color-accent-oxblood)',
                opacity: 0.5,
              }}
            />
            <span
              className="meta-mono"
              style={{
                textTransform: 'uppercase',
                letterSpacing: '0.1em',
                color: 'var(--color-accent-oxblood)',
                fontSize: '0.75rem',
                fontWeight: 500,
              }}
            >
              Connected Historical Intelligence
            </span>
            <span
              style={{
                width: '24px',
                height: '1px',
                backgroundColor: 'var(--color-accent-oxblood)',
                opacity: 0.5,
              }}
            />
          </div>

          <h1
            className="h1-display"
            style={{
              fontWeight: 400,
              maxWidth: '760px',
              margin: '0 auto 20px',
            }}
          >
            History, connected.
            <br />
            Knowledge, discoverable.
          </h1>

          <p
            className="prose-measure"
            style={{
              fontSize: '1.0625rem',
              margin: '0 auto 40px',
              color: 'var(--color-ink-secondary)',
            }}
          >
            Explore primary manuscripts, historical speeches, diplomatic correspondence, and cartographic plates across one connected archive.
          </p>

          {/* Prominent Archival Search */}
          <div style={{ maxWidth: '680px', margin: '0 auto' }}>
            <ArchiveSearchInput onSearch={handleSearch} centered={true} />
          </div>
        </div>
      </section>

      {/* Selected Curated Archival Objects */}
      <section className="container-research" style={{ marginTop: '64px' }}>
        <div
          style={{
            display: 'flex',
            justifyContent: 'space-between',
            alignItems: 'flex-end',
            marginBottom: '24px',
            borderBottom: '1px solid var(--color-paper-border)',
            paddingBottom: '12px',
          }}
        >
          <h2 className="h2-section">Curated Archival Objects</h2>

          <Link
            href="/explore"
            style={{
              color: 'var(--color-accent-oxblood)',
              textDecoration: 'none',
              fontWeight: 500,
              fontSize: '0.875rem',
              display: 'inline-flex',
              alignItems: 'center',
              gap: '4px',
            }}
          >
            <span>View All Records</span>
            <ArrowRight size={15} />
          </Link>
        </div>

        {/* Curated Cards Grid */}
        <div
          style={{
            display: 'grid',
            gridTemplateColumns: 'repeat(auto-fill, minmax(280px, 1fr))',
            gap: '24px',
          }}
        >
          {featuredDocs.length > 0 ? (
            featuredDocs.map((doc) => {
              const snippet = cleanDescription(doc.description);
              return (
                <div
                  key={doc.id}
                  className="archival-card"
                  style={{
                    padding: '24px',
                    display: 'flex',
                    flexDirection: 'column',
                    justifyContent: 'space-between',
                    minHeight: '200px',
                  }}
                >
                  <div>
                    <div
                      className="meta-mono"
                      style={{
                        display: 'flex',
                        alignItems: 'center',
                        gap: '8px',
                        textTransform: 'uppercase',
                        marginBottom: '10px',
                      }}
                    >
                      <span>{doc.record_type || 'DOCUMENT'}</span>
                      <span>·</span>
                      <span>{doc.source?.replace(/_/g, ' ') || 'ARCHIVE'}</span>
                    </div>

                    <Link
                      href={`/documents/${doc.id}`}
                      className="h3-card clamp-2"
                      style={{
                        textDecoration: 'none',
                        display: 'block',
                      }}
                    >
                      {doc.title}
                    </Link>

                    {snippet && (
                      <p
                        className="clamp-2"
                        style={{
                          fontSize: '0.9375rem',
                          color: 'var(--color-ink-secondary)',
                          marginTop: '8px',
                          lineHeight: 1.55,
                        }}
                      >
                        {snippet}
                      </p>
                    )}
                  </div>

                  <div style={{ paddingTop: '12px', borderTop: '1px solid var(--color-paper-border)', marginTop: '16px' }}>
                    <Link
                      href={`/documents/${doc.id}`}
                      style={{
                        color: 'var(--color-accent-oxblood)',
                        textDecoration: 'none',
                        fontSize: '0.8125rem',
                        fontWeight: 500,
                        display: 'inline-flex',
                        alignItems: 'center',
                        gap: '4px',
                      }}
                    >
                      <span>Open Record</span>
                      <ArrowRight size={13} />
                    </Link>
                  </div>
                </div>
              );
            })
          ) : (
            /* Fallback Curated Items if initial load */
            <>
              <div className="archival-card" style={{ padding: '1.5rem' }}>
                <div style={{ fontSize: '0.75rem', color: 'var(--color-ink-muted)', textTransform: 'uppercase' }}>
                  BOOK • INTERNET ARCHIVE
                </div>
                <h3 className="font-display" style={{ fontSize: '1.3rem', margin: '0.4rem 0' }}>
                  The War for the Union
                </h3>
                <p style={{ fontSize: '0.825rem', color: 'var(--color-ink-secondary)', lineHeight: 1.5 }}>
                  Henry Ward Beecher&apos;s historic 1885 lecture delivered at the Brooklyn Academy of Music.
                </p>
                <a href="/explore?q=Beecher" style={{ color: 'var(--color-accent-oxblood)', fontSize: '0.825rem', fontWeight: 600, marginTop: '1rem', display: 'inline-block' }}>
                  Explore Document →
                </a>
              </div>
              <div className="archival-card" style={{ padding: '1.5rem' }}>
                <div style={{ fontSize: '0.75rem', color: 'var(--color-ink-muted)', textTransform: 'uppercase' }}>
                  BIOGRAPHY • INTERNET ARCHIVE
                </div>
                <h3 className="font-display" style={{ fontSize: '1.3rem', margin: '0.4rem 0' }}>
                  Life of Abraham Lincoln
                </h3>
                <p style={{ fontSize: '0.825rem', color: 'var(--color-ink-secondary)', lineHeight: 1.5 }}>
                  Public services, state papers, and speeches during the American Civil War by Henry J. Raymond.
                </p>
                <a href="/explore?q=Lincoln" style={{ color: 'var(--color-accent-oxblood)', fontSize: '0.825rem', fontWeight: 600, marginTop: '1rem', display: 'inline-block' }}>
                  Explore Document →
                </a>
              </div>
              <div className="archival-card" style={{ padding: '1.5rem' }}>
                <div style={{ fontSize: '0.75rem', color: 'var(--color-ink-muted)', textTransform: 'uppercase' }}>
                  MAP • ARCHIVKOPIA
                </div>
                <h3 className="font-display" style={{ fontSize: '1.3rem', margin: '0.4rem 0' }}>
                  Historical Scandinavian Cartography
                </h3>
                <p style={{ fontSize: '0.825rem', color: 'var(--color-ink-secondary)', lineHeight: 1.5 }}>
                  Rare 18th-century Swedish regional map scans processed via OCR with coordinate metadata.
                </p>
                <a href="/explore?q=map" style={{ color: 'var(--color-accent-oxblood)', fontSize: '0.825rem', fontWeight: 600, marginTop: '1rem', display: 'inline-block' }}>
                  Explore Document →
                </a>
              </div>
            </>
          )}
        </div>
      </section>

      {/* Collection Scope & Integrity Highlights */}
      <section
        className="container-research"
        style={{
          marginTop: '4.5rem',
          display: 'grid',
          gridTemplateColumns: 'repeat(auto-fit, minmax(300px, 1fr))',
          gap: '2rem',
        }}
      >
        <div className="archival-panel" style={{ padding: '1.75rem' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '0.75rem' }}>
            <Database size={18} color="var(--color-accent-oxblood)" />
            <h3 className="font-display" style={{ fontSize: '1.3rem', fontWeight: 600 }}>
              Archival Scope & Custody
            </h3>
          </div>
          <p style={{ fontSize: '0.875rem', color: 'var(--color-ink-secondary)', lineHeight: 1.6 }}>
            Connected directly to institutional archives including the Internet Archive and Library of Congress, preserving original catalog numbers, dates, formats, and high-resolution digital facsimiles.
          </p>
          <div style={{ display: 'flex', gap: '1.5rem', marginTop: '1rem', fontSize: '0.8rem', color: 'var(--color-ink-muted)' }}>
            <span><strong>{stats?.documents || 2}</strong> Records</span>
            <span><strong>{stats?.chunks || 5}</strong> Indexed Passages</span>
            <span><strong>{stats?.entities || 2}</strong> Historical Figures</span>
          </div>
        </div>

        <div className="archival-panel" style={{ padding: '1.75rem' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '0.75rem' }}>
            <Layers size={18} color="var(--color-accent-gold)" />
            <h3 className="font-display" style={{ fontSize: '1.3rem', fontWeight: 600 }}>
              Relational Knowledge Graphs
            </h3>
          </div>
          <p style={{ fontSize: '0.875rem', color: 'var(--color-ink-secondary)', lineHeight: 1.6 }}>
            Historical entities are not isolated rows in a table. Explore how Abraham Lincoln, Henry Ward Beecher, Boston, and Fort Sumter connect through verified correspondence and citations.
          </p>
          <a
            href="/connections"
            style={{
              color: 'var(--color-accent-oxblood)',
              fontSize: '0.825rem',
              fontWeight: 600,
              textDecoration: 'none',
              marginTop: '1rem',
              display: 'inline-flex',
              alignItems: 'center',
              gap: '0.3rem',
            }}
          >
            <span>Launch Knowledge Graph</span>
            <ArrowRight size={13} />
          </a>
        </div>
      </section>
    </div>
  );
}
