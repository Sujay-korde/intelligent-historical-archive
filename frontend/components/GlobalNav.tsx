'use client';

import React, { useEffect, useState } from 'react';
import Link from 'next/link';
import { usePathname } from 'next/navigation';
import { Search, Layers, BookOpen, Compass, Info, UploadCloud, Building2, Edit3, ShieldCheck } from 'lucide-react';
import { getHealthStatus } from '../lib/api';

export default function GlobalNav() {
  const pathname = usePathname();
  const [systemOnline, setSystemOnline] = useState<boolean>(true);

  useEffect(() => {
    getHealthStatus()
      .then((h) => setSystemOnline(h?.status === 'healthy' || h?.status === 'ok'))
      .catch(() => setSystemOnline(false));
  }, []);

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

  return (
    <header
      style={{
        borderBottom: '1px solid var(--color-paper-border)',
        backgroundColor: 'rgba(250, 248, 245, 0.88)',
        backdropFilter: 'blur(12px)',
        WebkitBackdropFilter: 'blur(12px)',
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
          height: '64px',
          gap: '1rem',
        }}
      >
        {/* Brand Masthead */}
        <Link
          href="/"
          style={{
            textDecoration: 'none',
            display: 'flex',
            alignItems: 'center',
            gap: '0.65rem',
            flexShrink: 0,
          }}
        >
          <span
            style={{
              width: '28px',
              height: '28px',
              borderRadius: '7px',
              background: 'linear-gradient(135deg, var(--color-accent-oxblood), #541219)',
              color: '#FAF8F5',
              display: 'inline-flex',
              alignItems: 'center',
              justifyContent: 'center',
              fontFamily: 'Newsreader, Georgia, serif',
              fontWeight: 700,
              fontSize: '0.95rem',
              letterSpacing: '0.02em',
              boxShadow: 'var(--shadow-sm)',
            }}
          >
            IA
          </span>
          <div style={{ display: 'flex', flexDirection: 'column', lineHeight: 1.1 }}>
            <span
              className="font-display"
              style={{
                fontSize: '1.15rem',
                fontWeight: 600,
                letterSpacing: '-0.01em',
                color: 'var(--color-ink-primary)',
                whiteSpace: 'nowrap',
              }}
            >
              Intelligent Archive
            </span>
            <span
              style={{
                fontSize: '0.66rem',
                color: 'var(--color-ink-muted)',
                letterSpacing: '0.06em',
                textTransform: 'uppercase',
                fontWeight: 500,
              }}
            >
              Connected Memory
            </span>
          </div>
        </Link>

        {/* Primary Navigation Links */}
        <nav
          style={{
            display: 'flex',
            gap: '0.15rem',
            alignItems: 'center',
            overflowX: 'auto',
            scrollbarWidth: 'none',
          }}
        >
          {navLinks.map((item) => {
            const isActive = pathname === item.href || (item.href !== '/' && pathname.startsWith(item.href));
            const Icon = item.icon;
            return (
              <Link
                key={item.href}
                href={item.href}
                style={{
                  display: 'inline-flex',
                  alignItems: 'center',
                  gap: '0.35rem',
                  padding: '0.42rem 0.7rem',
                  borderRadius: 'var(--radius-sm)',
                  fontSize: '0.825rem',
                  fontWeight: isActive ? 600 : 500,
                  color: isActive ? 'var(--color-accent-oxblood)' : 'var(--color-ink-secondary)',
                  backgroundColor: isActive ? 'var(--color-accent-oxblood-subtle)' : 'transparent',
                  textDecoration: 'none',
                  whiteSpace: 'nowrap',
                  transition: 'all 0.15s ease',
                }}
              >
                <Icon size={14} strokeWidth={isActive ? 2.2 : 1.8} color={isActive ? 'var(--color-accent-oxblood)' : 'var(--color-ink-muted)'} />
                {item.label}
              </Link>
            );
          })}
        </nav>

        {/* Quick Search & System Status Indicator */}
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem', flexShrink: 0 }}>
          <Link
            href="/explore"
            style={{
              display: 'inline-flex',
              alignItems: 'center',
              gap: '0.5rem',
              padding: '0.38rem 0.75rem',
              borderRadius: 'var(--radius-sm)',
              border: '1px solid var(--color-paper-border)',
              backgroundColor: '#FFFFFF',
              color: 'var(--color-ink-muted)',
              fontSize: '0.78rem',
              textDecoration: 'none',
              whiteSpace: 'nowrap',
              boxShadow: 'var(--shadow-sm)',
            }}
          >
            <Search size={13} />
            <span>Search</span>
            <kbd
              style={{
                background: 'var(--color-paper-surface)',
                padding: '0.05rem 0.35rem',
                borderRadius: '4px',
                fontSize: '0.68rem',
                fontFamily: 'JetBrains Mono, monospace',
                border: '1px solid var(--color-paper-border)',
              }}
            >
              ⌘K
            </kbd>
          </Link>

          <div
            style={{
              display: 'inline-flex',
              alignItems: 'center',
              gap: '0.4rem',
              fontSize: '0.74rem',
              fontWeight: 500,
              color: systemOnline ? '#1F573F' : 'var(--color-accent-oxblood)',
              backgroundColor: systemOnline ? '#EBF3EE' : 'var(--color-accent-oxblood-subtle)',
              border: `1px solid ${systemOnline ? '#CBE0D3' : '#EAD0D3'}`,
              padding: '0.28rem 0.65rem',
              borderRadius: '999px',
              whiteSpace: 'nowrap',
            }}
            title="PostgreSQL 16 & pgvector Live Engine"
          >
            <span
              style={{
                width: '6px',
                height: '6px',
                borderRadius: '50%',
                backgroundColor: systemOnline ? '#218358' : '#B91C1C',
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
