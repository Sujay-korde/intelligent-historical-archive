'use client';

import React, { useEffect, useState } from 'react';
import {
  Building2,
  Key,
  Shield,
  ShieldCheck,
  UserCheck,
  CheckCircle2,
  Copy,
  Lock,
  PlusCircle,
  RotateCcw,
} from 'lucide-react';

const API_BASE = process.env.NEXT_PUBLIC_API_URL || '';

export default function InstitutionsPage() {
  const [institutions, setInstitutions] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [instName, setInstName] = useState('');
  const [instDomain, setInstDomain] = useState('');
  const [keyInstId, setKeyInstId] = useState('');
  const [keyRole, setKeyRole] = useState('INSTITUTION_ADMIN');
  const [keyName, setKeyName] = useState('');
  const [generatedKey, setGeneratedKey] = useState<string | null>(null);
  const [activeRole, setActiveRole] = useState<string>('PUBLIC_USER');
  const [notification, setNotification] = useState<string | null>(null);

  const loadInstitutions = async () => {
    setLoading(true);
    try {
      const resp = await fetch(`${API_BASE}/api/v1/institutions`);
      if (resp.ok) {
        const data = await resp.json();
        setInstitutions(data);
        if (data.length > 0 && !keyInstId) {
          setKeyInstId(data[0].id);
        }
      }
    } catch (e) {
      console.error('Failed to load institutions:', e);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadInstitutions();
    const savedRole = localStorage.getItem('user_role') || 'PUBLIC_USER';
    setActiveRole(savedRole);
  }, []);

  const handleCreateInstitution = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!instName.trim()) return;
    try {
      const resp = await fetch(`${API_BASE}/api/v1/institutions`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ name: instName.trim(), domain: instDomain.trim() || undefined }),
      });
      if (resp.ok) {
        setInstName('');
        setInstDomain('');
        setNotification('Institution onboarded successfully.');
        loadInstitutions();
      } else {
        const err = await resp.json();
        alert(err.detail || 'Failed to onboard institution');
      }
    } catch (e: any) {
      alert(`Error: ${e.message}`);
    }
  };

  const handleGenerateKey = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!keyInstId) return;
    try {
      const resp = await fetch(`${API_BASE}/api/v1/institutions/api-keys`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          name: keyName || 'Curator API Key',
          institution_id: keyInstId,
          role: keyRole,
        }),
      });
      if (resp.ok) {
        const data = await resp.json();
        setGeneratedKey(data.api_key);
        setNotification(`API Key generated for role ${keyRole}.`);
      } else {
        const err = await resp.json();
        alert(err.detail || 'Failed to generate key');
      }
    } catch (e: any) {
      alert(`Error: ${e.message}`);
    }
  };

  const handleSwitchActiveRole = (role: string) => {
    setActiveRole(role);
    localStorage.setItem('user_role', role);
    setNotification(`Active role switched to: ${role}. Search and media access rules now apply.`);
  };

  return (
    <div style={{ minHeight: '100vh', backgroundColor: 'var(--color-paper-base)' }}>
      <main className="container-research" style={{ paddingTop: '2.5rem', paddingBottom: '6rem' }}>
        <div style={{ marginBottom: '2.5rem' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '0.4rem' }}>
            <Building2 size={16} color="var(--color-accent-oxblood)" />
            <span
              style={{
                fontSize: '0.75rem',
                fontWeight: 600,
                textTransform: 'uppercase',
                letterSpacing: '0.06em',
                color: 'var(--color-accent-oxblood)',
              }}
            >
              Institutional Tenancy & Authorization
            </span>
          </div>
          <h1 className="font-display" style={{ fontSize: '2.4rem', fontWeight: 600, color: 'var(--color-ink-primary)' }}>
            Institutions & Role Governance
          </h1>
          <p style={{ color: 'var(--color-ink-muted)', maxWidth: '780px', marginTop: '0.5rem', fontSize: '0.95rem' }}>
            Manage archival organizations, universities, and museums. Enforce strict multi-tenant data isolation and role-based permissions across ingest, search, and restricted media assets.
          </p>
        </div>

        {notification && (
          <div
            style={{
              padding: '0.85rem 1.25rem',
              backgroundColor: '#ECFDF5',
              border: '1px solid #A7F3D0',
              borderRadius: 'var(--radius-sm)',
              marginBottom: '1.5rem',
              color: '#065F46',
              fontSize: '0.875rem',
              display: 'flex',
              alignItems: 'center',
              gap: '0.5rem',
            }}
          >
            <CheckCircle2 size={16} color="#059669" />
            <span>{notification}</span>
          </div>
        )}

        {/* Role Simulator Switcher */}
        <div className="archival-panel" style={{ padding: '1.25rem 1.5rem', marginBottom: '2rem' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '1rem' }}>
            <div>
              <strong style={{ fontSize: '0.9rem', color: 'var(--color-ink-primary)', display: 'block' }}>
                Active Client Role Simulator
              </strong>
              <span style={{ fontSize: '0.8rem', color: 'var(--color-ink-muted)' }}>
                Simulate how search filtering and media protection respond to different authorization levels.
              </span>
            </div>

            <div style={{ display: 'flex', gap: '0.5rem' }}>
              {['PUBLIC_USER', 'RESEARCHER', 'CURATOR', 'INSTITUTION_ADMIN', 'SUPERADMIN'].map((role) => {
                const isActive = activeRole === role;
                return (
                  <button
                    key={role}
                    type="button"
                    onClick={() => handleSwitchActiveRole(role)}
                    style={{
                      padding: '0.45rem 0.85rem',
                      borderRadius: 'var(--radius-sm)',
                      fontSize: '0.775rem',
                      fontWeight: isActive ? 600 : 400,
                      backgroundColor: isActive ? 'var(--color-accent-oxblood)' : 'var(--color-paper-surface)',
                      color: isActive ? '#FFFFFF' : 'var(--color-ink-secondary)',
                      border: isActive ? '1px solid var(--color-accent-oxblood)' : '1px solid var(--color-paper-border)',
                      cursor: 'pointer',
                    }}
                  >
                    {role}
                  </button>
                );
              })}
            </div>
          </div>
        </div>

        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '2rem' }}>
          {/* Onboard Institution */}
          <div className="archival-panel" style={{ padding: '1.75rem' }}>
            <h3 style={{ fontSize: '1.1rem', fontWeight: 600, color: 'var(--color-ink-primary)', marginBottom: '1.25rem' }}>
              Onboard Archival Institution
            </h3>
            <form onSubmit={handleCreateInstitution} style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
              <div>
                <label style={{ display: 'block', fontSize: '0.8rem', fontWeight: 600, color: 'var(--color-ink-secondary)', marginBottom: '0.35rem' }}>
                  Institution / Museum Name:
                </label>
                <input
                  type="text"
                  required
                  placeholder="e.g. National Archives of India"
                  value={instName}
                  onChange={(e) => setInstName(e.target.value)}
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

              <div>
                <label style={{ display: 'block', fontSize: '0.8rem', fontWeight: 600, color: 'var(--color-ink-secondary)', marginBottom: '0.35rem' }}>
                  Domain (Optional):
                </label>
                <input
                  type="text"
                  placeholder="e.g. archives.gov.in"
                  value={instDomain}
                  onChange={(e) => setInstDomain(e.target.value)}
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

              <button type="submit" className="btn-archival btn-oxblood" style={{ alignSelf: 'flex-start', marginTop: '0.5rem' }}>
                Onboard Institution
              </button>
            </form>
          </div>

          {/* Generate API Key */}
          <div className="archival-panel" style={{ padding: '1.75rem' }}>
            <h3 style={{ fontSize: '1.1rem', fontWeight: 600, color: 'var(--color-ink-primary)', marginBottom: '1.25rem' }}>
              Issue Tenant API Key
            </h3>
            <form onSubmit={handleGenerateKey} style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
              <div>
                <label style={{ display: 'block', fontSize: '0.8rem', fontWeight: 600, color: 'var(--color-ink-secondary)', marginBottom: '0.35rem' }}>
                  Select Institution:
                </label>
                <select
                  value={keyInstId}
                  onChange={(e) => setKeyInstId(e.target.value)}
                  style={{
                    width: '100%',
                    padding: '0.6rem 0.85rem',
                    borderRadius: 'var(--radius-sm)',
                    border: '1px solid var(--color-paper-border)',
                    backgroundColor: '#FFFFFF',
                    fontSize: '0.875rem',
                  }}
                >
                  {institutions.map((inst) => (
                    <option key={inst.id} value={inst.id}>
                      {inst.name} ({inst.slug})
                    </option>
                  ))}
                </select>
              </div>

              <div>
                <label style={{ display: 'block', fontSize: '0.8rem', fontWeight: 600, color: 'var(--color-ink-secondary)', marginBottom: '0.35rem' }}>
                  Assigned Role:
                </label>
                <select
                  value={keyRole}
                  onChange={(e) => setKeyRole(e.target.value)}
                  style={{
                    width: '100%',
                    padding: '0.6rem 0.85rem',
                    borderRadius: 'var(--radius-sm)',
                    border: '1px solid var(--color-paper-border)',
                    backgroundColor: '#FFFFFF',
                    fontSize: '0.875rem',
                  }}
                >
                  <option value="CURATOR">Curator (Metadata edit, HITL review, RESTRICTED access)</option>
                  <option value="INSTITUTION_ADMIN">Institution Admin (Batch upload, user management)</option>
                  <option value="RESEARCHER">Researcher (Institutional access, read-only)</option>
                  <option value="SUPERADMIN">Superadmin (Global cross-tenant access)</option>
                </select>
              </div>

              <div>
                <label style={{ display: 'block', fontSize: '0.8rem', fontWeight: 600, color: 'var(--color-ink-secondary)', marginBottom: '0.35rem' }}>
                  Key Label:
                </label>
                <input
                  type="text"
                  placeholder="e.g. Production Ingest Daemon Key"
                  value={keyName}
                  onChange={(e) => setKeyName(e.target.value)}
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

              <button type="submit" className="btn-archival btn-oxblood" style={{ alignSelf: 'flex-start', marginTop: '0.5rem' }}>
                Generate Secure API Key
              </button>
            </form>

            {generatedKey && (
              <div
                style={{
                  marginTop: '1.25rem',
                  padding: '1rem',
                  backgroundColor: '#FFFBEB',
                  border: '1px solid #FCD34D',
                  borderRadius: 'var(--radius-sm)',
                }}
              >
                <div style={{ fontSize: '0.75rem', fontWeight: 600, color: '#B45309', marginBottom: '0.25rem' }}>
                  Copy API Key (Shown only once):
                </div>
                <code style={{ fontSize: '0.8rem', wordBreak: 'break-all', display: 'block', color: '#78350F' }}>
                  {generatedKey}
                </code>
              </div>
            )}
          </div>
        </div>

        {/* Existing Institutions List */}
        <div className="archival-panel" style={{ marginTop: '2.5rem', padding: '1.75rem' }}>
          <h3 style={{ fontSize: '1.1rem', fontWeight: 600, color: 'var(--color-ink-primary)', marginBottom: '1rem' }}>
            Registered Tenant Institutions ({institutions.length})
          </h3>
          {loading ? (
            <p style={{ fontSize: '0.85rem', color: 'var(--color-ink-muted)' }}>Loading institutions...</p>
          ) : institutions.length === 0 ? (
            <p style={{ fontSize: '0.85rem', color: 'var(--color-ink-muted)' }}>No institutions registered yet.</p>
          ) : (
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(320px, 1fr))', gap: '1rem' }}>
              {institutions.map((inst) => (
                <div
                  key={inst.id}
                  style={{
                    padding: '1rem 1.25rem',
                    borderRadius: 'var(--radius-sm)',
                    border: '1px solid var(--color-paper-border)',
                    backgroundColor: 'var(--color-paper-surface)',
                  }}
                >
                  <strong style={{ fontSize: '0.95rem', color: 'var(--color-ink-primary)', display: 'block' }}>
                    {inst.name}
                  </strong>
                  <div style={{ fontSize: '0.8rem', color: 'var(--color-ink-muted)', marginTop: '0.25rem' }}>
                    Slug: <code>{inst.slug}</code> • Status: {inst.is_active ? 'ACTIVE' : 'INACTIVE'}
                  </div>
                  <div style={{ fontSize: '0.75rem', color: 'var(--color-ink-secondary)', marginTop: '0.25rem' }}>
                    ID: {inst.id}
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      </main>
    </div>
  );
}
