import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import React from 'react';
import { renderToStaticMarkup } from 'react-dom/server';
import { StaticRouter } from 'react-router-dom/server';
import { describe, expect, it, vi } from 'vitest';

const mockAuthState = {
  isAuthenticated: true,
  role: 'citizen',
  authLoading: false,
  profile: {
    uid: 'citizen-1',
    displayName: 'Asha Mysuru',
    role: 'citizen',
    district: 'Mysuru',
    locality: 'Saraswathipuram',
  },
  isConfigured: false,
  authError: null,
  logout: async () => {},
};

vi.mock('../src/hooks/useAuth', async (importOriginal) => {
  const actual = await importOriginal();
  return {
    ...actual,
    useAuth: () => mockAuthState,
  };
});

import VerificationBadge from '../src/components/VerificationBadge';
import CitizenDashboard from '../src/features/citizen/CitizenDashboard';
import LandingPage from '../src/features/landing/LandingPage';
import ConsentsPage from '../src/features/referrals/ConsentsPage';
import AdminDashboard from '../src/features/roles/AdminDashboard';
import ProviderDashboard from '../src/features/roles/ProviderDashboard';
import WorkerDashboard from '../src/features/roles/WorkerDashboard';
import { LanguageProvider } from '../src/hooks/useLanguage';
import en from '../src/locales/en';
import kn from '../src/locales/kn';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const CLIENT_SRC_DIR = path.resolve(__dirname, '..', 'src');

function collectKeys(obj, prefix = '') {
  return Object.keys(obj)
    .sort()
    .flatMap((key) => {
      const full = prefix ? `${prefix}.${key}` : key;
      const val = obj[key];
      if (val && typeof val === 'object' && !Array.isArray(val)) {
        return collectKeys(val, full);
      }
      return [full];
    });
}

function collectValues(obj) {
  return Object.values(obj).flatMap((val) => {
    if (val && typeof val === 'object' && !Array.isArray(val)) {
      return collectValues(val);
    }
    return [String(val)];
  });
}

function collectFilesRecursive(dir) {
  const entries = fs.readdirSync(dir, { withFileTypes: true });
  return entries.flatMap((entry) => {
    const resolved = path.join(dir, entry.name);
    if (entry.isDirectory()) return collectFilesRecursive(resolved);
    return [resolved];
  });
}

function renderLang(element, language = 'en', location = '/') {
  return renderToStaticMarkup(
    React.createElement(
      StaticRouter,
      { location },
      React.createElement(LanguageProvider, { initialLanguage: language }, element)
    )
  );
}

describe('Phase 9 QA: localization parity, demo verification labels, and frontend secret safety', () => {
  it('maintains 100% recursive EN and KN translation key parity and removes demo text from UI copy', () => {
    expect(collectKeys(en)).toEqual(collectKeys(kn));
    for (const value of collectValues(en)) {
      expect(value.toLowerCase()).not.toContain('demo');
    }
    for (const value of collectValues(kn)) {
      expect(value).not.toContain('ಡೆಮೊ');
    }
  });

  it('renders public landing, citizen, provider, worker, admin, and consents portals in both EN and KN', () => {
    mockAuthState.isAuthenticated = false;
    mockAuthState.role = null;
    expect(renderLang(React.createElement(LandingPage), 'en', '/')).toContain(en.landing.title);
    expect(renderLang(React.createElement(LandingPage), 'kn', '/')).toContain(kn.landing.title);

    mockAuthState.isAuthenticated = true;
    mockAuthState.role = 'citizen';
    expect(renderLang(React.createElement(CitizenDashboard), 'kn', '/dashboard')).toContain(
      kn.dashboard.welcome
    );
    expect(renderLang(React.createElement(ConsentsPage), 'kn', '/consents')).toContain(
      kn.referrals.consentsTitle
    );

    mockAuthState.role = 'provider';
    expect(renderLang(React.createElement(ProviderDashboard), 'en', '/provider')).toContain(
      en.portals.providerTitle
    );
    expect(renderLang(React.createElement(ProviderDashboard), 'kn', '/provider')).toContain(
      kn.portals.providerTitle
    );

    mockAuthState.role = 'health_worker';
    expect(renderLang(React.createElement(WorkerDashboard), 'en', '/worker')).toContain(
      en.portals.workerTitle
    );
    expect(renderLang(React.createElement(WorkerDashboard), 'kn', '/worker')).toContain(
      kn.portals.workerTitle
    );

    mockAuthState.role = 'admin';
    expect(renderLang(React.createElement(AdminDashboard), 'kn', '/admin')).toContain(
      kn.admin.title
    );
  });

  it('never renders demo or unverified records as officially verified', () => {
    const demoSchemeBadge = renderLang(
      React.createElement(VerificationBadge, {
        type: 'scheme',
        record: { isDemo: true, verificationStatus: 'verified' },
      })
    );
    expect(demoSchemeBadge).toContain(en.badges.schemeDemo);
    expect(demoSchemeBadge).not.toContain(en.badges.schemeVerified);

    const demoProviderBadge = renderLang(
      React.createElement(VerificationBadge, {
        type: 'provider',
        record: { isDemo: true, verificationStatus: 'verified' },
      })
    );
    expect(demoProviderBadge).toContain(en.badges.providerDemo);
    expect(demoProviderBadge).not.toContain(en.badges.providerVerified);
  });

  it('keeps server-only secrets out of frontend source code and built bundle', () => {
    const srcFiles = collectFilesRecursive(CLIENT_SRC_DIR).filter((file) =>
      /\.(js|jsx|ts|tsx)$/.test(file)
    );
    expect(srcFiles.length).toBeGreaterThan(10);

    const forbiddenPatterns = [
      'SUPABASE_SERVICE_ROLE_KEY',
      'SUPABASE_JWT_SECRET',
      'LLM_API_KEY',
      'sb_secret_',
      'FIREBASE_',
    ];

    for (const file of srcFiles) {
      const content = fs.readFileSync(file, 'utf8');
      for (const pattern of forbiddenPatterns) {
        expect(content, `${pattern} found in ${file}`).not.toContain(pattern);
      }
    }

    const distDir = path.resolve(__dirname, '..', 'dist');
    if (fs.existsSync(distDir)) {
      const builtFiles = collectFilesRecursive(distDir).filter((file) =>
        /\.(js|html)$/.test(file)
      );
      const bundleForbidden = [
        'SUPABASE_SERVICE_ROLE_KEY',
        'SUPABASE_JWT_SECRET',
        'LLM_API_KEY',
        'FIREBASE_',
      ];
      const realSecretKeyPattern = /sb_secret_[A-Za-z0-9_-]{8,}/;
      for (const file of builtFiles) {
        const content = fs.readFileSync(file, 'utf8');
        for (const pattern of bundleForbidden) {
          expect(content, `${pattern} found in built asset ${file}`).not.toContain(pattern);
        }
        expect(content, `real sb_secret_ key found in ${file}`).not.toMatch(realSecretKeyPattern);
      }
    }
  });
});
