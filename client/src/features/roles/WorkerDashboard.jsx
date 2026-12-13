import { useCallback, useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import EmptyState from '../../components/EmptyState';
import ErrorState from '../../components/ErrorState';
import LoadingSkeleton from '../../components/LoadingSkeleton';
import PageHeader from '../../components/PageHeader';
import { useAuth } from '../../hooks/useAuth';
import { useLanguage } from '../../hooks/useLanguage';
import { fetchNeeds, fetchReferrals } from '../../lib/apiClient';
import { formatVerificationDate } from '../../lib/localize';
import { getCurrentAccessToken } from '../../lib/supabase';

export default function WorkerDashboard() {
  const { profile } = useAuth();
  const { t } = useLanguage();
  const [state, setState] = useState({
    loading: true,
    needs: [],
    referrals: [],
    error: null,
  });

  const loadAssigned = useCallback(async () => {
    setState({ loading: true, needs: [], referrals: [], error: null });
    try {
      const token = await getCurrentAccessToken();
      const [needsRes, refsRes] = await Promise.all([
        fetchNeeds(token, { limit: 20 }),
        fetchReferrals(token, { limit: 20 }),
      ]);
      setState({
        loading: false,
        needs: needsRes.data || [],
        referrals: refsRes.data || [],
        error: null,
      });
    } catch (err) {
      setState({
        loading: false,
        needs: [],
        referrals: [],
        error: err.message || t.portals.workerErrorTitle,
      });
    }
  }, [t.portals.workerErrorTitle]);

  useEffect(() => {
    loadAssigned();
  }, [loadAssigned]);

  return (
    <div className="space-y-6">
      <PageHeader
        title={t.portals.workerTitle}
        subtitle={`${t.portals.workerSubtitle} ${profile?.displayName || 'Health Worker'}`}
        action={
          <Link
            to="/assess"
            className="rounded-md bg-primary px-4 py-2 text-sm font-semibold text-white hover:bg-primary-dark"
          >
            {t.portals.workerAssistBtn}
          </Link>
        }
      />

      {state.loading && <LoadingSkeleton count={2} />}
      {!state.loading && state.error && (
        <ErrorState
          title={t.portals.workerErrorTitle}
          message={state.error}
          onRetry={loadAssigned}
          retryLabel={t.common.retry}
        />
      )}

      {!state.loading && !state.error && (
        <div className="grid gap-6 md:grid-cols-2">
          <section className="space-y-3">
            <h2 className="text-lg font-semibold text-ink">{t.portals.workerNeedsTitle}</h2>
            {state.needs.length === 0 ? (
              <EmptyState
                title={t.portals.workerNoNeedsTitle}
                body={t.portals.workerNoNeedsBody}
              />
            ) : (
              <ul className="space-y-2">
                {state.needs.map((n) => (
                  <li
                    key={n.id}
                    className="flex items-center justify-between gap-2 rounded-lg border border-borderline bg-surface p-4 text-sm"
                  >
                    <div>
                      <span className="font-semibold uppercase text-primary">
                        {t.categories[n.category] || n.category}
                      </span>
                      <span className="ml-2 text-muted">{n.locality || n.district}</span>
                      <p className="text-xs text-muted">{formatVerificationDate(n.createdAt)}</p>
                    </div>
                    <Link
                      to={`/needs/${encodeURIComponent(n.id)}`}
                      className="text-xs font-semibold text-primary hover:underline"
                    >
                      {t.portals.workerViewMatches} →
                    </Link>
                  </li>
                ))}
              </ul>
            )}
          </section>

          <section className="space-y-3">
            <h2 className="text-lg font-semibold text-ink">{t.portals.workerReferralsTitle}</h2>
            {state.referrals.length === 0 ? (
              <EmptyState
                title={t.portals.workerNoReferralsTitle}
                body={t.portals.workerNoReferralsBody}
              />
            ) : (
              <ul className="space-y-2">
                {state.referrals.map((r) => (
                  <li
                    key={r.id}
                    className="flex items-center justify-between gap-2 rounded-lg border border-borderline bg-surface p-4 text-sm"
                  >
                    <div>
                      <span className="font-semibold uppercase text-ink">
                        {t.categories[r.category] || r.category}
                      </span>
                      <span className="ml-2 rounded border border-borderline bg-page px-2 py-0.5 text-xs font-semibold text-primary">
                        {r.status}
                      </span>
                    </div>
                    <Link
                      to={`/referrals/${encodeURIComponent(r.id)}`}
                      className="text-xs font-semibold text-primary hover:underline"
                    >
                      {t.portals.workerFollowUp} →
                    </Link>
                  </li>
                ))}
              </ul>
            )}
          </section>
        </div>
      )}
    </div>
  );
}
