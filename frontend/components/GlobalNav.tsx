'use client';

import React, { useEffect, useState } from 'react';
import Link from 'next/link';
import { usePathname, useRouter } from 'next/navigation';
import { Search, Layers, BookOpen, Compass, Info, UploadCloud, Building2, Edit3, ShieldCheck } from 'lucide-react';
import { getHealthStatus } from '../lib/api';

export default function GlobalNav() {
  const pathname = usePathname();
  const router = useRouter();
  const [systemOnline, setSystemOnline] = useState<boolean>(true);

  useEffect(() => {
    getHealthStatus()
      .then((h) => setSystemOnline(h?.status === 'healthy' || h?.status === 'ok'))
      .catch(() => setSystemOnline(false));
  }, []);

  useEffect(() => {
    const onKeyDown = (e: KeyboardEvent) => {
      if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'k') {
        e.preventDefault();
        const searchEl = document.querySelector<HTMLInputElement>('[data-archival-search="true"]');
        if (searchEl) {
          searchEl.focus();
          searchEl.select();
        } else {
          router.push('/explore');
        }
      }
    };
    window.addEventListener('keydown', onKeyDown);
    return () => window.removeEventListener('keydown', onKeyDown);
  }, [router]);

  const navLinks = [
    { href: '/explore', label: 'Explore', icon: Compass },
    { href: '/assessments', label: 'Frameworks', icon: ShieldCheck },
    { href: '/connections', label: 'Graph', icon: Layers },
    { href: '/collections', label: 'Collections', icon: BookOpen },
    { href: '/deposit', label: 'Deposit', icon: UploadCloud },
    { href: '/curate', label: 'Curate', icon: Edit3 },
    { href: '/institutions', label: 'Institutions', icon: Building2 },
    { href: '/about', label: 'About', icon: Info },
  ];

  const handleShortcutClick = () => {
    const searchEl = document.querySelector<HTMLInputElement>('[data-archival-search="true"]');
    if (searchEl) {
      searchEl.focus();
      searchEl.select();
    } else {
      router.push('/explore');
    }
  };

  return (
    <header
      style={{
        borderBottom: '1px solid var(--color-paper-border)',
        backgroundColor: 'rgba(250, 248, 245, 0.90)',
        backdropFilter: 'blur(8px)',
        WebkitBackdropFilter: 'blur(8px)',
        position: 'sticky',
        top: 0,
        zIndex: 100,
      }}
    >
      <div
        className="container-research"
        style={{
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'center',
          minHeight: '64px',
          gap: '16px',
        }}
      >
        {/* Brand Masthead */}
        <Link
          href="/"
          style={{
            textDecoration: 'none',
            display: 'flex',
            alignItems: 'center',
            gap: '12px',
            flexShrink: 0,
          }}
        >
          <span
            style={{
              width: '32px',
              height: '32px',
              borderRadius: '8px',
              backgroundColor: 'var(--color-accent-oxblood)',
              color: '#FFFFFF',
              display: 'inline-flex',
              alignItems: 'center',
              justifyContent: 'center',
              fontFamily: 'var(--font-display)',
              fontWeight: 600,
              fontSize: '1rem',
              letterSpacing: '0.02em',
            }}
          >
            IA
          </span>
          <div style={{ display: 'flex', flexDirection: 'column', lineHeight: 1.15 }}>
            <span
              className="font-display"
              style={{
                fontSize: '1.125rem',
                fontWeight: 600,
                letterSpacing: '-0.01em',
                color: 'var(--color-ink-primary)',
                whiteSpace: 'nowrap',
              }}
            >
              Intelligent Archive
            </span>
            <span
              className="meta-mono"
              style={{
                fontSize: '0.6875rem',
                color: 'var(--color-ink-muted)',
                letterSpacing: '0.04em',
                textTransform: 'uppercase',
              }}
            >
              Connected Memory
            </span>
          </div>
        </Link>

        {/* Scrollable Single-Line Navigation Tabs */}
        <nav aria-label="Primary" className="nav-tabs-scroll" style={{ flex: 1, minWidth: 0, justifyContent: 'flex-start' }}>
          {navLinks.map((item) => {
            const isActive = pathname === item.href || (item.href !== '/' && pathname.startsWith(item.href));
            const Icon = item.icon;
            return (
              <Link
                key={item.href}
                href={item.href}
                style={{
                  position: 'relative',
                  display: 'inline-flex',
                  alignItems: 'center',
                  gap: '6px',
                  height: '64px',
                  padding: '0 12px',
                  fontSize: '0.8125rem',
                  fontWeight: isActive ? 600 : 500,
                  color: isActive ? 'var(--color-accent-oxblood)' : 'var(--color-ink-secondary)',
                  textDecoration: 'none',
                  whiteSpace: 'nowrap',
                  borderBottom: isActive ? '2px solid var(--color-accent-oxblood)' : '2px solid transparent',
                  transition: 'color 150ms ease, border-color 150ms ease',
                }}
              >
                <Icon size={14} strokeWidth={isActive ? 2.1 : 1.75} color={isActive ? 'var(--color-accent-oxblood)' : 'var(--color-ink-muted)'} />
                <span>{item.label}</span>
              </Link>
            );
          })}
        </nav>

        {/* Interactive Search Shortcut & Live Status */}
        <div style={{ display: 'flex', alignItems: 'center', gap: '8px', flexShrink: 0 }}>
          <button
            type="button"
            onClick={handleShortcutClick}
            title="Jump to Archive Search (⌘K)"
            style={{
              display: 'inline-flex',
              alignItems: 'center',
              gap: '8px',
              minHeight: '36px',
              padding: '6px 10px',
              borderRadius: 'var(--radius-md)',
              border: '1px solid var(--color-paper-border)',
              backgroundColor: '#FFFFFF',
              color: 'var(--color-ink-muted)',
              fontFamily: 'var(--font-body)',
              fontSize: '0.8125rem',
              fontWeight: 500,
              cursor: 'pointer',
              whiteSpace: 'nowrap',
              transition: 'border-color 150ms ease, box-shadow 150ms ease',
            }}
          >
            <Search size={13} />
            <span>Search</span>
            <kbd
              style={{
                backgroundColor: 'var(--color-paper-surface)',
                color: 'var(--color-ink-muted)',
                padding: '2px 6px',
                borderRadius: 'var(--radius-xs)',
                fontSize: '0.75rem',
                fontFamily: 'var(--font-mono)',
                border: '1px solid var(--color-paper-border)',
              }}
            >
              ⌘K
            </kbd>
          </button>

          <div
            className="pill-status"
            style={{
              color: systemOnline ? '#1F573F' : 'var(--color-accent-oxblood)',
              backgroundColor: systemOnline ? 'rgba(31, 87, 63, 0.08)' : 'var(--color-accent-oxblood-subtle)',
              border: `1px solid ${systemOnline ? 'rgba(31, 87, 63, 0.22)' : 'rgba(124, 29, 38, 0.22)'}`,
            }}
            title="PostgreSQL 16 & pgvector Live Engine"
          >
            <span
              style={{
                width: '6px',
                height: '6px',
                borderRadius: 'var(--radius-full)',
                backgroundColor: systemOnline ? '#1F573F' : 'var(--color-accent-oxblood)',
                display: 'inline-block',
              }}
            />
            <span>{systemOnline ? 'Live' : 'Offline'}</span>
          </div>
        </div>
      </div>
    </header>
  );
}
