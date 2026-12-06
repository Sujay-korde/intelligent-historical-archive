'use client';

import React from 'react';
import Link from 'next/link';
import { BookOpen, FileText, Map, User, Calendar, ExternalLink, ArrowUpRight, Sparkles } from 'lucide-react';
import { SearchResultItem } from '../lib/api';

interface SearchResultCardProps {
  item: SearchResultItem;
  highlightQuery?: string;
}

export default function SearchResultCard({ item, highlightQuery = '' }: SearchResultCardProps) {
  const doc = item.document;
  const preview = item.available_preview_information;
  const scorePercent = Math.round(item.relevance_score * 100);

  // Snippet text highlighter helper
  const renderSnippet = (text: string) => {
    if (!highlightQuery || !text) return text;
    const terms = highlightQuery
      .toLowerCase()
      .split(/\s+/)
      .filter((t) => t.length > 2);
    if (!terms.length) return text;

    const pattern = new RegExp(`(${terms.join('|')})`, 'gi');
    const parts = text.split(pattern);

    return parts.map((part, i) =>
      terms.includes(part.toLowerCase()) ? (
        <mark
          key={i}
          style={{
            backgroundColor: 'var(--color-accent-gold-subtle)',
            color: 'var(--color-ink-primary)',
            fontWeight: 600,
            padding: '0 2px',
            borderRadius: '2px',
            borderBottom: '1px solid var(--color-accent-gold-border)',
          }}
        >
          {part}
        </mark>
      ) : (
        part
      )
    );
  };

  const getFormatIcon = (type: string) => {
    switch (type?.toLowerCase()) {
      case 'map':
      case 'cartography':
        return <Map size={14} />;
      case 'manuscript':
        return <FileText size={14} />;
      default:
        return <BookOpen size={14} />;
    }
  };

  const getEntityClass = (type?: string | null) => {
    switch (type?.toUpperCase()) {
      case 'PERSON':
        return 'entity-person';
      case 'LOCATION':
        return 'entity-location';
      case 'EVENT':
        return 'entity-event';
      case 'ORGANIZATION':
        return 'entity-org';
      default:
        return 'entity-topic';
    }
  };

  return (
    <article
      className="archival-card"
      style={{
        padding: '24px',
        marginBottom: '16px',
        position: 'relative',
        display: 'flex',
        flexDirection: 'column',
        gap: '12px',
      }}
    >
      {/* 1. Top Metadata Row in JetBrains Mono */}
      <div
        className="meta-mono"
        style={{
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'center',
          gap: '12px',
          flexWrap: 'wrap',
        }}
      >
        <div style={{ display: 'flex', alignItems: 'center', gap: '8px', flexWrap: 'wrap' }}>
          <span
            style={{
              display: 'inline-flex',
              alignItems: 'center',
              gap: '4px',
              fontWeight: 500,
              color: 'var(--color-ink-secondary)',
              textTransform: 'uppercase',
            }}
          >
            {getFormatIcon(doc.record_type)}
            {doc.record_type || 'DOCUMENT'}
          </span>
          <span>•</span>
          <span>{doc.source?.replace(/_/g, ' ') || 'ARCHIVE'}</span>
          {item.page_number && (
            <>
              <span>•</span>
              <span>p. {item.page_number}</span>
            </>
          )}
        </div>

        <span className="pill-gold">{scorePercent}% Match</span>
      </div>

      {/* 2. Crisp Newsreader Title (max 2 lines) */}
      <div>
        <Link
          href={`/documents/${doc.id}`}
          className="h3-card clamp-2"
          style={{
            textDecoration: 'none',
            display: 'inline-flex',
            alignItems: 'baseline',
            gap: '6px',
          }}
        >
          <span>{doc.title}</span>
          <ArrowUpRight size={15} color="var(--color-accent-oxblood)" style={{ flexShrink: 0 }} />
        </Link>

        {/* 3. Concise Inter Excerpt */}
        {(item.matching_snippet || doc.description) && (
          <p
            className="clamp-3"
            style={{
              fontSize: '0.9375rem',
              lineHeight: 1.55,
              color: 'var(--color-ink-secondary)',
              marginTop: '8px',
            }}
          >
            {renderSnippet(item.matching_snippet || doc.description || '')}
          </p>
        )}
      </div>

      {/* 4. Compact Footer Row: Max 3–4 Entity Pills + Action */}
      <div
        style={{
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'center',
          gap: '12px',
          flexWrap: 'wrap',
          paddingTop: '12px',
          borderTop: '1px solid var(--color-paper-border)',
        }}
      >
        <div style={{ display: 'flex', gap: '6px', flexWrap: 'wrap' }}>
          {(item.entities || []).slice(0, 4).map((ent, idx) => (
            <span key={idx} className={`entity-badge ${getEntityClass(ent.entity_type)}`}>
              {ent.name}
            </span>
          ))}
        </div>

        <div style={{ display: 'flex', alignItems: 'center', gap: '16px', marginLeft: 'auto' }}>
          <Link
            href={`/connections?document_id=${doc.id}`}
            style={{
              fontSize: '0.8125rem',
              fontWeight: 500,
              color: 'var(--color-ink-muted)',
              textDecoration: 'none',
            }}
          >
            View in Graph
          </Link>
          <Link
            href={`/documents/${doc.id}`}
            style={{
              fontSize: '0.8125rem',
              fontWeight: 500,
              color: 'var(--color-accent-oxblood)',
              textDecoration: 'none',
              display: 'inline-flex',
              alignItems: 'center',
              gap: '4px',
            }}
          >
            <span>Inspect Record</span>
            <ArrowUpRight size={14} />
          </Link>
        </div>
      </div>
    </article>
  );
}
