import { useCallback, useEffect, useState } from 'react';
import { Link, useNavigate, useParams } from 'react-router-dom';
import AssistantExplainBox from '../../components/AssistantExplainBox';
import EmptyState from '../../components/EmptyState';
import ErrorState from '../../components/ErrorState';
import LoadingSkeleton from '../../components/LoadingSkeleton';
import PageHeader from '../../components/PageHeader';
import ProviderMap from '../../components/ProviderMap';
import VerificationBadge from '../../components/VerificationBadge';
import { useLanguage } from '../../hooks/useLanguage';
import { fetchNeedById, fetchProviders, matchSchemes } from '../../lib/apiClient';
import { getCurrentAccessToken } from '../../lib/supabase';
import { formatVerificationDate, pickLocalized } from '../../lib/localize';

function MatchStatusPill({ status, t }) {
  if (status === 'POTENTIAL_MATCH') {
    return (
      <span className="inline-flex items-center gap-1 rounded-full border border-success/30 bg-success/10 px-2.5 py-0.5 text-xs font-semibold text-success">
        <span aria-hidden="true">✓</span> {t.matching.potentialMatch}
      </span>
    );
  }
  if (status === 'CRITERIA_NOT_MET') {
    return (
      <span className="inline-flex items-center gap-1 rounded-full border border-danger/30 bg-danger/10 px-2.5 py-0.5 text-xs font-semibold text-danger">
        <span aria-hidden="true">×</span> {t.matching.criteriaNotMet}
      </span>
    );
  }
  if (status === 'INSUFFICIENT_INFORMATION') {
    return (
      <span className="inline-flex items-center gap-1 rounded-full border border-warning/30 bg-warning/10 px-2.5 py-0.5 text-xs font-semibold text-warning">
        <span aria-hidden="true">?</span> {t.matching.insufficientInfo}
      </span>
    );
  }
  return (
    <span className="inline-flex items-center gap-1 rounded-full border border-warning/30 bg-warning/10 px-2.5 py-0.5 text-xs font-semibold text-warning">
      <span aria-hidden="true">!</span> {t.matching.needsReview}
    </span>
  );
}

