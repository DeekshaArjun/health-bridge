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

import ProviderMap from '../src/components/ProviderMap';
import ProvidersPage from '../src/features/providers/ProvidersPage';
import ReferralConsentPage from '../src/features/referrals/ReferralConsentPage';
import ProviderDashboard from '../src/features/roles/ProviderDashboard';
import WorkerDashboard from '../src/features/roles/WorkerDashboard';
import NeedsAssessmentPage from '../src/features/screening/NeedsAssessmentPage';
import { LanguageProvider } from '../src/hooks/useLanguage';
import {
  acceptReferral,
  confirmReferralReceived,
  createNeed,
  createReferral,
  matchSchemes,
} from '../src/lib/apiClient';
import en from '../src/locales/en';

function renderWithProviders(element, location = '/') {
  return renderToStaticMarkup(
    React.createElement(
      StaticRouter,
      { location },
      React.createElement(LanguageProvider, null, element)
    )
  );
}

describe('Batch 3 screening, matching, map, consent, and referrals UI', () => {
  it('renders citizen and worker needs assessment form without sensitive medical fields', () => {
    mockAuthState.role = 'citizen';
    const citizenHtml = renderWithProviders(React.createElement(NeedsAssessmentPage), '/assess');
    expect(citizenHtml).toContain(en.screening.title);
    expect(citizenHtml).toContain(en.screening.privacyReminder);
    expect(citizenHtml).toContain(en.screening.guidedModeBtn);
    expect(citizenHtml).toContain(en.screening.voiceBtn);
    expect(citizenHtml).not.toContain(en.screening.citizenIdLabel);

    mockAuthState.role = 'health_worker';
    const workerHtml = renderWithProviders(React.createElement(NeedsAssessmentPage), '/assess');
    expect(workerHtml).toContain(en.screening.citizenIdLabel);
  });

  it('renders ProvidersPage search, map toggle, and ProviderMap safely', () => {
    mockAuthState.role = 'citizen';
    const providersHtml = renderWithProviders(
      React.createElement(ProvidersPage),
      '/providers?category=food'
    );
    expect(providersHtml).toContain(en.providers.filterCategory);
    expect(providersHtml).toContain(en.providers.filterLocality);
    expect(providersHtml).not.toContain(en.providers.searchLabel);
    expect(providersHtml).not.toContain(en.common.includeDemoToggle);
    expect(providersHtml).toContain(en.providers.viewMap);
    expect(providersHtml).toContain(en.providers.viewList);

    const mapHtml = renderWithProviders(
      React.createElement(ProviderMap, {
        providers: [
          {
            id: 'p1',
            name: { en: 'Demo Food' },
            district: 'Mysuru',
            locality: 'Saraswathipuram',
            latitude: 12.2995,
            longitude: 76.6345,
            isDemo: true,
            verificationStatus: 'pending',
          },
          {
            id: 'p2',
            name: { en: 'No Coords' },
            district: 'Mysuru',
            locality: 'Gokulam',
            latitude: null,
            longitude: null,
            isDemo: true,
            verificationStatus: 'pending',
          },
        ],
      })
    );
    expect(mapHtml).toContain('1 / 2');
  });

  it('renders provider and worker portals and referral API client headers cleanly', async () => {
    mockAuthState.role = 'provider';
    mockAuthState.profile = {
      displayName: 'Food Staff',
      role: 'provider',
      providerId: 'demo-provider-food-saraswathi',
    };
    const providerHtml = renderWithProviders(React.createElement(ProviderDashboard), '/provider');
    expect(providerHtml).toContain('Provider Portal');

    mockAuthState.role = 'health_worker';
    mockAuthState.profile = { displayName: 'Meena Worker', role: 'health_worker' };
    const workerHtml = renderWithProviders(React.createElement(WorkerDashboard), '/worker');
    expect(workerHtml).toContain('Health Worker Portal');

    const consentHtml = renderWithProviders(
      React.createElement(ReferralConsentPage),
      '/referrals/new?needId=n1&providerId=p1'
    );
    expect(consentHtml).toBeTruthy();

    const fetchSpy = vi.fn().mockResolvedValue({
      ok: true,
      status: 201,
      json: async () => ({ data: { id: 'ok' }, meta: { requestId: 'r1' } }),
    });
    globalThis.fetch = fetchSpy;

    await createNeed('tok', { category: 'food', district: 'Mysuru', answers: {} });
    await matchSchemes('tok', { needId: 'n1', includeDemo: true });
    await createReferral('tok', { needId: 'n1', providerId: 'p1', consentId: 'c1' }, 'idem-xyz');
    await acceptReferral('tok', 'ref-1');
    await confirmReferralReceived('tok', 'ref-1');

    expect(fetchSpy).toHaveBeenCalledWith(
      'http://localhost:5000/api/v1/referrals',
      expect.objectContaining({
        method: 'POST',
        headers: expect.objectContaining({
          'Idempotency-Key': 'idem-xyz',
          Authorization: 'Bearer tok',
        }),
      })
    );
    delete globalThis.fetch;
  });
});
