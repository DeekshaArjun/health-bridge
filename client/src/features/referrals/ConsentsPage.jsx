import { useCallback, useEffect, useState } from 'react';
import EmptyState from '../../components/EmptyState';
import ErrorState from '../../components/ErrorState';
import LoadingSkeleton from '../../components/LoadingSkeleton';
import PageHeader from '../../components/PageHeader';
import { useLanguage } from '../../hooks/useLanguage';
import { fetchConsents, withdrawConsent } from '../../lib/apiClient';
import { getCurrentAccessToken } from '../../lib/supabase';
import { formatVerificationDate } from '../../lib/localize';

export default function ConsentsPage() {
  const { t } = useLanguage();
  const [state, setState] = useState({ loading: true, items: [], error: null });

  const loadConsents = useCallback(async () => {
    setState({ loading: true, items: [], error: null });
    try {
      const token = await getCurrentAccessToken();
      const res = await fetchConsents(token);
      setState({ loading: false, items: res.data || [], error: null });
    } catch (err) {
      setState({
        loading: false,
        items: [],
        error: err.message || 'Unable to load consents.',
      });
    }
  }, []);

  useEffect(() => {
    loadConsents();
  }, [loadConsents]);

  async function handleWithdraw(consentId) {
    try {
      const token = await getCurrentAccessToken();
      await withdrawConsent(token, consentId);
      await loadConsents();
    } catch (err) {
      setState((prev) => ({ ...prev, error: err.message || 'Unable to withdraw consent.' }));
    }
  }

  return (
    <div className="space-y-6">
      <PageHeader title={t.referrals.consentsTitle} subtitle={t.referrals.consentsSubtitle} />

      <p className="rounded border border-borderline bg-surface p-3 text-xs text-muted">
        {t.referrals.withdrawalNote}
      </p>

      {state.loading && <LoadingSkeleton count={2} />}
      {!state.loading && state.error && (
        <ErrorState
          title={t.referrals.consentsTitle}
          message={state.error}
          onRetry={loadConsents}
          retryLabel={t.common.retry}
        />
      )}
      {!state.loading && !state.error && state.items.length === 0 && (
        <EmptyState title={t.referrals.consentsTitle} body={t.referrals.noConsents} />
      )}
      {!state.loading && !state.error && state.items.length > 0 && (
        <div className="space-y-3">
          {state.items.map((consent) => (
            <div
              key={consent.id}
              className="flex flex-wrap items-center justify-between gap-3 rounded-lg border border-borderline bg-surface p-4 text-sm"
            >
              <div className="space-y-1">
                <p className="font-semibold text-ink">{consent.purpose}</p>
                <p className="text-xs text-muted">
                  Provider ID: {consent.providerId} · Fields:{' '}
                  {(consent.sharedFields || []).join(', ')}
                </p>
                <p className="text-xs text-muted">
                  {consent.status === 'withdrawn'
                    ? `${t.referrals.withdrawnLabel}: ${formatVerificationDate(consent.withdrawnAt)}`
                    : `${t.referrals.grantedLabel}: ${formatVerificationDate(consent.grantedAt)}`}
                </p>
              </div>
              {consent.status === 'granted' && (
                <button
                  type="button"
                  onClick={() => handleWithdraw(consent.id)}
                  className="rounded-md border border-danger px-3 py-1.5 text-xs font-semibold text-danger"
                >
                  {t.referrals.withdrawBtn}
                </button>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
