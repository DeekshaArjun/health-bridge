import { useCallback, useEffect, useState } from 'react';
import { Link, useNavigate, useSearchParams } from 'react-router-dom';
import EmptyState from '../../components/EmptyState';
import ErrorState from '../../components/ErrorState';
import LoadingSkeleton from '../../components/LoadingSkeleton';
import PageHeader from '../../components/PageHeader';
import ProviderMap from '../../components/ProviderMap';
import VerificationBadge from '../../components/VerificationBadge';
import { useAuth } from '../../hooks/useAuth';
import { useLanguage } from '../../hooks/useLanguage';
import { fetchProviders, fetchSchemes } from '../../lib/apiClient';
import { formatVerificationDate, pickLocalized } from '../../lib/localize';

export default function SchemesPage() {
  const { t, language } = useLanguage();
  const { profile } = useAuth();
  const navigate = useNavigate();
  const [searchParams, setSearchParams] = useSearchParams();
  const initialCategory = searchParams.get('category') || '';
  const initialSchemeType = searchParams.get('schemeType') || '';

  const [category, setCategory] = useState(initialCategory);
  const [schemeType, setSchemeType] = useState(initialSchemeType);
  const [state, setState] = useState({ loading: true, items: [], error: null });
  const [nearbyHospitals, setNearbyHospitals] = useState([]);

  const loadSchemes = useCallback(async () => {
    setState({ loading: true, items: [], error: null });
    try {
      const response = await fetchSchemes({
        category,
        schemeType,
        district: 'Mysuru',
        includeDemo: false,
      });
      setState({ loading: false, items: response.data || [], error: null });
    } catch (err) {
      setState({
        loading: false,
        items: [],
        error: err.message || t.schemes.errorTitle,
      });
    }
  }, [category, schemeType, t.schemes.errorTitle]);

  useEffect(() => {
    loadSchemes();
  }, [loadSchemes]);

  useEffect(() => {
    if (category !== 'medicine') {
      setNearbyHospitals([]);
      return;
    }
    fetchProviders({
      category: 'medicine',
      district: 'Mysuru',
      refLocality: profile?.locality || undefined,
      includeDemo: false,
      limit: 8,
    })
      .then((res) => setNearbyHospitals(res?.data || []))
      .catch(() => setNearbyHospitals([]));
  }, [category, profile?.locality]);

  function updateFilters(nextCategory, nextSchemeType) {
    const next = {};
    if (nextCategory) next.category = nextCategory;
    if (nextSchemeType) next.schemeType = nextSchemeType;
    setSearchParams(next);
  }

  function handleCategoryChange(nextCategory) {
    setCategory(nextCategory);
    updateFilters(nextCategory, schemeType);
  }

  function handleSchemeTypeChange(nextSchemeType) {
    setSchemeType(nextSchemeType);
    updateFilters(category, nextSchemeType);
  }

  return (
    <div className="space-y-6">
      <PageHeader title={t.schemes.title} subtitle={t.schemes.subtitle} />

      <div className="flex flex-wrap items-center justify-between gap-3 rounded-lg border border-borderline bg-surface p-4">
        <div className="flex flex-wrap items-center gap-2" role="group" aria-label={t.schemes.filterCategory}>
          {[
            { value: '', label: t.common.all },
            { value: 'food', label: t.common.food },
            { value: 'medicine', label: t.common.medicine },
          ].map((option) => (
            <button
              key={option.value || 'all'}
              type="button"
              onClick={() => handleCategoryChange(option.value)}
              aria-pressed={category === option.value}
              className={`rounded-md px-3 py-1.5 text-sm font-medium ${
                category === option.value
                  ? 'bg-primary text-white'
                  : 'border border-borderline bg-page text-ink hover:bg-borderline/40'
              }`}
            >
              {option.label}
            </button>
          ))}
        </div>

        <div className="flex flex-wrap items-center gap-2" role="group" aria-label={t.schemes.filterType}>
          {[
            { value: '', label: t.schemes.allTypes },
            { value: 'government_welfare', label: t.common.governmentWelfare },
            { value: 'community_support', label: t.common.communitySupportScheme },
          ].map((option) => (
            <button
              key={option.value || 'all-types'}
              type="button"
              onClick={() => handleSchemeTypeChange(option.value)}
              aria-pressed={schemeType === option.value}
              className={`rounded-md px-3 py-1.5 text-xs font-medium ${
                schemeType === option.value
                  ? 'bg-secondary text-white'
                  : 'border border-borderline bg-page text-ink hover:bg-borderline/40'
              }`}
            >
              {option.label}
            </button>
          ))}
        </div>
      </div>

      {state.loading && <LoadingSkeleton count={3} />}

      {!state.loading && state.error && (
        <ErrorState
          title={t.schemes.errorTitle}
          message={state.error}
          onRetry={loadSchemes}
          retryLabel={t.common.retry}
        />
      )}

      {!state.loading && !state.error && state.items.length === 0 && (
        <EmptyState title={t.schemes.emptyTitle} body={t.schemes.emptyBody} />
      )}

      {!state.loading && !state.error && state.items.length > 0 && (
        <div className="grid gap-4 sm:grid-cols-2">
          {state.items.map((scheme) => (
            <article
              key={scheme.id}
              className="flex flex-col justify-between rounded-lg border border-borderline bg-surface p-5 shadow-sm"
            >
              <div className="space-y-2.5">
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <div className="flex flex-wrap items-center gap-1.5">
                    <span className="rounded bg-page px-2 py-0.5 text-xs font-semibold uppercase text-primary border border-borderline">
                      {scheme.category === 'food' ? t.common.food : t.common.medicine}
                    </span>
                    <span className="rounded bg-page px-2 py-0.5 text-xs font-medium text-muted border border-borderline">
                      {scheme.schemeType === 'community_support'
                        ? t.common.communitySupportScheme
                        : t.common.governmentWelfare}
                    </span>
                  </div>
                  <VerificationBadge type="scheme" record={scheme} />
                </div>

                <h2 className="text-lg font-semibold text-ink">
                  {scheme.officialUrl ? (
                    <a
                      href={scheme.officialUrl}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="text-primary hover:underline"
                    >
                      {pickLocalized(scheme.name, language)} ↗
                    </a>
                  ) : (
                    pickLocalized(scheme.name, language)
                  )}
                </h2>
                <p className="text-xs font-medium text-muted">
                  {pickLocalized(scheme.department, language)}
                </p>
                <p className="text-sm text-muted">
                  {pickLocalized(scheme.description, language)}
                </p>
              </div>

              <div className="mt-4 flex flex-wrap items-center justify-between gap-2 border-t border-borderline pt-3 text-xs text-muted">
                <span>
                  {t.schemes.lastVerified}: {formatVerificationDate(scheme.lastVerifiedAt)}
                </span>
                <div className="flex flex-wrap items-center gap-3">
                  {scheme.officialUrl && (
                    <a
                      href={scheme.officialUrl}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="rounded-md bg-primary px-3 py-1.5 text-xs font-semibold text-white hover:bg-primary-dark"
                    >
                      {t.schemes.openOfficialSite} ↗
                    </a>
                  )}
                  <Link
                    to={`/schemes/${encodeURIComponent(scheme.id)}#feedback`}
                    className="rounded-md border border-primary px-2.5 py-1 text-xs font-semibold text-primary hover:bg-page"
                  >
                    {t.feedback.quickActionCta}
                  </Link>
                  <Link
                    to={`/schemes/${encodeURIComponent(scheme.id)}`}
                    className="text-xs font-semibold text-primary hover:underline"
                  >
                    {t.schemes.viewDetails} →
                  </Link>
                </div>
              </div>
            </article>
          ))}
        </div>
      )}

      {category === 'medicine' && nearbyHospitals.length > 0 && (
        <section className="space-y-3 pt-4">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div>
              <h2 className="text-lg font-semibold text-ink">{t.matching.nearbyHospitalsTitle}</h2>
              {profile?.locality && (
                <p className="text-xs text-muted">
                  {t.matching.nearbyReference} {profile.locality}
                </p>
              )}
            </div>
            <Link
              to="/providers?category=medicine"
              className="text-sm font-semibold text-primary hover:underline"
            >
              {t.matching.findProvidersCta} →
            </Link>
          </div>
          <ProviderMap
            providers={nearbyHospitals}
            heightClass="h-64"
            onSelectProvider={(id) => navigate(`/providers/${encodeURIComponent(id)}`)}
          />
          <div className="grid gap-4 sm:grid-cols-2">
            {nearbyHospitals.map((hospital) => (
              <article
                key={hospital.id}
                className="flex flex-col justify-between rounded-lg border border-borderline bg-surface p-4 shadow-sm"
              >
                <div className="space-y-1.5">
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <span className="text-xs font-semibold text-primary">
                      {hospital.locality || hospital.district}
                      {hospital.distanceIsApproximate && hospital.distanceKm !== null
                        ? ` · ${t.providers.approxDistance}: ~${hospital.distanceKm} km`
                        : ''}
                    </span>
                    <VerificationBadge type="provider" record={hospital} />
                  </div>
                  <h3 className="text-base font-semibold text-ink">
                    {pickLocalized(hospital.name, language)}
                  </h3>
                  <p className="text-xs text-muted">{hospital.address}</p>
                </div>
                <div className="mt-3 flex justify-end border-t border-borderline pt-2 text-xs">
                  <Link
                    to={`/providers/${encodeURIComponent(hospital.id)}`}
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
  );
}
