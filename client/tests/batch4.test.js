import React from 'react';
import { renderToStaticMarkup } from 'react-dom/server';
import { StaticRouter } from 'react-router-dom/server';
import { describe, expect, it, vi } from 'vitest';

const mockAuthState = {
  isAuthenticated: true,
  role: 'admin',
  authLoading: false,
  profile: {
    uid: 'admin-1',
    displayName: 'Admin User',
    role: 'admin',
    district: 'Mysuru',
    locality: 'Nazarbad',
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

import AssistantExplainBox from '../src/components/AssistantExplainBox';
import BenefitFeedbackBox from '../src/components/BenefitFeedbackBox';
import AdminDashboard from '../src/features/roles/AdminDashboard';
import AdminProviderForm from '../src/features/roles/AdminProviderForm';
import AdminSchemeForm from '../src/features/roles/AdminSchemeForm';
import { LanguageProvider } from '../src/hooks/useLanguage';
import {
  createAdminProvider,
  createAdminScheme,
  explainWithAssistant,
  fetchAdminAuditLogs,
  fetchAdminOverview,
  fetchAdminProviders,
  fetchAdminReferrals,
  fetchAdminSchemes,
  fetchFeedback,
  submitFeedback,
  updateAdminProvider,
  updateAdminScheme,
} from '../src/lib/apiClient';
import en from '../src/locales/en';
import kn from '../src/locales/kn';

function renderWithProviders(element, location = '/admin', initialLanguage = 'en') {
  return renderToStaticMarkup(
    React.createElement(
      StaticRouter,
      { location },
      React.createElement(LanguageProvider, { initialLanguage }, element)
    )
  );
}

describe('Batch 4 Admin Dashboard, Bounded AI Assistant, and localization', () => {
  it('renders AdminDashboard tabs in English and Kannada', () => {
    mockAuthState.isAuthenticated = true;
    mockAuthState.role = 'admin';

    const enHtml = renderWithProviders(React.createElement(AdminDashboard), '/admin', 'en');
    expect(enHtml).toContain(en.admin.title);
    expect(enHtml).toContain(en.admin.profileCardTitle);
    expect(enHtml).toContain('Admin User');
    expect(enHtml).toContain(en.admin.overviewTab);
    expect(enHtml).toContain(en.admin.schemesTab);
    expect(enHtml).toContain(en.admin.providersTab);
    expect(enHtml).toContain(en.admin.referralsTab);
    expect(enHtml).toContain(en.admin.auditTab);

    const knHtml = renderWithProviders(React.createElement(AdminDashboard), '/admin', 'kn');
    expect(knHtml).toContain(kn.admin.title);
    expect(knHtml).toContain(kn.admin.profileCardTitle);
    expect(knHtml).toContain(kn.admin.schemesTab);
    expect(knHtml).toContain(kn.admin.providersTab);
  });

  it('renders AdminSchemeForm and AdminProviderForm with demo verification safeguard notice', () => {
    const schemeFormHtml = renderWithProviders(
      React.createElement(AdminSchemeForm, {
        initial: null,
        saving: false,
        error: null,
        onSave: () => {},
        onCancel: () => {},
      })
    );
    expect(schemeFormHtml).toContain(en.admin.addScheme);
    expect(schemeFormHtml).toContain(en.admin.demoWarning);
    expect(schemeFormHtml).toContain(en.admin.authoritativeTextLabel);

    const providerFormHtml = renderWithProviders(
      React.createElement(AdminProviderForm, {
        initial: null,
        localities: ['Saraswathipuram', 'Nazarbad'],
        saving: false,
        error: null,
        onSave: () => {},
        onCancel: () => {},
      })
    );
    expect(providerFormHtml).toContain(en.admin.addProvider);
    expect(providerFormHtml).toContain(en.admin.verificationSourceLabel);
    expect(providerFormHtml).toContain('Saraswathipuram');
  });

  it('renders AssistantExplainBox for both authenticated and anonymous visitors', () => {
    mockAuthState.isAuthenticated = false;
    const anonHtml = renderWithProviders(
      React.createElement(AssistantExplainBox, { contextIds: ['scheme-1'] })
    );
    expect(anonHtml).toContain(en.assistant.title);
    expect(anonHtml).toContain(en.assistant.signInNotice);
    expect(anonHtml).toContain(en.assistant.signInLink);

    mockAuthState.isAuthenticated = true;
    const authedHtml = renderWithProviders(
      React.createElement(AssistantExplainBox, { contextIds: ['scheme-1'] })
    );
    expect(authedHtml).toContain(en.assistant.askButton);
    expect(authedHtml).toContain(en.assistant.questionPlaceholder);

    const feedbackHtml = renderWithProviders(
      React.createElement(BenefitFeedbackBox, { targetType: 'scheme', targetId: 'scheme-1' })
    );
    expect(feedbackHtml).toContain('Confirm Benefit Received');
    expect(feedbackHtml).toContain(en.feedback.receivedOption);
    expect(feedbackHtml).toContain(en.feedback.outcomeLabel);
  });

  it('keeps English and Kannada admin/assistant translation keys aligned', () => {
    expect(Object.keys(en.admin).sort()).toEqual(Object.keys(kn.admin).sort());
    expect(Object.keys(en.assistant).sort()).toEqual(Object.keys(kn.assistant).sort());
    expect(Object.keys(en.categories).sort()).toEqual(Object.keys(kn.categories).sort());
  });

  it('calls admin and assistant API endpoints with expected paths and headers', async () => {
    const fetchSpy = vi.fn().mockResolvedValue({
      ok: true,
      json: async () => ({ data: {} }),
    });
    vi.stubGlobal('fetch', fetchSpy);

    try {
      await fetchAdminOverview('admin-jwt');
      await fetchAdminSchemes('admin-jwt', { category: 'food' });
      await createAdminScheme('admin-jwt', { name: { en: 'S' } });
      await updateAdminScheme('admin-jwt', 'scheme-1', { active: false });
      await fetchAdminProviders('admin-jwt', { locality: 'Nazarbad' });
      await createAdminProvider('admin-jwt', { name: { en: 'P' } });
      await updateAdminProvider('admin-jwt', 'prov-1', { verificationStatus: 'verified' });
      await fetchAdminReferrals('admin-jwt', { status: 'SENT' });
      await fetchAdminAuditLogs('admin-jwt', { limit: 20 });
      await explainWithAssistant('user-jwt', {
        language: 'en',
        question: 'Documents?',
        contextIds: ['scheme-1'],
      });
      await fetchFeedback('user-jwt', { targetType: 'scheme' });
      await submitFeedback('user-jwt', {
        targetType: 'scheme',
        targetId: 'scheme-1',
        outcomeStatus: 'received',
        rating: 5,
      });

      expect(fetchSpy).toHaveBeenCalledTimes(12);
      expect(fetchSpy.mock.calls[0][0]).toContain('/admin/overview');
      expect(fetchSpy.mock.calls[1][0]).toContain('/admin/schemes?category=food');
      expect(fetchSpy.mock.calls[3][1].method).toBe('PATCH');
      expect(fetchSpy.mock.calls[4][0]).toContain('/admin/providers?locality=Nazarbad');
      expect(fetchSpy.mock.calls[8][0]).toContain('/admin/audit-logs?limit=20');
      expect(fetchSpy.mock.calls[9][0]).toContain('/assistant/explain');
      expect(fetchSpy.mock.calls[9][1].method).toBe('POST');
      expect(fetchSpy.mock.calls[10][0]).toContain('/feedback?targetType=scheme');
      expect(fetchSpy.mock.calls[11][0]).toContain('/feedback');
      expect(fetchSpy.mock.calls[11][1].method).toBe('POST');
    } finally {
      vi.unstubAllGlobals();
    }
  });
});
