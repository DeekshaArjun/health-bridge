import React from 'react';
import { renderToStaticMarkup } from 'react-dom/server';
import { Route, Routes } from 'react-router-dom';
import { StaticRouter } from 'react-router-dom/server';
import { describe, expect, it, vi } from 'vitest';

const mockAuthState = {
  isAuthenticated: false,
  role: null,
  authLoading: false,
  profile: null,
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

import AppShell from '../src/components/AppShell';
import ProtectedRoute from '../src/components/ProtectedRoute';
import LoginPage from '../src/features/auth/LoginPage';
import RegisterPage from '../src/features/auth/RegisterPage';
import CitizenDashboard from '../src/features/citizen/CitizenDashboard';
import CitizenProfilePage from '../src/features/citizen/CitizenProfilePage';
import LandingPage from '../src/features/landing/LandingPage';
import ProvidersPage from '../src/features/providers/ProvidersPage';
import SchemesPage from '../src/features/schemes/SchemesPage';
import { LanguageProvider } from '../src/hooks/useLanguage';
import { apiRequest } from '../src/lib/apiClient';
import { getSupabaseClient, isSupabaseConfigured } from '../src/lib/supabase';
import en from '../src/locales/en';
import kn from '../src/locales/kn';

function renderWithProviders(element, location = '/') {
  return renderToStaticMarkup(
    React.createElement(
      StaticRouter,
      { location },
      React.createElement(LanguageProvider, null, element)
    )
  );
}

describe('Batch 2 public browsing, auth, RBAC, and localization', () => {
  it('detects missing Supabase client env configuration safely without crashing', () => {
    vi.stubEnv('VITE_SUPABASE_URL', '');
    vi.stubEnv('VITE_SUPABASE_ANON_KEY', '');
    expect(isSupabaseConfigured()).toBe(false);
    vi.unstubAllEnvs();
  });

  it('initializes Supabase client cleanly when valid public config is present', () => {
    vi.stubEnv('VITE_SUPABASE_URL', 'https://example.supabase.co');
    vi.stubEnv('VITE_SUPABASE_ANON_KEY', 'sb_publishable_test_key');
    expect(isSupabaseConfigured()).toBe(true);
    const client = getSupabaseClient();
    expect(Boolean(client && client.auth)).toBe(true);
    vi.unstubAllEnvs();
  });

  it('renders public landing, schemes, and providers pages without login', () => {
    mockAuthState.isAuthenticated = false;
    mockAuthState.role = null;

    const landingHtml = renderWithProviders(
      React.createElement(AppShell, null, React.createElement(LandingPage))
    );
    expect(landingHtml).toContain(en.landing.browseSchemesCta);
    expect(landingHtml).toContain(en.landing.browseProvidersCta);
    expect(landingHtml).toContain(en.common.foodCenter);
    expect(landingHtml).toContain(en.common.medicineService);
    expect(landingHtml).toContain(en.common.governmentWelfare);
    expect(landingHtml).toContain(en.common.communityOrg);
    expect(landingHtml).toContain(en.nav.signIn);
    expect(landingHtml).not.toContain(en.landing.flowHeadline);
    expect(landingHtml).not.toContain(en.landing.healthCheckTitle);

    const schemesHtml = renderWithProviders(
      React.createElement(AppShell, null, React.createElement(SchemesPage)),
      '/schemes'
    );
    expect(schemesHtml).toContain(en.schemes.title);
    expect(schemesHtml).toContain(en.schemes.filterType);
    expect(schemesHtml).toContain(en.common.governmentWelfare);
    expect(schemesHtml).toContain('Committee &amp; Community Support');
    expect(schemesHtml).not.toContain(en.common.includeDemoToggle);

    const providersHtml = renderWithProviders(
      React.createElement(AppShell, null, React.createElement(ProvidersPage)),
      '/providers'
    );
    expect(providersHtml).toContain(en.providers.title);
    expect(providersHtml).toContain(en.providers.filterServiceType);
    expect(providersHtml).toContain(en.common.communityOrg);
  });

  it('renders login and citizen-only registration forms with accessible labels', () => {
    mockAuthState.isAuthenticated = false;
    mockAuthState.role = null;

    const loginHtml = renderWithProviders(React.createElement(LoginPage), '/login');
    expect(loginHtml).toContain(en.auth.loginTitle);
    expect(loginHtml).toContain(en.auth.signInAsLabel);
    expect(loginHtml).toContain(en.auth.roleUserTab);
    expect(loginHtml).toContain(en.auth.roleAdminTab);
    expect(loginHtml).toContain(en.auth.supabaseNotConfigured);

    const registerHtml = renderWithProviders(React.createElement(RegisterPage), '/register');
    expect(registerHtml).toContain(en.auth.registerTitle);
    expect(registerHtml).toContain(en.auth.registerSubtitle);
    expect(registerHtml).toContain(en.auth.accountTypeLabel);
    expect(registerHtml).toContain(en.auth.accountTypeCitizen);
    expect(registerHtml).toContain(en.auth.accountTypeAdmin);
    expect(registerHtml).not.toContain('Admin registration passcode');
    expect(registerHtml).toContain(en.profile.languageLabel);
    expect(registerHtml).toContain(en.profile.localityLabel);
  });

  it('blocks unauthenticated and unauthorized roles on ProtectedRoute', () => {
    mockAuthState.isAuthenticated = false;
    mockAuthState.role = null;

    const redirectHtml = renderWithProviders(
      React.createElement(
        Routes,
        null,
        React.createElement(Route, {
          path: '/dashboard',
          element: React.createElement(
            ProtectedRoute,
            { allowedRoles: ['citizen'] },
            React.createElement('div', null, 'Citizen Secret')
          ),
        })
      ),
      '/dashboard'
    );
    expect(redirectHtml).toBe('');
    expect(redirectHtml).not.toContain('Citizen Secret');

    // Wrong role (citizen accessing admin)
    mockAuthState.isAuthenticated = true;
    mockAuthState.role = 'citizen';
    const deniedHtml = renderWithProviders(
      React.createElement(
        ProtectedRoute,
        { allowedRoles: ['admin'] },
        React.createElement('div', null, 'Admin Secret')
      )
    );
    expect(deniedHtml).toContain(en.common.accessDeniedTitle);
    expect(deniedHtml).not.toContain('Admin Secret');

    // Allowed role (citizen dashboard + profile)
    mockAuthState.profile = {
      displayName: 'Asha Mysuru',
      email: 'asha@example.com',
      role: 'citizen',
      district: 'Mysuru',
      preferredLanguage: 'en',
    };
    const dashboardHtml = renderWithProviders(
      React.createElement(
        ProtectedRoute,
        { allowedRoles: ['citizen'] },
        React.createElement(CitizenDashboard)
      )
    );
    expect(dashboardHtml).toContain('Asha Mysuru');
    expect(dashboardHtml).toContain(en.dashboard.whatHelpTitle);

    const profileHtml = renderWithProviders(React.createElement(CitizenProfilePage), '/profile');
    expect(profileHtml).toContain('asha@example.com');
    expect(profileHtml).toContain(en.profile.saveButton);
  });

  it('renders Kannada strings cleanly when language is switched to kn', () => {
    globalThis.window = {
      localStorage: {
        getItem: () => 'kn',
        setItem: () => {},
      },
    };
    globalThis.document = { documentElement: { lang: 'en' } };
    mockAuthState.isAuthenticated = false;
    mockAuthState.role = null;

    const knHtml = renderWithProviders(
      React.createElement(AppShell, null, React.createElement(LandingPage))
    );
    expect(knHtml).toContain(kn.landing.title);
    expect(knHtml).toContain(kn.landing.browseSchemesCta);

    delete globalThis.window;
    delete globalThis.document;
  });

  it('attaches Bearer token and parses API error responses cleanly', async () => {
    const fetchSpy = vi.fn().mockResolvedValue({
      ok: false,
      status: 403,
      json: async () => ({
        error: { code: 'FORBIDDEN', message: 'Denied by server' },
      }),
    });
    globalThis.fetch = fetchSpy;

    await expect(apiRequest('/admin/overview', { token: 'jwt-123' })).rejects.toThrow(
      'Denied by server'
    );
    expect(fetchSpy).toHaveBeenCalledWith(
      'http://localhost:5000/api/v1/admin/overview',
      expect.objectContaining({
        headers: expect.objectContaining({
          Authorization: 'Bearer jwt-123',
        }),
      })
    );

    delete globalThis.fetch;
  });
});
