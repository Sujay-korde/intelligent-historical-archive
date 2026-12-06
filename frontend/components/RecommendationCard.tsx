'use client';

import React from 'react';
import Link from 'next/link';
import { ArrowRight } from 'lucide-react';
import { RecommendedDocumentItem } from '../lib/api';

interface RecommendationCardProps {
  item: RecommendedDocumentItem;
}

export default function RecommendationCard({ item }: RecommendationCardProps) {
  const doc = item.document;

  return (
    <div
      className="archival-card"
      style={{
        padding: '1.5rem',
        display: 'flex',
        flexDirection: 'column',
        justifyContent: 'space-between',
        gap: '0.85rem',
      }}
    >
      <div>
        <div
          className="meta-mono"
          style={{
            display: 'flex',
            alignItems: 'center',
            gap: '8px',
            fontSize: '0.75rem',
            color: 'var(--color-ink-muted)',
            marginBottom: '0.5rem',
            textTransform: 'uppercase',
            letterSpacing: '0.04em',
          }}
        >
          <span>{doc.record_type || 'DOCUMENT'}</span>
          <span>·</span>
          <span>{doc.source?.replace(/_/g, ' ') || 'ARCHIVE'}</span>
        </div>

        <Link
          href={`/documents/${doc.id}`}
          className="font-display clamp-2"
          style={{
            fontSize: '1.25rem',
            fontWeight: 600,
            color: 'var(--color-ink-primary)',
            textDecoration: 'none',
            display: 'block',
            lineHeight: 1.25,
          }}
        >
          {doc.title}
        </Link>

        {item.explanation && (
          <p
            className="clamp-2"
            style={{
              fontSize: '0.875rem',
              color: 'var(--color-ink-secondary)',
              marginTop: '0.5rem',
              lineHeight: 1.5,
            }}
          >
            {item.explanation}
          </p>
        )}
      </div>

      <div>
        {item.shared_entities && item.shared_entities.length > 0 && (
          <div style={{ display: 'flex', gap: '0.35rem', flexWrap: 'wrap', marginBottom: '0.75rem' }}>
            {item.shared_entities.slice(0, 3).map((name, i) => (
              <span
                key={i}
                className="entity-badge entity-person"
                style={{ fontSize: '0.75rem' }}
              >
                {name}
              </span>
            ))}
          </div>
        )}

        <Link
          href={`/documents/${doc.id}`}
          style={{
            display: 'inline-flex',
            alignItems: 'center',
            gap: '0.3rem',
            fontSize: '0.8125rem',
            fontWeight: 500,
            color: 'var(--color-accent-oxblood)',
            textDecoration: 'none',
          }}
        >
          <span>Open Record</span>
          <ArrowRight size={13} />
        </Link>
      </div>
    </div>
  );
}
