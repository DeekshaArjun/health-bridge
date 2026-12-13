import { useCallback, useEffect, useState } from 'react';
import { Link, useParams, useSearchParams } from 'react-router-dom';
import BenefitFeedbackBox from '../../components/BenefitFeedbackBox';
import ErrorState from '../../components/ErrorState';
import LoadingSkeleton from '../../components/LoadingSkeleton';
import PageHeader from '../../components/PageHeader';
import ProviderMap from '../../components/ProviderMap';
import VerificationBadge from '../../components/VerificationBadge';
import { useAuth } from '../../hooks/useAuth';
import { useLanguage } from '../../hooks/useLanguage';
import { fetchNeeds, fetchProviderById } from '../../lib/apiClient';
import { getCurrentAccessToken } from '../../lib/supabase';
import { formatVerificationDate, pickLocalized } from '../../lib/localize';

export default function ProviderDetailPage() {
  const { providerId } = useParams();
  const [searchParams] = useSearchParams();
  const { isAuthenticated, role } = useAuth();
  const { t, language } = useLanguage();

  const [selectedNeedId, setSelectedNeedId] = useState(searchParams.get('needId') || '');
  const [userNeeds, setUserNeeds] = useState([]);
  const [state, setState] = useState({ loading: true, provider: null, error: null });

  const loadProvider = useCallback(async () => {
    setState({ loading: true, provider: null, error: null });
    try {
      const response = await fetchProviderById(providerId);
      setState({ loading: false, provider: response.data, error: null });
    } catch (err) {
      setState({
        loading: false,
        provider: null,
        error: err.message || t.providers.errorTitle,
      });
    }
  }, [providerId, t.providers.errorTitle]);

  useEffect(() => {
    loadProvider();
  }, [loadProvider]);

  useEffect(() => {
    if (!isAuthenticated || (role !== 'citizen' && role !== 'health_worker')) {
      return;
    }
    getCurrentAccessToken()
      .then((token) => (token ? fetchNeeds(token, { limit: 10 }) : null))
      .then((res) => {
        const list = res?.data || [];
        setUserNeeds(list);
        if (!selectedNeedId && list.length > 0) {
          setSelectedNeedId(list[0].id);
        }
      })
      .catch(() => setUserNeeds([]));
  }, [isAuthenticated, role, selectedNeedId]);

  if (state.loading) return <LoadingSkeleton count={2} />;
  if (state.error) {
    return (
      <ErrorState
        title={t.providers.errorTitle}
        message={state.error}
        onRetry={loadProvider}
        retryLabel={t.common.retry}
      />
    );
  }

  const provider = state.provider;
  const hasCoordinates =
    typeof provider.latitude === 'number' && typeof provider.longitude === 'number';

  return (
    <div className="space-y-6">
      <Link to="/providers" className="inline-block text-sm font-medium text-primary hover:underline">
        ← {t.common.back}
      </Link>

      <PageHeader
        title={pickLocalized(provider.name, language)}
        subtitle={`${provider.locality || ''} · ${provider.district}`}
        action={<VerificationBadge type="provider" record={provider} />}
      />

      <div className="space-y-4 rounded-lg border border-borderline bg-surface p-6">
        <p className="text-base text-ink">{pickLocalized(provider.description, language)}</p>
        <p className="text-sm text-muted">{provider.address}</p>

        <div className="grid gap-3 rounded border border-borderline bg-page p-4 text-sm sm:grid-cols-2">
          {(provider.availabilityStatus === 'available' ||
            provider.availabilityStatus === 'unavailable') && (
            <div>
              <span className="font-semibold text-ink">{t.providers.availability}: </span>
              <span className="text-muted">
                {provider.availabilityStatus === 'available'
                  ? t.providers.available
                  : t.providers.unavailable}
              </span>
            </div>
          )}
          <div>
            <span className="font-semibold text-ink">{t.providers.lastUpdated}: </span>
            <span className="text-muted">
              {formatVerificationDate(provider.availabilityUpdatedAt)}
            </span>
          </div>
          <div>
            <span className="font-semibold text-ink">
              {hasCoordinates ? t.providers.coordinatesNote : t.providers.noCoordinatesNote}
            </span>
            {hasCoordinates && (
              <span className="ml-2 text-muted">
                ({provider.latitude.toFixed(4)}, {provider.longitude.toFixed(4)})
              </span>
            )}
          </div>
          {provider.contactMethod?.phone && (
            <div>
              <span className="font-semibold text-ink">Contact: </span>
              <span className="text-muted">{provider.contactMethod.phone}</span>
            </div>
          )}
        </div>

        {hasCoordinates && <ProviderMap providers={[provider]} heightClass="h-64" />}

        {isAuthenticated && (role === 'citizen' || role === 'health_worker') ? (
          <div className="space-y-3 rounded border border-borderline bg-page p-4">
            {userNeeds.length > 0 ? (
              <div className="flex flex-wrap items-end gap-3">
                <div className="flex-1 min-w-[200px]">
                  <label htmlFor="select-need" className="block text-sm font-medium text-ink">
                    {t.dashboard.recentNeedsTitle}
                  </label>
                  <select
                    id="select-need"
                    value={selectedNeedId}
                    onChange={(e) => setSelectedNeedId(e.target.value)}
                    className="mt-1 w-full rounded-md border border-borderline bg-surface px-3 py-2 text-sm text-ink"
                  >
                    {userNeeds.map((n) => (
                      <option key={n.id} value={n.id}>
                        {n.category.toUpperCase()} — {n.locality || n.district}
                      </option>
                    ))}
                  </select>
                </div>
                <Link
                  to={`/referrals/new?needId=${encodeURIComponent(
                    selectedNeedId
                  )}&providerId=${encodeURIComponent(provider.id)}`}
                  className="rounded-md bg-primary px-4 py-2 text-sm font-semibold text-white hover:bg-primary-dark"
                >
                  {t.providers.requestReferralCta}
                </Link>
              </div>
            ) : (
              <div className="flex flex-wrap items-center justify-between gap-3 text-sm">
                <span className="text-muted">{t.dashboard.noNeeds}</span>
                <Link
                  to="/assess"
                  className="rounded-md bg-primary px-4 py-2 text-sm font-semibold text-white hover:bg-primary-dark"
                >
                  {t.dashboard.startAssessmentCta}
                </Link>
              </div>
            )}
          </div>
        ) : (
          <div className="flex flex-wrap items-center justify-between gap-3 rounded border border-borderline bg-page p-3 text-sm">
            <span className="text-muted">{t.providers.referralNextNote}</span>
            <Link to="/login" className="font-semibold text-primary hover:underline">
              {t.providers.signInForReferral}
            </Link>
          </div>
        )}

        <BenefitFeedbackBox targetType="provider" targetId={provider.id} />
      </div>
    </div>
  );
}
