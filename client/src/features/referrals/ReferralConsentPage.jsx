import { useCallback, useEffect, useRef, useState } from 'react';
import { Link, useNavigate, useSearchParams } from 'react-router-dom';
import ErrorState from '../../components/ErrorState';
import LoadingSkeleton from '../../components/LoadingSkeleton';
import PageHeader from '../../components/PageHeader';
import VerificationBadge from '../../components/VerificationBadge';
import { useLanguage } from '../../hooks/useLanguage';
import {
  createConsent,
  createReferral,
  fetchNeedById,
  fetchProviderById,
} from '../../lib/apiClient';
import { getCurrentAccessToken } from '../../lib/supabase';
import { pickLocalized } from '../../lib/localize';

const SHAREABLE_FIELDS = [
  { id: 'category', label: 'Assistance category (food or medicine)', defaultChecked: true },
  { id: 'locality', label: 'Mysuru locality', defaultChecked: true },
  { id: 'urgency', label: 'Urgency level', defaultChecked: true },
  { id: 'displayName', label: 'Your display name', defaultChecked: false },
  { id: 'phone', label: 'Phone number (if saved in profile)', defaultChecked: false },
];

export default function ReferralConsentPage() {
  const { t, language } = useLanguage();
  const navigate = useNavigate();
  const [searchParams] = useSearchParams();
  const needId = searchParams.get('needId') || '';
  const providerId = searchParams.get('providerId') || '';

  const idempotencyKeyRef = useRef(
    typeof crypto !== 'undefined' && crypto.randomUUID
      ? crypto.randomUUID()
      : `idem-${Date.now()}-${Math.random().toString(36).slice(2, 8)}`
  );

  const [state, setState] = useState({
    loading: true,
    need: null,
    provider: null,
    error: null,
  });
  const [selectedFields, setSelectedFields] = useState(
    SHAREABLE_FIELDS.filter((f) => f.defaultChecked).map((f) => f.id)
  );
  // Consent must never be preselected
  const [consentChecked, setConsentChecked] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [submitError, setSubmitError] = useState(null);

  const loadContext = useCallback(async () => {
    if (!needId || !providerId) {
      setState({
        loading: false,
        need: null,
        provider: null,
        error: 'Both a saved need assessment and a selected provider are required.',
      });
      return;
    }
    setState({ loading: true, need: null, provider: null, error: null });
    try {
      const token = await getCurrentAccessToken();
      const [needRes, providerRes] = await Promise.all([
        fetchNeedById(token, needId),
        fetchProviderById(providerId),
      ]);
      setState({
        loading: false,
        need: needRes.data,
        provider: providerRes.data,
        error: null,
      });
    } catch (err) {
      setState({
        loading: false,
        need: null,
        provider: null,
        error: err.message || 'Unable to load referral details.',
      });
    }
  }, [needId, providerId]);

  useEffect(() => {
    loadContext();
  }, [loadContext]);

  function toggleField(fieldId) {
    setSelectedFields((prev) =>
      prev.includes(fieldId) ? prev.filter((f) => f !== fieldId) : [...prev, fieldId]
    );
  }

  async function handleSubmit(e) {
    e.preventDefault();
    setSubmitError(null);

    if (!consentChecked) {
      setSubmitError(t.referrals.consentRequiredError);
      return;
    }
    if (selectedFields.length === 0) {
      setSubmitError('Select at least one detail to share with the provider.');
      return;
    }

    setSubmitting(true);
    try {
      const token = await getCurrentAccessToken();
      const purpose = `Request ${state.need.category} assistance referral`;
      const consentRes = await createConsent(token, {
        needId,
        providerId,
        purpose,
        sharedFields: selectedFields,
      });
      const referralRes = await createReferral(
        token,
        {
          needId,
          providerId,
          consentId: consentRes.data.id,
        },
        idempotencyKeyRef.current
      );
      navigate(`/referrals/${encodeURIComponent(referralRes.data.id)}`, { replace: true });
    } catch (err) {
      setSubmitError(err.message || 'Unable to create referral.');
      setSubmitting(false);
    }
  }

  if (state.loading) return <LoadingSkeleton count={2} />;
  if (state.error) {
    return (
      <ErrorState
        title={t.referrals.consentTitle}
        message={state.error}
        onRetry={loadContext}
        retryLabel={t.common.retry}
      />
    );
  }

  const { need, provider } = state;

  return (
    <div className="mx-auto max-w-2xl space-y-6">
      <PageHeader title={t.referrals.consentTitle} subtitle={t.referrals.consentSubtitle} />

      {submitError && (
        <div role="alert" className="rounded-md border border-danger/30 bg-danger/10 p-3 text-sm text-danger">
          {submitError}
        </div>
      )}

      <form onSubmit={handleSubmit} className="space-y-5 rounded-lg border border-borderline bg-surface p-6">
        <div className="flex flex-wrap items-center justify-between gap-2 rounded border border-borderline bg-page p-4">
          <div>
            <p className="text-xs font-semibold text-muted">{t.referrals.providerLabel}</p>
            <p className="text-base font-semibold text-ink">
              {pickLocalized(provider.name, language)}
            </p>
            <p className="text-xs text-muted">{provider.address}</p>
          </div>
          <VerificationBadge type="provider" record={provider} />
        </div>

        <div>
          <p className="text-sm font-semibold text-ink">{t.referrals.purposeLabel}</p>
          <p className="mt-1 text-sm text-muted">
            Request {need.category} assistance referral ({need.locality || need.district})
          </p>
        </div>

        <div>
          <p className="text-sm font-semibold text-ink">{t.referrals.sharedFieldsLabel}</p>
          <div className="mt-2 space-y-2">
            {SHAREABLE_FIELDS.map((field) => (
              <label
                key={field.id}
                className="flex cursor-pointer items-center gap-2 text-sm text-ink"
              >
                <input
                  type="checkbox"
                  checked={selectedFields.includes(field.id)}
                  onChange={() => toggleField(field.id)}
                />
                <span>{field.label}</span>
              </label>
            ))}
          </div>
        </div>

        <p className="rounded border border-borderline bg-page p-3 text-xs text-muted">
          {t.referrals.withdrawalNote}
        </p>

        <label className="flex cursor-pointer items-start gap-2 rounded-md border border-primary/30 bg-primary/5 p-3 text-sm font-medium text-ink">
          <input
            type="checkbox"
            checked={consentChecked}
            onChange={(e) => setConsentChecked(e.target.checked)}
            className="mt-1"
          />
          <span>{t.referrals.explicitConsentCheck}</span>
        </label>

        <div className="flex flex-wrap gap-3">
          <button
            type="submit"
            disabled={submitting}
            className="rounded-md bg-primary px-5 py-2.5 text-sm font-semibold text-white hover:bg-primary-dark disabled:opacity-60"
          >
            {submitting ? t.referrals.submittingReferral : t.referrals.submitReferral}
          </button>
          <Link
            to="/providers"
            className="rounded-md border border-borderline bg-page px-4 py-2.5 text-sm font-medium text-ink"
          >
            {t.common.cancel}
          </Link>
        </div>
      </form>
    </div>
  );
}
