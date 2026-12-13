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
import { fetchCategories, fetchProviders } from '../../lib/apiClient';
import { formatVerificationDate, pickLocalized } from '../../lib/localize';

export default function ProvidersPage() {
  const { t, language } = useLanguage();
  const { isAuthenticated, role, profile } = useAuth();
  const navigate = useNavigate();
  const [searchParams, setSearchParams] = useSearchParams();

  const needId = searchParams.get('needId') || '';
  const refLocality = searchParams.get('refLocality') || profile?.locality || '';
  const [category, setCategory] = useState(searchParams.get('category') || '');
  const [serviceType, setServiceType] = useState(searchParams.get('serviceType') || '');
  const [locality, setLocality] = useState(searchParams.get('locality') || '');
  const [viewMode, setViewMode] = useState('map');
  const [localities, setLocalities] = useState([]);
  const [state, setState] = useState({ loading: true, items: [], error: null });

  useEffect(() => {
    fetchCategories()
      .then((res) => setLocalities(res.data?.localities || []))
      .catch(() => setLocalities([]));
  }, []);

  const loadProviders = useCallback(async () => {
    setState({ loading: true, items: [], error: null });
    try {
      const response = await fetchProviders({
        category,
        serviceType,
        district: 'Mysuru',
        locality,
        refLocality: !locality && refLocality ? refLocality : undefined,
        includeDemo: false,
      });
      setState({ loading: false, items: response.data || [], error: null });
    } catch (err) {
      setState({
        loading: false,
        items: [],
        error: err.message || t.providers.errorTitle,
      });
    }
  }, [category, serviceType, locality, refLocality, t.providers.errorTitle]);

  useEffect(() => {
    loadProviders();
  }, [loadProviders]);

  function updateQuery(nextCategory, nextLocality, nextServiceType = serviceType) {
    const next = {};
    if (needId) next.needId = needId;
    if (nextCategory) next.category = nextCategory;
    if (nextServiceType) next.serviceType = nextServiceType;
    if (nextLocality) next.locality = nextLocality;
    setSearchParams(next);
  }

  return (
    <div className="space-y-6">
      <PageHeader
        title={t.providers.title}
        subtitle={t.providers.subtitle}
        action={
          <div className="inline-flex rounded-md border border-borderline bg-surface p-0.5" role="group">
            <button
              type="button"
              onClick={() => setViewMode('list')}
              aria-pressed={viewMode === 'list'}
              className={`rounded px-3 py-1.5 text-sm font-medium ${
                viewMode === 'list' ? 'bg-primary text-white' : 'text-ink hover:bg-page'
              }`}
            >
              {t.providers.viewList}
            </button>
            <button
              type="button"
              onClick={() => setViewMode('map')}
              aria-pressed={viewMode === 'map'}
              className={`rounded px-3 py-1.5 text-sm font-medium ${
                viewMode === 'map' ? 'bg-primary text-white' : 'text-ink hover:bg-page'
              }`}
            >
              {t.providers.viewMap}
            </button>
          </div>
        }
      />

      <div className="grid gap-4 rounded-lg border border-borderline bg-surface p-4 sm:grid-cols-3 sm:items-end">
        <div>
          <label htmlFor="provider-service-type" className="block text-sm font-medium text-ink">
            {t.providers.filterServiceType}
          </label>
          <select
            id="provider-service-type"
            value={serviceType}
            onChange={(e) => {
              setServiceType(e.target.value);
              updateQuery(category, locality, e.target.value);
            }}
            className="mt-1 w-full rounded-md border border-borderline bg-surface px-3 py-2 text-sm text-ink"
          >
            <option value="">{t.providers.allServiceTypes}</option>
            <option value="food_center">{t.common.foodCenter}</option>
            <option value="medicine_service">{t.common.medicineService}</option>
            <option value="community_org">{t.common.communityOrg}</option>
          </select>
        </div>

        <div>
          <label htmlFor="provider-category" className="block text-sm font-medium text-ink">
            {t.providers.filterCategory}
          </label>
          <select
            id="provider-category"
            value={category}
            onChange={(e) => {
              setCategory(e.target.value);
              updateQuery(e.target.value, locality, serviceType);
            }}
            className="mt-1 w-full rounded-md border border-borderline bg-surface px-3 py-2 text-sm text-ink"
          >
            <option value="">{t.common.all}</option>
            <option value="food">{t.common.food}</option>
            <option value="medicine">{t.common.medicine}</option>
          </select>
        </div>

        <div>
          <label htmlFor="provider-locality" className="block text-sm font-medium text-ink">
            {t.providers.filterLocality}
          </label>
          <select
            id="provider-locality"
            value={locality}
            onChange={(e) => {
              setLocality(e.target.value);
              updateQuery(category, e.target.value, serviceType);
            }}
            className="mt-1 w-full rounded-md border border-borderline bg-surface px-3 py-2 text-sm text-ink"
          >
            <option value="">{t.providers.allLocalities}</option>
            {localities.map((loc) => (
              <option key={loc} value={loc}>
                {loc}
              </option>
            ))}
          </select>
        </div>
      </div>

      {state.loading && <LoadingSkeleton count={3} />}

      {!state.loading && state.error && (
        <ErrorState
          title={t.providers.errorTitle}
          message={state.error}
          onRetry={loadProviders}
          retryLabel={t.common.retry}
        />
      )}

      {!state.loading && !state.error && state.items.length === 0 && (
        <EmptyState title={t.providers.emptyTitle} body={t.providers.emptyBody} />
      )}

      {!state.loading && !state.error && state.items.length > 0 && (
        <>
          {viewMode === 'map' && (
            <ProviderMap
              providers={state.items}
              onSelectProvider={(id) =>
                navigate(
                  `/providers/${encodeURIComponent(id)}${
                    needId ? `?needId=${encodeURIComponent(needId)}` : ''
                  }`
                )
              }
            />
          )}

          <div className="grid gap-4 sm:grid-cols-2">
            {state.items.map((provider) => {
              const showKnownAvailability =
                provider.availabilityStatus === 'available' ||
                provider.availabilityStatus === 'unavailable';
              const availabilityText =
                provider.availabilityStatus === 'available'
                  ? t.providers.available
                  : t.providers.unavailable;

              const detailUrl = `/providers/${encodeURIComponent(provider.id)}${
                needId ? `?needId=${encodeURIComponent(needId)}` : ''
              }`;

              return (
                <article
                  key={provider.id}
                  className="flex flex-col justify-between rounded-lg border border-borderline bg-surface p-5 shadow-sm"
                >
                  <div className="space-y-2">
                    <div className="flex flex-wrap items-center justify-between gap-2">
                      <span className="text-xs font-semibold text-primary">
                        {provider.locality || provider.district}
                        {provider.distanceIsApproximate && provider.distanceKm !== null
                          ? ` · ${t.providers.approxDistance}: ~${provider.distanceKm} km`
                          : ''}
                      </span>
                      <VerificationBadge type="provider" record={provider} />
                    </div>

                    <h2 className="text-lg font-semibold text-ink">
                      {pickLocalized(provider.name, language)}
                    </h2>
                    <p className="text-sm text-muted">
                      {pickLocalized(provider.description, language)}
                    </p>
                    <p className="text-xs text-muted">{provider.address}</p>

                    <div className="flex flex-wrap gap-2 pt-1">
                      {provider.serviceType && (
                        <span className="rounded border border-primary/30 bg-page px-2 py-0.5 text-xs font-semibold text-primary">
                          {provider.serviceType === 'community_org'
                            ? t.common.communityOrg
                            : provider.serviceType === 'medicine_service'
                              ? t.common.medicineService
                              : t.common.foodCenter}
                        </span>
                      )}
                      {(provider.categories || []).map((cat) => (
                        <span
                          key={cat}
                          className="rounded border border-borderline bg-page px-2 py-0.5 text-xs font-medium text-ink"
                        >
                          {cat === 'food' ? t.common.food : t.common.medicine}
                        </span>
                      ))}
                    </div>
                  </div>

                  <div className="mt-4 flex flex-wrap items-center justify-between gap-2 border-t border-borderline pt-3 text-xs text-muted">
                    <span>
                      {showKnownAvailability && (
                        <>
                          {t.providers.availability}:{' '}
                          <strong className="text-ink">{availabilityText}</strong>
                          {provider.availabilityUpdatedAt ? ' · ' : ''}
                        </>
                      )}
                      {provider.availabilityUpdatedAt
                        ? `${t.providers.lastUpdated}: ${formatVerificationDate(
                            provider.availabilityUpdatedAt
                          )}`
                        : ''}
                    </span>

                    <div className="flex items-center gap-3">
                      {needId && isAuthenticated && (role === 'citizen' || role === 'health_worker') && (
                        <Link
                          to={`/referrals/new?needId=${encodeURIComponent(needId)}&providerId=${encodeURIComponent(
                            provider.id
                          )}`}
                          className="rounded bg-primary px-2.5 py-1 text-xs font-semibold text-white hover:bg-primary-dark"
                        >
                          {t.providers.requestReferralCta}
                        </Link>
                      )}
                      <Link to={detailUrl} className="text-sm font-semibold text-primary hover:underline">
                        {t.providers.viewDetails} →
                      </Link>
                    </div>
                  </div>
                </article>
              );
            })}
          </div>
        </>
      )}
    </div>
  );
}
