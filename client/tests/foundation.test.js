import React from 'react';
import { renderToStaticMarkup } from 'react-dom/server';
import { StaticRouter } from 'react-router-dom/server';
import { describe, expect, it } from 'vitest';
import VerificationBadge from '../src/components/VerificationBadge';
import { getHomeRouteForRole } from '../src/hooks/useAuth';
import { LanguageProvider } from '../src/hooks/useLanguage';
import { getApiBaseUrl } from '../src/lib/apiClient';
import { formatVerificationDate, pickLocalized } from '../src/lib/localize';
import en from '../src/locales/en';
import kn from '../src/locales/kn';

function collectKeys(obj, prefix = '') {
  return Object.entries(obj).flatMap(([key, value]) => {
    const path = prefix ? `${prefix}.${key}` : key;
    if (value && typeof value === 'object' && !Array.isArray(value)) {
      return collectKeys(value, path);
    }
    return [path];
  });
}

describe('Phase 2-4 frontend verification', () => {
  it('keeps English and Kannada locale keys aligned', () => {
    expect(collectKeys(kn).sort()).toEqual(collectKeys(en).sort());
  });

  it('defaults API base URL to local Flask v1 endpoint', () => {
    expect(getApiBaseUrl()).toBe('http://localhost:5000/api/v1');
  });

  it('resolves bilingual fields and ISO dates cleanly', () => {
    const label = { en: 'Food Assistance', kn: 'ಆಹಾರ ಸಹಾಯ' };
    expect(pickLocalized(label, 'en')).toBe('Food Assistance');
    expect(pickLocalized(label, 'kn')).toBe('ಆಹಾರ ಸಹಾಯ');
    expect(formatVerificationDate('2026-12-01T00:00:00Z')).toBe('2026-12-01');
  });

  it('maps each role to its protected home route', () => {
    expect(getHomeRouteForRole('citizen')).toBe('/dashboard');
    expect(getHomeRouteForRole('provider')).toBe('/provider');
    expect(getHomeRouteForRole('health_worker')).toBe('/worker');
    expect(getHomeRouteForRole('admin')).toBe('/admin');
  });

  it('never renders demo or unverified schemes as officially verified', () => {
    const demoHtml = renderToStaticMarkup(
      React.createElement(
        StaticRouter,
        { location: '/' },
        React.createElement(
          LanguageProvider,
          null,
          React.createElement(VerificationBadge, {
            type: 'scheme',
            record: { verificationStatus: 'verified', isDemo: true },
          })
        )
      )
    );
    expect(demoHtml).toContain(en.badges.schemeDemo);
    expect(demoHtml).not.toContain(en.badges.schemeVerified);

    const verifiedHtml = renderToStaticMarkup(
      React.createElement(
        StaticRouter,
        { location: '/' },
        React.createElement(
          LanguageProvider,
          null,
          React.createElement(VerificationBadge, {
            type: 'scheme',
            record: { verificationStatus: 'verified', isDemo: false },
          })
        )
      )
    );
    expect(verifiedHtml).toContain(en.badges.schemeVerified);
  });
});