export default function NeedDetailPage() {
  const { needId } = useParams();
  const navigate = useNavigate();
  const { t, language } = useLanguage();
  const [state, setState] = useState({
    loading: true,
    need: null,
    results: [],
    nearbyProviders: [],
    error: null,
  });

  const loadData = useCallback(async () => {
    setState({ loading: true, need: null, results: [], nearbyProviders: [], error: null });
    try {
      const token = await getCurrentAccessToken();
      const [needRes, matchRes] = await Promise.all([
        fetchNeedById(token, needId),
        matchSchemes(token, { needId, includeDemo: false }),
      ]);
      const needData = needRes.data;
      const providersRes = await fetchProviders({
        category: needData.category,
        district: 'Mysuru',
        refLocality: needData.locality || undefined,
        includeDemo: false,
        limit: 8,
      }).catch(() => ({ data: [] }));
      setState({
        loading: false,
        need: needData,
        results: matchRes.data?.results || [],
        nearbyProviders: providersRes?.data || [],
        error: null,
      });
    } catch (err) {
      setState({
        loading: false,
        need: null,
        results: [],
        nearbyProviders: [],
        error: err.message || 'Unable to load assessment and scheme matches.',
      });
    }
  }, [needId]);

  useEffect(() => {
    loadData();
  }, [loadData]);

  if (state.loading) return <LoadingSkeleton count={3} />;
  if (state.error) {
    return (
      <ErrorState
        title="Unable to load scheme guidance"
        message={state.error}
        onRetry={loadData}
        retryLabel={t.common.retry}
      />
    );
  }

  const need = state.need;
  const providerQuery = `?category=${encodeURIComponent(need.category)}&refLocality=${encodeURIComponent(
    need.locality || ''
  )}&needId=${encodeURIComponent(need.id)}`;

  return (
    <div className="space-y-6">
      <PageHeader
        title={t.matching.title}
        subtitle={t.matching.subtitle}
        action={
          <Link
            to={`/providers${providerQuery}`}
            className="rounded-md bg-primary px-4 py-2 text-sm font-semibold text-white hover:bg-primary-dark"
          >
            {t.matching.findProvidersCta}
          </Link>
        }
      />

      <div className="rounded-md border border-primary/20 bg-surface p-4 text-sm text-ink">
        {t.matching.disclaimerBanner}
      </div>

      <div className="rounded-lg border border-borderline bg-surface p-4 text-sm">
        <span className="font-semibold text-ink">
          {need.category === 'food' ? t.common.food : t.common.medicine}
        </span>
        <span className="ml-2 text-muted">
          · {need.locality || need.district} · Priority: {need.priority || 'normal'}
        </span>
      </div>

      {state.results.length === 0 ? (
        <EmptyState title={t.matching.title} body={t.matching.noSchemesReturned} />
      ) : (
        <div className="space-y-4">
          {state.results.map((item) => (
            <article
              key={item.schemeId}
              className="space-y-3 rounded-lg border border-borderline bg-surface p-5 shadow-sm"
            >
              <div className="flex flex-wrap items-center justify-between gap-2">
                <MatchStatusPill status={item.matchStatus} t={t} />
                <VerificationBadge
                  type="scheme"
                  record={{
                    verificationStatus: item.verificationStatus,
                    isDemo: item.isDemo,
                  }}
                />
              </div>

              <div>
                <h2 className="text-lg font-semibold text-ink">
                  {pickLocalized(item.name, language)}
                </h2>
                <p className="text-xs text-muted">
                  {pickLocalized(item.department, language)}
                </p>
              </div>

              {item.matchedCriteria?.length > 0 && (
                <div className="text-sm">
                  <p className="font-semibold text-success">{t.matching.matchedReasons}:</p>
                  <ul className="list-disc pl-5 text-muted">
                    {item.matchedCriteria.map((c, idx) => (
                      <li key={idx}>{pickLocalized(c.label, language)}</li>
                    ))}
                  </ul>
                </div>
              )}

              {item.unmetCriteria?.length > 0 && (
                <div className="text-sm">
                  <p className="font-semibold text-danger">{t.matching.unmetReasons}:</p>
                  <ul className="list-disc pl-5 text-muted">
                    {item.unmetCriteria.map((c, idx) => (
                      <li key={idx}>{pickLocalized(c.label, language)}</li>
                    ))}
                  </ul>
                </div>
              )}

              {item.unknownCriteria?.length > 0 && (
                <div className="text-sm">
                  <p className="font-semibold text-warning">{t.matching.unknownReasons}:</p>
                  <ul className="list-disc pl-5 text-muted">
                    {item.unknownCriteria.map((c, idx) => (
                      <li key={idx}>{pickLocalized(c.label, language)}</li>
                    ))}
                  </ul>
                </div>
              )}

              <div className="flex flex-wrap items-center justify-between gap-3 border-t border-borderline pt-3 text-xs text-muted">
                <span>
                  {t.schemes.officialSource}: {item.sourceTitle} · {t.schemes.lastVerified}:{' '}
                  {formatVerificationDate(item.lastVerifiedAt)}
                </span>
                <div className="flex flex-wrap gap-3">
                  <Link
                    to={`/schemes/${encodeURIComponent(item.schemeId)}`}
                    className="font-semibold text-primary hover:underline"
                  >
                    {t.schemes.viewDetails}
                  </Link>
                  {item.sourceUrl && (
                    <a
                      href={item.sourceUrl}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="font-semibold text-secondary hover:underline"
                    >
                      {t.schemes.openOfficialSite} ↗
                    </a>
                  )}
                </div>
              </div>
            </article>
          ))}

          {state.results.length > 0 && (
            <AssistantExplainBox
              compact
              contextIds={state.results.slice(0, 3).map((item) => item.schemeId)}
            />
          )}

          {state.nearbyProviders.length > 0 && (
            <section className="space-y-3 pt-2">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <h2 className="text-lg font-semibold text-ink">
                  {need.category === 'medicine'
                    ? t.matching.nearbyHospitalsTitle
                    : t.matching.nearbySupportTitle}
                </h2>
                {need.locality && (
                  <span className="text-xs text-muted">
                    {t.matching.nearbyReference} {need.locality}
                  </span>
                )}
              </div>
              <ProviderMap
                providers={state.nearbyProviders}
                heightClass="h-64"
                onSelectProvider={(id) =>
                  navigate(`/providers/${encodeURIComponent(id)}?needId=${encodeURIComponent(need.id)}`)
                }
              />
              <div className="grid gap-4 sm:grid-cols-2">
                {state.nearbyProviders.map((provider) => (
                  <article
                    key={provider.id}
                    className="flex flex-col justify-between rounded-lg border border-borderline bg-surface p-4 shadow-sm"
                  >
                    <div className="space-y-1.5">
                      <div className="flex flex-wrap items-center justify-between gap-2">
                        <span className="text-xs font-semibold text-primary">
                          {provider.locality || provider.district}
                          {provider.distanceIsApproximate && provider.distanceKm !== null
                            ? ` · ${t.providers.approxDistance}: ~${provider.distanceKm} km`
                            : ''}
                        </span>
                        <VerificationBadge type="provider" record={provider} />
                      </div>
                      <h3 className="text-base font-semibold text-ink">
                        {pickLocalized(provider.name, language)}
                      </h3>
                      <p className="text-xs text-muted">{provider.address}</p>
                    </div>
                    <div className="mt-3 flex flex-wrap items-center justify-between gap-2 border-t border-borderline pt-2 text-xs">
                      <Link
                        to={`/referrals/new?needId=${encodeURIComponent(
                          need.id
                        )}&providerId=${encodeURIComponent(provider.id)}`}
                        className="rounded bg-primary px-2.5 py-1 font-semibold text-white hover:bg-primary-dark"
                      >
                        {t.providers.requestReferralCta}
                      </Link>
                      <Link
                        to={`/providers/${encodeURIComponent(provider.id)}?needId=${encodeURIComponent(
                          need.id
                        )}`}
                        className="font-semibold text-primary hover:underline"
                      >
                        {t.providers.viewDetails} →
                      </Link>
                    </div>
                  </article>
                ))}
              </div>
            </section>
          )}
        </div>
      )}
    </div>
  );
}
