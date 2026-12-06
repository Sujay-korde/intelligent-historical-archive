'use client';

import React, { useState } from 'react';
import { Search, Sparkles, Filter, SlidersHorizontal, ArrowRight, X } from 'lucide-react';

interface ArchiveSearchInputProps {
  initialQuery?: string;
  initialType?: 'hybrid' | 'semantic' | 'keyword';
  onSearch: (query: string, searchType: 'hybrid' | 'semantic' | 'keyword', semanticWeight: number, keywordWeight: number) => void;
  showWeights?: boolean;
}

export default function ArchiveSearchInput({
  initialQuery = '',
  initialType = 'hybrid',
  onSearch,
  showWeights = true,
}: ArchiveSearchInputProps) {
  const [query, setQuery] = useState(initialQuery);
  const [searchType, setSearchType] = useState<'hybrid' | 'semantic' | 'keyword'>(initialType);
  const [semanticWeight, setSemanticWeight] = useState(0.7);
  const [showFilters, setShowFilters] = useState(false);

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
            minHeight: '48px',
            backgroundColor: '#FFFFFF',
            border: focused ? '1px solid var(--color-accent-oxblood)' : '1px solid var(--color-paper-border)',
            borderRadius: 'var(--radius-md)',
            boxShadow: focused ? '0 0 0 3px var(--color-focus-ring)' : 'var(--shadow-sm)',
            padding: '6px 6px 6px 14px',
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

        {/* Segmented Retrieval Mode Pills & Weight Controls */}
        <div
          style={{
            display: 'flex',
            justifyContent: showWeights ? 'space-between' : 'center',
            alignItems: 'center',
            flexWrap: 'wrap',
            gap: '12px',
            marginTop: '16px',
            fontSize: '0.8125rem',
            color: 'var(--color-ink-secondary)',
          }}
        >
          <div
            role="radiogroup"
            aria-label="Retrieval mode"
            style={{
              display: 'inline-flex',
              alignItems: 'center',
              gap: '4px',
              padding: '4px',
              borderRadius: 'var(--radius-full)',
              backgroundColor: 'var(--color-paper-surface)',
              border: '1px solid var(--color-paper-border)',
            }}
          >
            {[
              { id: 'hybrid', label: 'Hybrid RRF' },
              { id: 'semantic', label: 'Semantic AI' },
              { id: 'keyword', label: 'Exact Keyword' },
            ].map((mode) => {
              const active = searchType === mode.id;
              return (
                <button
                  key={mode.id}
                  type="button"
                  role="radio"
                  aria-checked={active}
                  onClick={() => setSearchType(mode.id as 'hybrid' | 'semantic' | 'keyword')}
                  style={{
                    padding: '6px 14px',
                    borderRadius: 'var(--radius-full)',
                    border: active ? '1px solid var(--color-paper-border)' : '1px solid transparent',
                    backgroundColor: active ? '#FFFFFF' : 'transparent',
                    color: active ? 'var(--color-ink-primary)' : 'var(--color-ink-muted)',
                    fontFamily: 'var(--font-body)',
                    fontSize: '0.8125rem',
                    fontWeight: active ? 600 : 500,
                    cursor: 'pointer',
                    transition: 'background-color 120ms ease-out, color 120ms ease-out, border-color 120ms ease-out',
                  }}
                >
                  {mode.label}
                </button>
              );
            })}
          </div>

          {showWeights && searchType === 'hybrid' && (
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.6rem' }}>
              <span style={{ fontSize: '0.75rem', color: 'var(--color-ink-muted)' }}>
                Signal Bias: {Math.round(semanticWeight * 100)}% AI / {Math.round((1 - semanticWeight) * 100)}% Exact
              </span>
              <input
                type="range"
                min="0.1"
                max="0.9"
                step="0.1"
                value={semanticWeight}
                onChange={(e) => setSemanticWeight(parseFloat(e.target.value))}
                style={{ width: '80px', accentColor: 'var(--color-accent-oxblood)', cursor: 'pointer' }}
              />
            </div>
          )}
        </div>
      </form>

      {/* Suggested Inquiries */}
      <div
        style={{
          display: 'flex',
          alignItems: 'center',
          justifyContent: showWeights ? 'flex-start' : 'center',
          gap: '8px',
          flexWrap: 'wrap',
          marginTop: '16px',
          fontSize: '0.8125rem',
        }}
      >
        <span className="meta-mono" style={{ textTransform: 'uppercase', letterSpacing: '0.04em' }}>
          Suggested Inquiries:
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
            style={{
              backgroundColor: '#FFFFFF',
              border: '1px solid var(--color-paper-border)',
              borderRadius: 'var(--radius-full)',
              padding: '4px 12px',
              fontSize: '0.75rem',
              fontFamily: 'var(--font-body)',
              fontWeight: 500,
              color: 'var(--color-ink-secondary)',
              cursor: 'pointer',
              transition: 'border-color 120ms ease-out, color 120ms ease-out',
            }}
          >
            {tag}
          </button>
        ))}
      </div>
    </div>
  );
}
