import type { Metadata } from 'next';
import Link from 'next/link';
import './globals.css';
import GlobalNav from '../components/GlobalNav';

export const metadata: Metadata = {
  title: 'The Intelligent Historical Archive | Connected Memory',
  description: 'AI-Powered Archival Discovery, Dense Semantic Search, and Relational Knowledge Graphs',
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <head>
        <link rel="preconnect" href="https://fonts.googleapis.com" />
        <link rel="preconnect" href="https://fonts.gstatic.com" crossOrigin="anonymous" />
      </head>
      <body>
        <GlobalNav />
        <main>{children}</main>
        <footer
          style={{
            borderTop: '1px solid var(--color-paper-border)',
            backgroundColor: 'var(--color-paper-surface)',
            padding: '48px 0',
            marginTop: '56px',
            color: 'var(--color-ink-muted)',
            fontSize: '0.875rem',
          }}
        >
          <div className="container-editorial" style={{ textAlign: 'center' }}>
            <div
              className="font-display"
              style={{
                fontSize: '1.25rem',
                color: 'var(--color-ink-primary)',
                fontWeight: 600,
                letterSpacing: '-0.01em',
                marginBottom: '8px',
              }}
            >
              The Intelligent Historical Archive
            </div>
            <p className="prose-measure" style={{ margin: '0 auto 24px', fontSize: '0.875rem' }}>
              Preserving primary historical sources with immutable archival provenance, dense semantic indexing via PostgreSQL pgvector, and multi-framework evaluation.
            </p>
            <div style={{ display: 'flex', justifyContent: 'center', flexWrap: 'wrap', gap: '24px', fontSize: '0.8125rem', fontWeight: 500 }}>
              <Link href="/explore" style={{ color: 'var(--color-accent-oxblood)', textDecoration: 'none' }}>
                Explore Archive
              </Link>
              <Link href="/connections" style={{ color: 'var(--color-accent-oxblood)', textDecoration: 'none' }}>
                Knowledge Graph
              </Link>
              <Link href="/collections" style={{ color: 'var(--color-accent-oxblood)', textDecoration: 'none' }}>
                Collections
              </Link>
              <Link href="/about" style={{ color: 'var(--color-accent-oxblood)', textDecoration: 'none' }}>
                About &amp; Provenance
              </Link>
              <a
                href={`${process.env.NEXT_PUBLIC_API_URL || ''}/api/v1/docs`}
                target="_blank"
                rel="noreferrer"
                style={{ color: 'var(--color-ink-muted)', textDecoration: 'none' }}
              >
                API Docs
              </a>
            </div>
          </div>
        </footer>
      </body>
    </html>
  );
}
