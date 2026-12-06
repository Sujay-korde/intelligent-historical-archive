'use client';

import React from 'react';
import Link from 'next/link';
import { BookOpen, FileText, Map, ArrowRight } from 'lucide-react';
import { SearchResultItem } from '../lib/api';

interface SearchResultCardProps {
  item: SearchResultItem;
  highlightQuery?: string;
}

function sanitizeArchivalText(raw?: string | null): string {
  if (!raw) return '';
  const cleaned = raw
    .replace(/https?:\/\/\S+/gi, '')
    .replace(/www\.\S+/gi, '')
    .replace(/[\w/\\-]+\.(?:pdf|txt|xml|json|jpg|png|tif|mp3|mp4)\b/gi, '')
    .replace(/[_|=~*#]{3,}/g, ' ')
    .replace(/[\u0000-\u001F\u007F-\u009F]/g, ' ')
    .replace(/\s+/g, ' ')
    .trim();

  // If the remaining text is mostly non-letter noise, omit it
  const letterCount = (cleaned.match(/[a-zA-Z\u0900-\u097F]/g) || []).length;
  if (cleaned.length > 0 && letterCount / cleaned.length < 0.4) {
    return '';
  }
  return cleaned;
}

function extractDisplayDate(matchedMetadata?: Record<string, any>): string | null {
  if (!matchedMetadata) return null;
  const candidate =
    matchedMetadata.date_raw ||
    matchedMetadata.date_start ||
    matchedMetadata.year ||
    matchedMetadata.publication_date ||
    null;
  if (!candidate) return null;
  const str = String(candidate).trim();
  const yearMatch = str.match(/\b(1[0-9]{3}|20[0-2][0-9])\b/);
  return yearMatch ? yearMatch[1] : str.length <= 16 ? str : null;
}

export default function SearchResultCard({ item, highlightQuery = '' }: SearchResultCardProps) {
  const doc = item.document;
  const displayDate = extractDisplayDate(item.matched_metadata);
  const rawExcerpt = sanitizeArchivalText(item.matching_snippet) || sanitizeArchivalText(doc.description);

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
        marginBottom: '20px',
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
          alignItems: 'center',
          gap: '8px',
          flexWrap: 'wrap',
          textTransform: 'uppercase',
          letterSpacing: '0.04em',
        }}
      >
        <span
          style={{
            display: 'inline-flex',
            alignItems: 'center',
            gap: '5px',
            fontWeight: 500,
            color: 'var(--color-ink-muted)',
          }}
        >
          {getFormatIcon(doc.record_type)}
          {doc.record_type || 'DOCUMENT'}
        </span>
        <span>·</span>
        <span>{doc.source?.replace(/_/g, ' ') || 'ARCHIVE'}</span>
        {displayDate && (
          <>
            <span>·</span>
            <span>{displayDate}</span>
          </>
        )}
      </div>

      {/* 2. Crisp Newsreader Title */}
      <div>
        <Link
          href={`/documents/${doc.id}`}
          className="font-display clamp-2"
          style={{
            fontSize: '1.375rem',
            fontWeight: 600,
            lineHeight: 1.25,
            letterSpacing: '-0.01em',
            color: 'var(--color-ink-primary)',
            textDecoration: 'none',
            display: 'block',
          }}
        >
          {doc.title}
        </Link>

        {/* 3. Clean 2-Line Prose Excerpt in Inter */}
        {rawExcerpt && (
          <p
            className="clamp-2"
            style={{
              fontSize: '0.9375rem',
              lineHeight: 1.55,
              color: 'var(--color-ink-secondary)',
              marginTop: '8px',
            }}
          >
            {renderSnippet(rawExcerpt)}
          </p>
        )}
      </div>

      {/* 4. Compact Footer Row: Max 3 Entity Tags + Single Quiet Action */}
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
          {(item.entities || []).slice(0, 3).map((ent, idx) => (
            <span key={idx} className={`entity-badge ${getEntityClass(ent.entity_type)}`}>
              {ent.name}
            </span>
          ))}
        </div>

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
            marginLeft: 'auto',
          }}
        >
          <span>Open Record</span>
          <ArrowRight size={14} />
        </Link>
      </div>
    </article>
  );
}
