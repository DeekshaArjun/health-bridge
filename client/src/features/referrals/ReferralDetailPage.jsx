import { useCallback, useEffect, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import ErrorState from '../../components/ErrorState';
import LoadingSkeleton from '../../components/LoadingSkeleton';
import PageHeader from '../../components/PageHeader';
import ProviderMap from '../../components/ProviderMap';
import VerificationBadge from '../../components/VerificationBadge';
import { useAuth } from '../../hooks/useAuth';
import { useLanguage } from '../../hooks/useLanguage';
import {
  acceptReferral,
  cancelReferral,
  confirmReferralReceived,
  declineReferral,
  fetchProviders,
  fetchReferralById,
  markReferralDelivered,
} from '../../lib/apiClient';
import { getCurrentAccessToken } from '../../lib/supabase';
import { formatVerificationDate, pickLocalized } from '../../lib/localize';

export default function ReferralDetailPage() {
  const { referralId } = useParams();
  const { role } = useAuth();
  const { t, language } = useLanguage();

  const [state, setState] = useState({ loading: true, referral: null, error: null });
  const [alternatives, setAlternatives] = useState([]);
  const [declineReason, setDeclineReason] = useState('');
  const [verifiedGenuine, setVerifiedGenuine] = useState(false);
  const [actionBusy, setActionBusy] = useState(false);
  const [actionError, setActionError] = useState(null);

  const loadReferral = useCallback(async () => {
    setState({ loading: true, referral: null, error: null });
    setAlternatives([]);
    try {
      const token = await getCurrentAccessToken();
      const response = await fetchReferralById(token, referralId);
      const ref = response.data;
      setState({ loading: false, referral: ref, error: null });

      if (ref?.status === 'DECLINED') {
        fetchProviders({
          category: ref.category,
          district: 'Mysuru',
          refLocality: ref.sharedSummary?.locality || undefined,
          includeDemo: false,
          limit: 5,
        })
          .then((res) => {
            const list = (res?.data || []).filter((p) => p.id !== ref.providerId);
            setAlternatives(list.slice(0, 3));
          })
          .catch(() => setAlternatives([]));
      }
    } catch (err) {
      setState({
        loading: false,
        referral: null,
        error: err.message || 'Unable to load referral.',
      });
    }
  }, [referralId]);

  useEffect(() => {
    loadReferral();
  }, [loadReferral]);

  async function runAction(actionFn) {
    setActionBusy(true);
    setActionError(null);
    try {
      const token = await getCurrentAccessToken();
      await actionFn(token);
      await loadReferral();
    } catch (err) {
      setActionError(err.message || 'Action could not be completed.');
    } finally {
      setActionBusy(false);
    }
  }

  if (state.loading) return <LoadingSkeleton count={3} />;
  if (state.error) {
    return (
      <ErrorState
        title={t.referrals.detailTitle}
        message={state.error}
        onRetry={loadReferral}
        retryLabel={t.common.retry}
      />
    );
  }

  const referral = state.referral;
  const confirmations = referral.confirmations || [];
  const hasProviderDelivery = confirmations.some(
    (c) => c.confirmationType === 'provider_delivery'
  );
  const hasRecipientReceived = confirmations.some(
    (c) => c.confirmationType === 'recipient_received'
  );

  return (
    <div className="space-y-6">
      <PageHeader
        title={t.referrals.detailTitle}
        subtitle={`${referral.category?.toUpperCase()} · ${referral.district}`}
        action={
          <span className="rounded-full border border-primary/30 bg-primary/10 px-3 py-1 text-xs font-bold text-primary">
            {referral.status}
          </span>
        }
      />

      {actionError && (
        <div role="alert" className="rounded-md border border-danger/30 bg-danger/10 p-3 text-sm text-danger">
          {actionError}
        </div>
      )}

      {/* 4-Step Closed-Loop Status Stepper */}
      <section className="space-y-3 rounded-lg border border-borderline bg-surface p-5">
        <div className="grid grid-cols-2 gap-2 sm:grid-cols-4">
          {[
            {
              label: t.referrals.stepperSent,
              done: ['SENT', 'ACCEPTED', 'DELIVERED_PENDING_CONFIRMATION', 'COMPLETED'].includes(
                referral.status
              ),
            },
            {
              label: t.referrals.stepperAccepted,
              done: ['ACCEPTED', 'DELIVERED_PENDING_CONFIRMATION', 'COMPLETED'].includes(
                referral.status
              ),
            },
            {
              label: t.referrals.stepperDelivered,
              done:
                hasProviderDelivery ||
                ['DELIVERED_PENDING_CONFIRMATION', 'COMPLETED'].includes(referral.status),
            },
            {
              label: t.referrals.stepperConfirmed,
              done: referral.status === 'COMPLETED' && hasProviderDelivery && hasRecipientReceived,
            },
          ].map((item, idx) => (
            <div
              key={item.label}
              className={`rounded-md border p-2.5 text-center text-xs font-semibold ${
                item.done
                  ? 'border-success/40 bg-success/10 text-success'
                  : 'border-borderline bg-page text-muted'
              }`}
            >
              {idx + 1}. {item.done ? '✓ ' : '○ '}
              {item.label}
            </div>
          ))}
        </div>
        <p className="text-center text-xs font-medium text-primary">
          {t.referrals.bothConfirmRule}
        </p>
      </section>

      {referral.status === 'DECLINED' && (referral.rejectionReason || referral.events?.some((e) => e.eventType === 'DECLINED' && e.note)) && (
        <div role="alert" className="rounded-lg border border-danger/30 bg-danger/10 p-4 text-sm text-danger">
          <p className="font-semibold">{t.referrals.rejectionReasonTitle}</p>
          <p className="mt-1">
            {referral.rejectionReason ||
              referral.events.find((e) => e.eventType === 'DECLINED' && e.note)?.note}
          </p>
        </div>
      )}

      {referral.provider && (
        <div className="flex flex-wrap items-center justify-between gap-2 rounded-lg border border-borderline bg-surface p-5">
          <div>
            <p className="text-xs font-semibold text-muted">{t.referrals.providerLabel}</p>
            <p className="text-lg font-semibold text-ink">
              {pickLocalized(referral.provider.name, language)}
            </p>
            <p className="text-xs text-muted">{referral.provider.address}</p>
          </div>
          <VerificationBadge type="provider" record={referral.provider} />
        </div>
      )}

      <div className="grid gap-4 md:grid-cols-2">
        <section className="space-y-2 rounded-lg border border-borderline bg-surface p-5">
          <h2 className="text-base font-semibold text-ink">{t.referrals.sharedSummaryTitle}</h2>
          <dl className="space-y-1 text-sm">
            {Object.entries(referral.sharedSummary || {}).map(([key, value]) => (
              <div key={key} className="flex justify-between gap-3 border-b border-borderline/50 py-1">
                <dt className="font-medium text-ink">{key}</dt>
                <dd className="text-muted">{String(value)}</dd>
              </div>
            ))}
          </dl>
        </section>

        <section className="space-y-3 rounded-lg border border-borderline bg-surface p-5">
          <h2 className="text-base font-semibold text-ink">{t.referrals.dualConfirmationTitle}</h2>
          <div className="space-y-2 text-sm">
            <p className={hasProviderDelivery ? 'font-semibold text-success' : 'text-muted'}>
              {hasProviderDelivery ? '✓ ' : '○ '}
              {hasProviderDelivery ? t.referrals.providerConfirmed : t.referrals.providerPending}
            </p>
            <p className={hasRecipientReceived ? 'font-semibold text-success' : 'text-muted'}>
              {hasRecipientReceived ? '✓ ' : '○ '}
              {hasRecipientReceived ? t.referrals.recipientConfirmed : t.referrals.recipientPending}
            </p>
          </div>
        </section>
      </div>

      {/* Role-specific state transition controls */}
      <div className="space-y-3 rounded-lg border border-borderline bg-surface p-5">
        {(role === 'provider' || role === 'admin') && referral.status === 'SENT' && (
          <div className="space-y-3">
            {role === 'admin' && (
              <label className="flex items-start gap-2 text-sm text-ink">
                <input
                  type="checkbox"
                  checked={verifiedGenuine}
                  onChange={(e) => {
                    setVerifiedGenuine(e.target.checked);
                    setActionError(null);
                  }}
                  className="mt-0.5 h-4 w-4 accent-primary"
                />
                <span>{t.referrals.verifyGenuineCheck}</span>
              </label>
            )}
            <div className="flex flex-wrap gap-3">
              <button
                type="button"
                disabled={actionBusy}
                onClick={() => {
                  if (role === 'admin' && !verifiedGenuine) {
                    setActionError(t.referrals.verifyGenuineRequired);
                    return;
                  }
                  runAction((token) =>
                    acceptReferral(
                      token,
                      referral.id,
                      role === 'admin' ? { verifiedGenuine: true } : null
                    )
                  );
                }}
                className="rounded-md bg-success px-4 py-2 text-sm font-semibold text-white disabled:opacity-60"
              >
                {t.referrals.acceptBtn}
              </button>
              <button
                type="button"
                disabled={actionBusy}
                onClick={() => {
                  const trimmed = declineReason.trim();
                  if (role === 'admin' && !trimmed) {
                    setActionError(t.referrals.declineReasonRequired);
                    return;
                  }
                  runAction((token) => declineReferral(token, referral.id, trimmed));
                }}
                className="rounded-md bg-danger px-4 py-2 text-sm font-semibold text-white disabled:opacity-60"
              >
                {t.referrals.declineBtn}
              </button>
            </div>
            <div>
              <label htmlFor="decline-reason" className="block text-xs font-medium text-muted">
                {t.referrals.declineReasonLabel}
              </label>
              <input
                id="decline-reason"
                type="text"
                maxLength={200}
                value={declineReason}
                onChange={(e) => setDeclineReason(e.target.value)}
                className="mt-1 w-full rounded-md border border-borderline bg-surface px-3 py-1.5 text-sm text-ink"
              />
            </div>
          </div>
        )}

        {(role === 'provider' || role === 'admin') && referral.status === 'ACCEPTED' && (
          <button
            type="button"
            disabled={actionBusy}
            onClick={() => runAction((token) => markReferralDelivered(token, referral.id))}
            className="rounded-md bg-primary px-4 py-2 text-sm font-semibold text-white disabled:opacity-60"
          >
            {t.referrals.markDeliveredBtn}
          </button>
        )}

        {(role === 'citizen' || role === 'health_worker') &&
          referral.status === 'DELIVERED_PENDING_CONFIRMATION' && (
            <button
              type="button"
              disabled={actionBusy}
              onClick={() => runAction((token) => confirmReferralReceived(token, referral.id))}
              className="rounded-md bg-success px-4 py-2 text-sm font-semibold text-white disabled:opacity-60"
            >
              {t.referrals.confirmReceivedBtn}
            </button>
          )}

        {(role === 'citizen' || role === 'health_worker' || role === 'admin') &&
          (referral.status === 'SENT' || referral.status === 'ACCEPTED') && (
            <button
              type="button"
              disabled={actionBusy}
              onClick={() => runAction((token) => cancelReferral(token, referral.id))}
              className="rounded-md border border-danger px-4 py-2 text-sm font-semibold text-danger disabled:opacity-60"
            >
              {t.referrals.cancelBtn}
            </button>
          )}

        {(role === 'citizen' || role === 'health_worker') && referral.status === 'DECLINED' && (
          <div className="space-y-3">
            <div className="rounded-md border border-warning/30 bg-warning/10 p-3 text-sm">
              <p className="font-semibold text-ink">{t.referrals.autoFallbackTitle}</p>
              <p className="text-xs text-muted">{t.referrals.autoFallbackSubtitle}</p>
            </div>
            {alternatives.length > 0 && (
              <>
                <ProviderMap providers={alternatives} heightClass="h-56" />
                <div className="grid gap-3 sm:grid-cols-2">
                  {alternatives.map((alt) => (
                    <div
                      key={alt.id}
                      className="flex flex-col justify-between rounded-md border border-borderline bg-page p-3 text-xs"
                    >
                      <div>
                        <p className="font-semibold text-ink">{pickLocalized(alt.name, language)}</p>
                        <p className="text-muted">
                          {alt.locality || alt.district}
                          {alt.distanceIsApproximate && alt.distanceKm !== null
                            ? ` · ~${alt.distanceKm} km`
                            : ''}
                        </p>
                      </div>
                      <Link
                        to={`/referrals/new?needId=${encodeURIComponent(
                          referral.needId || ''
                        )}&providerId=${encodeURIComponent(alt.id)}`}
                        className="mt-2 inline-block rounded bg-primary px-3 py-1.5 text-center font-semibold text-white hover:bg-primary-dark"
                      >
                        {t.referrals.referNextBestBtn} →
                      </Link>
                    </div>
                  ))}
                </div>
              </>
            )}
            <Link
              to={`/providers?category=${encodeURIComponent(referral.category)}&needId=${encodeURIComponent(
                referral.needId || ''
              )}`}
              className="inline-block rounded-md border border-primary px-4 py-2 text-sm font-semibold text-primary hover:bg-page"
            >
              {t.referrals.findAlternativeBtn}
            </Link>
          </div>
        )}
      </div>

      <section className="space-y-3 rounded-lg border border-borderline bg-surface p-5">
        <h2 className="text-base font-semibold text-ink">{t.referrals.timelineTitle}</h2>
        <ol className="space-y-2 text-sm">
          {(referral.events || []).map((ev) => (
            <li
              key={ev.id}
              className="flex flex-wrap items-center justify-between gap-2 rounded border border-borderline bg-page px-3 py-2"
            >
              <div>
                <span className="font-semibold text-ink">{ev.eventType}</span>
                <span className="ml-2 text-xs text-muted">({ev.actorRole})</span>
                {ev.note && <p className="text-xs text-muted">{ev.note}</p>}
              </div>
              <span className="text-xs text-muted">{formatVerificationDate(ev.createdAt)}</span>
            </li>
          ))}
        </ol>
      </section>
    </div>
  );
}
