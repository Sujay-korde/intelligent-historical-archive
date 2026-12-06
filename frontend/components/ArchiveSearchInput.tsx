'use client';

import React, { useState } from 'react';
import { Search, ArrowRight, X } from 'lucide-react';

interface ArchiveSearchInputProps {
  initialQuery?: string;
  initialType?: 'hybrid' | 'semantic' | 'keyword';
  onSearch: (query: string, searchType: 'hybrid' | 'semantic' | 'keyword', semanticWeight: number, keywordWeight: number) => void;
  showWeights?: boolean;
  centered?: boolean;
}

export default function ArchiveSearchInput({
  initialQuery = '',
  initialType = 'hybrid',
  onSearch,
  showWeights = false,
  centered = false,
}: ArchiveSearchInputProps) {
  const [query, setQuery] = useState(initialQuery);
  const [searchType] = useState<'hybrid' | 'semantic' | 'keyword'>(initialType);
  const [semanticWeight] = useState(0.7);
  const [focused, setFocused] = useState(false);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (query.trim()) {
      onSearch(query.trim(), searchType, semanticWeight, 1.0 - semanticWeight);
    }
  };

  const handleSuggestion = (s: string) => {
    setQuery(s);
    onSearch(s, searchType, semanticWeight, 1.0 - semanticWeight);
  };

  return (
    <div style={{ width: '100%' }}>
      <form onSubmit={handleSubmit} style={{ position: 'relative' }}>
        <div
          style={{
            display: 'flex',
            alignItems: 'center',
            gap: '8px',
            minHeight: '52px',
            backgroundColor: '#FFFFFF',
            border: focused ? '1px solid var(--color-accent-oxblood)' : '1px solid var(--color-paper-border)',
            borderRadius: 'var(--radius-md)',
            boxShadow: focused ? '0 0 0 3px var(--color-focus-ring)' : 'var(--shadow-sm)',
            padding: '6px 6px 6px 16px',
            transition: 'border-color 150ms ease, box-shadow 150ms ease',
          }}
        >
          <Search size={18} color="var(--color-ink-muted)" style={{ flexShrink: 0 }} />
          <input
            type="text"
            data-archival-search="true"
            value={query}
            onFocus={() => setFocused(true)}
            onBlur={() => setFocused(false)}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Search manuscripts, speeches, historical events, or creators..."
            style={{
              width: '100%',
              minHeight: '36px',
              border: 'none',
              outline: 'none',
              fontSize: '1rem',
              fontFamily: 'var(--font-body)',
              backgroundColor: 'transparent',
              color: 'var(--color-ink-primary)',
            }}
          />
          {query && (
            <button
              type="button"
              onClick={() => setQuery('')}
              aria-label="Clear search query"
              style={{
                background: 'none',
                border: 'none',
                cursor: 'pointer',
                color: 'var(--color-ink-muted)',
                padding: '6px',
                borderRadius: 'var(--radius-xs)',
                display: 'inline-flex',
              }}
            >
              <X size={16} />
            </button>
          )}
          <button
            type="submit"
            className="btn-archival btn-oxblood"
            style={{ minHeight: '40px', padding: '8px 16px', flexShrink: 0 }}
          >
            <span>Search</span>
            <ArrowRight size={15} />
          </button>
        </div>

      </form>

      {/* Suggested Inquiries */}
      <div
        style={{
          display: 'flex',
          alignItems: 'center',
          justifyContent: centered ? 'center' : 'flex-start',
          gap: '8px',
          flexWrap: 'wrap',
          marginTop: '16px',
          fontSize: '0.8125rem',
        }}
      >
        <span className="meta-mono" style={{ textTransform: 'uppercase', letterSpacing: '0.06em', marginRight: '4px' }}>
          Try:
        </span>
        {[
          'Bharatanatyam',
          'Chhatrapati Shivaji Maharaj',
          'Indian Independence Act 1947',
          'Civil War union speech',
          'Chola Dynasty Nataraja',
        ].map((tag) => (
          <button
            key={tag}
            type="button"
            onClick={() => handleSuggestion(tag)}
            className="suggestion-pill"
            style={{
              backgroundColor: '#FFFFFF',
              border: '1px solid var(--color-paper-border)',
              borderRadius: 'var(--radius-full)',
              padding: '6px 14px',
              fontSize: '0.8125rem',
              fontFamily: 'var(--font-body)',
              fontWeight: 500,
              color: 'var(--color-ink-secondary)',
              cursor: 'pointer',
              transition: 'border-color 150ms ease, color 150ms ease, background-color 150ms ease',
            }}
          >
            {tag}
          </button>
        ))}
      </div>
    </div>
  );
}
