import { useCallback, useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import EmptyState from '../../components/EmptyState';
import ErrorState from '../../components/ErrorState';
import LoadingSkeleton from '../../components/LoadingSkeleton';
import PageHeader from '../../components/PageHeader';
import { useAuth } from '../../hooks/useAuth';
import { useLanguage } from '../../hooks/useLanguage';
import { fetchFeedback, fetchNeeds, fetchReferrals } from '../../lib/apiClient';
import { getCurrentAccessToken } from '../../lib/supabase';
import { formatVerificationDate } from '../../lib/localize';

export default function CitizenDashboard() {
  const { profile } = useAuth();
  const { t } = useLanguage();
  const [state, setState] = useState({
    loading: true,
    needs: [],
    referrals: [],
    feedbackItems: [],
    error: null,
  });

  const loadDashboard = useCallback(async () => {
    setState({ loading: true, needs: [], referrals: [], feedbackItems: [], error: null });
    try {
      const token = await getCurrentAccessToken();
      const [needsRes, referralsRes, feedbackRes] = await Promise.all([
        fetchNeeds(token, { limit: 10 }),
        fetchReferrals(token, { limit: 10 }),
        fetchFeedback(token, { limit: 10 }),
      ]);
      setState({
        loading: false,
        needs: needsRes.data || [],
        referrals: referralsRes.data || [],
        feedbackItems: feedbackRes.data || [],
        error: null,
      });
    } catch (err) {
      setState({
        loading: false,
        needs: [],
        referrals: [],
        feedbackItems: [],
        error: err.message || 'Unable to load dashboard data.',
      });
    }
  }, []);

  useEffect(() => {
    loadDashboard();
  }, [loadDashboard]);

  return (
    <div className="space-y-6">
      <PageHeader
        title={`${t.dashboard.welcome}, ${profile?.displayName || 'Citizen'}`}
        subtitle={t.dashboard.citizenSubtitle}
        action={
          <div className="flex flex-wrap gap-2">
            <Link
              to="/assess"
              className="rounded-md bg-primary px-4 py-2 text-sm font-semibold text-white hover:bg-primary-dark"
            >
              {t.dashboard.startAssessmentCta}
            </Link>
            <Link
              to="/consents"
              className="rounded-md border border-borderline bg-surface px-3 py-2 text-sm font-medium text-ink hover:bg-page"
            >
              {t.dashboard.manageConsentsCta}
            </Link>
          </div>
        }
      />

      <section aria-labelledby="help-categories-heading" className="space-y-3">
        <h2 id="help-categories-heading" className="text-lg font-semibold text-ink">
          {t.dashboard.whatHelpTitle}
        </h2>
        <div className="grid gap-4 sm:grid-cols-2">
          <div className="rounded-lg border border-borderline bg-surface p-5">
            <h3 className="text-base font-semibold text-primary">{t.common.food}</h3>
            <p className="mt-1 text-sm text-muted">{t.dashboard.foodDesc}</p>
            <div className="mt-4 flex flex-wrap gap-3 text-sm font-semibold">
              <Link to="/assess?category=food" className="text-primary hover:underline">
                {t.dashboard.startAssessmentCta}
              </Link>
              <Link to="/providers?category=food" className="text-secondary hover:underline">
                {t.landing.browseProvidersCta}
              </Link>
            </div>
          </div>

          <div className="rounded-lg border border-borderline bg-surface p-5">
            <h3 className="text-base font-semibold text-primary">{t.common.medicine}</h3>
            <p className="mt-1 text-sm text-muted">{t.dashboard.medicineDesc}</p>
            <div className="mt-4 flex flex-wrap gap-3 text-sm font-semibold">
              <Link to="/assess?category=medicine" className="text-primary hover:underline">
                {t.dashboard.startAssessmentCta}
              </Link>
              <Link to="/providers?category=medicine" className="text-secondary hover:underline">
                {t.landing.browseProvidersCta}
              </Link>
            </div>
          </div>
        </div>
      </section>

      {state.loading && <LoadingSkeleton count={2} />}

      {!state.loading && state.error && (
        <ErrorState
          title="Unable to load citizen summary"
          message={state.error}
          onRetry={loadDashboard}
          retryLabel={t.common.retry}
        />
      )}

      {!state.loading && !state.error && (
        <div className="grid gap-6 md:grid-cols-2">
          <section className="space-y-3">
            <h2 className="text-lg font-semibold text-ink">{t.dashboard.recentNeedsTitle}</h2>
            {state.needs.length === 0 ? (
              <EmptyState title={t.dashboard.recentNeedsTitle} body={t.dashboard.noNeeds} />
            ) : (
              <ul className="space-y-2">
                {state.needs.map((need) => (
                  <li
                    key={need.id}
                    className="flex items-center justify-between gap-2 rounded-lg border border-borderline bg-surface p-4 text-sm"
                  >
                    <div>
                      <span className="font-semibold uppercase text-primary">{need.category}</span>
                      <span className="ml-2 text-muted">{need.locality || need.district}</span>
                      <p className="text-xs text-muted">
                        {formatVerificationDate(need.createdAt)} · {need.status}
                      </p>
                    </div>
                    <Link
                      to={`/needs/${encodeURIComponent(need.id)}`}
                      className="text-xs font-semibold text-primary hover:underline"
                    >
                      {t.dashboard.viewAssessment} →
                    </Link>
                  </li>
                ))}
              </ul>
            )}
          </section>

          <section className="space-y-3">
            <h2 className="text-lg font-semibold text-ink">{t.dashboard.recentReferralsTitle}</h2>
            {state.referrals.length === 0 ? (
              <EmptyState title={t.dashboard.recentReferralsTitle} body={t.dashboard.noReferrals} />
            ) : (
              <ul className="space-y-2">
                {state.referrals.map((ref) => (
                  <li
                    key={ref.id}
                    className="flex items-center justify-between gap-2 rounded-lg border border-borderline bg-surface p-4 text-sm"
                  >
                    <div>
                      <span className="font-semibold uppercase text-ink">{ref.category}</span>
                      <span className="ml-2 rounded border border-borderline bg-page px-2 py-0.5 text-xs font-medium text-primary">
                        {ref.status}
                      </span>
                      <p className="text-xs text-muted">{formatVerificationDate(ref.createdAt)}</p>
                      {ref.status === 'DECLINED' && ref.rejectionReason && (
                        <p className="mt-1 rounded border border-danger/30 bg-danger/10 px-2 py-1 text-xs text-danger">
                          {t.referrals.rejectionReasonTitle}: {ref.rejectionReason}
                        </p>
                      )}
                    </div>
                    <Link
                      to={`/referrals/${encodeURIComponent(ref.id)}`}
                      className="text-xs font-semibold text-primary hover:underline"
                    >
                      {t.dashboard.viewReferral} →
                    </Link>
                  </li>
                ))}
              </ul>
            )}
          </section>

          <section className="space-y-3 md:col-span-2">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <h2 className="text-lg font-semibold text-ink">{t.feedback.dashboardTitle}</h2>
              <div className="flex flex-wrap gap-3 text-xs font-semibold">
                <Link to="/schemes" className="text-primary hover:underline">
                  {t.landing.browseSchemesCta}
                </Link>
                <Link to="/providers" className="text-secondary hover:underline">
                  {t.landing.browseProvidersCta}
                </Link>
              </div>
            </div>
            {state.feedbackItems.length === 0 ? (
              <EmptyState title={t.feedback.dashboardTitle} body={t.feedback.emptyDashboard} />
            ) : (
              <ul className="space-y-2">
                {state.feedbackItems.map((item) => {
                  const statusLabel =
                    item.outcomeStatus === 'received'
                      ? t.feedback.receivedOption
                      : item.outcomeStatus === 'applied_pending'
                        ? t.feedback.appliedPendingOption
                        : t.feedback.facingIssueOption;
                  return (
                    <li
                      key={item.id}
                      className="flex flex-wrap items-center justify-between gap-2 rounded-lg border border-borderline bg-surface p-4 text-sm"
                    >
                      <div className="space-y-0.5">
                        <p className="font-semibold text-ink">
                          <span className="mr-2 rounded border border-borderline bg-page px-2 py-0.5 text-xs uppercase text-primary">
                            {item.targetType === 'scheme'
                              ? t.feedback.typeScheme
                              : t.feedback.typeProvider}
                          </span>
                          {item.targetName}
                        </p>
                        {item.comment && <p className="text-xs text-muted">{item.comment}</p>}
                        <p className="text-xs text-muted">
                          {formatVerificationDate(item.createdAt)}
                          {item.rating ? ` · ${item.rating}/5` : ''}
                        </p>
                      </div>
                      <span className="rounded-full border border-borderline bg-page px-2.5 py-0.5 text-xs font-semibold text-ink">
                        {statusLabel}
                      </span>
                    </li>
                  );
                })}
              </ul>
            )}
          </section>
        </div>
      )}

      <p className="rounded-md border border-borderline bg-surface p-4 text-xs text-muted">
        {t.dashboard.privacyNote}
      </p>
    </div>
  );
}
