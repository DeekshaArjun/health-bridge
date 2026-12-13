import { useCallback, useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import EmptyState from '../../components/EmptyState';
import ErrorState from '../../components/ErrorState';
import LoadingSkeleton from '../../components/LoadingSkeleton';
import PageHeader from '../../components/PageHeader';
import { useAuth } from '../../hooks/useAuth';
import { useLanguage } from '../../hooks/useLanguage';
import { fetchReferrals } from '../../lib/apiClient';
import { formatVerificationDate } from '../../lib/localize';
import { getCurrentAccessToken } from '../../lib/supabase';

export default function ProviderDashboard() {
  const { profile } = useAuth();
  const { t } = useLanguage();
  const [state, setState] = useState({ loading: true, referrals: [], error: null });

  const loadReferrals = useCallback(async () => {
    setState({ loading: true, referrals: [], error: null });
    try {
      const token = await getCurrentAccessToken();
      const res = await fetchReferrals(token, { limit: 25 });
      setState({ loading: false, referrals: res.data || [], error: null });
    } catch (err) {
      setState({
        loading: false,
        referrals: [],
        error: err.message || t.portals.providerErrorTitle,
      });
    }
  }, [t.portals.providerErrorTitle]);

  useEffect(() => {
    loadReferrals();
  }, [loadReferrals]);

  return (
    <div className="space-y-6">
      <PageHeader
        title={t.portals.providerTitle}
        subtitle={`${t.portals.providerSubtitle} ${profile?.displayName || 'Provider'} (${
          profile?.providerId || t.portals.providerUnlinked
        })`}
      />

      {state.loading && <LoadingSkeleton count={2} />}
      {!state.loading && state.error && (
        <ErrorState
          title={t.portals.providerErrorTitle}
          message={state.error}
          onRetry={loadReferrals}
          retryLabel={t.common.retry}
        />
      )}
      {!state.loading && !state.error && state.referrals.length === 0 && (
        <EmptyState
          title={t.portals.providerEmptyTitle}
          body={t.portals.providerEmptyBody}
        />
      )}
      {!state.loading && !state.error && state.referrals.length > 0 && (
        <div className="space-y-3">
          {state.referrals.map((ref) => (
            <div
              key={ref.id}
              className="flex flex-wrap items-center justify-between gap-3 rounded-lg border border-borderline bg-surface p-4 text-sm"
            >
              <div className="space-y-1">
                <div className="flex items-center gap-2">
                  <span className="font-semibold uppercase text-primary">
                    {t.categories[ref.category] || ref.category}
                  </span>
                  <span className="rounded border border-borderline bg-page px-2 py-0.5 text-xs font-semibold text-ink">
                    {ref.status}
                  </span>
                </div>
                <p className="text-xs text-muted">
                  {t.portals.providerSharedDetails}: {JSON.stringify(ref.sharedSummary || {})}
                </p>
                <p className="text-xs text-muted">
                  {t.portals.providerCreated}: {formatVerificationDate(ref.createdAt)}
                </p>
              </div>
              <Link
                to={`/referrals/${encodeURIComponent(ref.id)}`}
                className="rounded-md bg-primary px-3 py-1.5 text-xs font-semibold text-white"
              >
                {t.portals.providerOpenReferral} →
              </Link>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
