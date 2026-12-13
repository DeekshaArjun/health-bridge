import { useCallback, useEffect, useRef, useState } from 'react';
import { Link } from 'react-router-dom';
import EmptyState from '../../components/EmptyState';
import ErrorState from '../../components/ErrorState';
import LoadingSkeleton from '../../components/LoadingSkeleton';
import PageHeader from '../../components/PageHeader';
import VerificationBadge from '../../components/VerificationBadge';
import { useAuth } from '../../hooks/useAuth';
import { useLanguage } from '../../hooks/useLanguage';
import {
  acceptReferral,
  createAdminProvider,
  createAdminScheme,
  declineReferral,
  fetchAdminAuditLogs,
  fetchAdminOverview,
  fetchAdminProviders,
  fetchAdminReferrals,
  fetchAdminSchemes,
  fetchCategories,
  fetchFeedback,
  markReferralDelivered,
  updateAdminProvider,
  updateAdminScheme,
} from '../../lib/apiClient';
import { formatVerificationDate, pickLocalized } from '../../lib/localize';
import { getCurrentAccessToken } from '../../lib/supabase';
import AdminProviderForm from './AdminProviderForm';
import AdminSchemeForm from './AdminSchemeForm';

const DEFAULT_LOCALITIES = [
  'Saraswathipuram',
  'Vijayanagar',
  'Kuvempunagar',
  'Jayanagar',
  'Nazarbad',
  'Gokulam',
  'Hebbal',
  'Chamundipuram',
  'Other (Mysuru District)',
];

function StatCard({ label, value }) {
  return (
    <div className="rounded-lg border border-borderline bg-surface p-4 shadow-sm">
      <p className="text-xs font-medium text-muted">{label}</p>
      <p className="mt-1 text-2xl font-bold text-ink">{value ?? 0}</p>
    </div>
  );
}

function ReferralActionCard({ refItem, t, language, onAction }) {
  const [verifiedGenuine, setVerifiedGenuine] = useState(false);
  const [rejectionReason, setRejectionReason] = useState('');
  const [localError, setLocalError] = useState(null);
  const ctx = refItem.verificationContext || {};
  const sharedEntries = Object.entries(refItem.sharedSummary || {});

  function handleAccept() {
    setLocalError(null);
    if (!verifiedGenuine) {
      setLocalError(t.referrals.verifyGenuineRequired);
      return;
    }
    onAction(
      (token) => acceptReferral(token, refItem.id, { verifiedGenuine: true }),
      t.admin.referralAcceptedMsg
    );
  }

  function handleReject() {
    setLocalError(null);
    const trimmed = rejectionReason.trim();
    if (!trimmed) {
      setLocalError(t.referrals.declineReasonRequired);
      return;
    }
    onAction(
      (token) => declineReferral(token, refItem.id, trimmed),
      t.admin.referralRejectedMsg
    );
  }

  return (
    <div className="space-y-3 rounded-lg border border-borderline bg-surface p-4 text-sm">
      <div className="flex flex-wrap items-start justify-between gap-3">
        <div className="space-y-1">
          <div className="flex flex-wrap items-center gap-2">
            <p className="font-semibold text-ink">
              {t.categories[refItem.category] || refItem.category}
              {refItem.providerName ? ` · ${pickLocalized(refItem.providerName, language)}` : ''}
            </p>
            <span className="rounded-full border border-borderline bg-page px-2.5 py-0.5 text-xs font-semibold text-ink">
              {refItem.status}
            </span>
          </div>
          <p className="text-xs text-muted">
            {formatVerificationDate(refItem.updatedAt || refItem.createdAt)}
          </p>
        </div>
        <Link
          to={`/referrals/${encodeURIComponent(refItem.id)}`}
          className="rounded-md border border-borderline bg-page px-3 py-1.5 text-xs font-semibold text-primary hover:border-primary"
        >
          {t.portals.providerOpenReferral} →
        </Link>
      </div>

      {/* Verification inspection details so admin can verify genuine request */}
      <div className="grid gap-2 rounded-md border border-borderline bg-page p-3 text-xs sm:grid-cols-2">
        <div>
          <span className="font-semibold text-ink">{t.admin.citizenLabel}: </span>
          <span className="text-muted">
            {ctx.citizenName || 'Citizen'} ({ctx.citizenLocality || refItem.district || 'Mysuru'})
          </span>
        </div>
        <div>
          <span className="font-semibold text-ink">{t.admin.consentLabel}: </span>
          <span className={ctx.consentStatus === 'granted' ? 'font-semibold text-success' : 'font-semibold text-danger'}>
            {ctx.consentStatus || 'granted'}
          </span>
          {ctx.consentPurpose ? <span className="text-muted"> · {ctx.consentPurpose}</span> : null}
        </div>
        <div>
          <span className="font-semibold text-ink">{t.admin.priorityLabel}: </span>
          <span className="text-muted">{ctx.needPriority || refItem.sharedSummary?.urgency || 'normal'}</span>
        </div>
        <div>
          <span className="font-semibold text-ink">{t.admin.providerLabel}: </span>
          <span className="text-muted">
            {ctx.providerVerificationStatus || 'verified'} · {ctx.providerLocality || refItem.district}
          </span>
        </div>
        {sharedEntries.length > 0 && (
          <div className="sm:col-span-2">
            <span className="font-semibold text-ink">{t.portals.providerSharedDetails}: </span>
            <span className="text-muted">
              {sharedEntries.map(([k, v]) => `${k}: ${String(v)}`).join(' · ')}
            </span>
          </div>
        )}
      </div>

      {refItem.status === 'DECLINED' && refItem.rejectionReason && (
        <p className="rounded border border-danger/30 bg-danger/10 px-3 py-2 text-xs text-danger">
          {t.referrals.rejectionReasonTitle}: {refItem.rejectionReason}
        </p>
      )}
      {refItem.status === 'ACCEPTED' && refItem.verificationNote && (
        <p className="rounded border border-success/30 bg-success/10 px-3 py-2 text-xs text-success">
          {refItem.verificationNote}
        </p>
      )}

      {refItem.status === 'SENT' && (
        <div className="space-y-3 border-t border-borderline pt-3">
          <p className="text-xs font-semibold text-ink">{t.admin.verifyChecklistTitle}</p>
          <label className="flex items-start gap-2 text-xs text-ink">
            <input
              type="checkbox"
              checked={verifiedGenuine}
              onChange={(e) => {
                setVerifiedGenuine(e.target.checked);
                setLocalError(null);
              }}
              className="mt-0.5 h-4 w-4 accent-primary"
            />
            <span>{t.referrals.verifyGenuineCheck}</span>
          </label>

          <div>
            <label
              htmlFor={`reject-reason-${refItem.id}`}
              className="block text-xs font-medium text-muted"
            >
              {t.referrals.declineReasonLabel}
            </label>
            <input
              id={`reject-reason-${refItem.id}`}
              type="text"
              maxLength={200}
              value={rejectionReason}
              onChange={(e) => {
                setRejectionReason(e.target.value);
                setLocalError(null);
              }}
              placeholder={t.admin.rejectionMessagePlaceholder}
              className="mt-1 w-full rounded-md border border-borderline bg-page px-3 py-1.5 text-xs text-ink"
            />
          </div>

          {localError && (
            <p role="alert" className="rounded border border-danger/30 bg-danger/10 px-3 py-1.5 text-xs text-danger">
              {localError}
            </p>
          )}

          <div className="flex flex-wrap items-center gap-2">
            <button
              type="button"
              onClick={handleAccept}
              className="rounded-md bg-success px-3 py-1.5 text-xs font-semibold text-white hover:opacity-95"
            >
              {t.referrals.acceptBtn}
            </button>
            <button
              type="button"
              onClick={handleReject}
              className="rounded-md bg-danger px-3 py-1.5 text-xs font-semibold text-white hover:opacity-95"
            >
              {t.referrals.declineBtn}
            </button>
          </div>
        </div>
      )}

      {refItem.status === 'ACCEPTED' && (
        <div className="flex flex-wrap items-center gap-2">
          <button
            type="button"
            onClick={() => onAction((token) => markReferralDelivered(token, refItem.id))}
            className="rounded-md bg-primary px-3 py-1.5 text-xs font-semibold text-white"
          >
            {t.referrals.markDeliveredBtn}
          </button>
        </div>
      )}
    </div>
  );
}

export default function AdminDashboard() {
  const { profile } = useAuth();
  const { t, language } = useLanguage();
  const [activeTab, setActiveTab] = useState('overview');
  const [localities, setLocalities] = useState(DEFAULT_LOCALITIES);
  const [overview, setOverview] = useState(null);
  const [schemes, setSchemes] = useState([]);
  const [providers, setProviders] = useState([]);
  const [referrals, setReferrals] = useState([]);
  const [auditLogs, setAuditLogs] = useState([]);
  const [benefitFeedback, setBenefitFeedback] = useState([]);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [loadedTabs, setLoadedTabs] = useState({});
  const [error, setError] = useState(null);
  const [feedback, setFeedback] = useState(null);

  const [schemeFilters, setSchemeFilters] = useState({ q: '', category: '', verificationStatus: '', active: '' });
  const [providerFilters, setProviderFilters] = useState({ q: '', category: '', locality: '', verificationStatus: '', active: '' });
  const [debouncedSchemeQ, setDebouncedSchemeQ] = useState('');
  const [debouncedProviderQ, setDebouncedProviderQ] = useState('');

  const [editingScheme, setEditingScheme] = useState(null); // null | 'new' | schemeObj
  const [editingProvider, setEditingProvider] = useState(null); // null | 'new' | providerObj
  const [saving, setSaving] = useState(false);
  const [formError, setFormError] = useState(null);
  const loadedTabsRef = useRef({});
  const errorTitleRef = useRef(t.admin.errorTitle);
  errorTitleRef.current = t.admin.errorTitle;

  useEffect(() => {
    const timer = setTimeout(() => setDebouncedSchemeQ(schemeFilters.q), 250);
    return () => clearTimeout(timer);
  }, [schemeFilters.q]);

  useEffect(() => {
    const timer = setTimeout(() => setDebouncedProviderQ(providerFilters.q), 250);
    return () => clearTimeout(timer);
  }, [providerFilters.q]);

  useEffect(() => {
    fetchCategories()
      .then((res) => {
        if (Array.isArray(res?.data?.localities) && res.data.localities.length > 0) {
          setLocalities(res.data.localities);
        }
      })
      .catch(() => {});
  }, []);

  const loadTabData = useCallback(
    async ({ silent = false, targetTab = activeTab } = {}) => {
      const alreadyLoaded = Boolean(loadedTabsRef.current[targetTab]);
      if (!alreadyLoaded && !silent) {
        setLoading(true);
      } else {
        setRefreshing(true);
      }
      setError(null);
      try {
        const token = await getCurrentAccessToken();
        if (targetTab === 'overview') {
          const [overviewRes, refsRes] = await Promise.all([
            fetchAdminOverview(token),
            fetchAdminReferrals(token, { limit: 30 }),
          ]);
          setOverview(overviewRes.data?.counts || {});
          setReferrals(refsRes.data || []);
          loadedTabsRef.current.overview = true;
          loadedTabsRef.current.referrals = true;
          setLoadedTabs((prev) => ({ ...prev, overview: true, referrals: true }));
        } else if (targetTab === 'schemes') {
          const res = await fetchAdminSchemes(token, {
            ...schemeFilters,
            q: debouncedSchemeQ,
          });
          setSchemes(res.data || []);
          loadedTabsRef.current.schemes = true;
          setLoadedTabs((prev) => ({ ...prev, schemes: true }));
        } else if (targetTab === 'providers') {
          const res = await fetchAdminProviders(token, {
            ...providerFilters,
            q: debouncedProviderQ,
          });
          setProviders(res.data || []);
          loadedTabsRef.current.providers = true;
          setLoadedTabs((prev) => ({ ...prev, providers: true }));
        } else if (targetTab === 'referrals') {
          const res = await fetchAdminReferrals(token, { limit: 30 });
          setReferrals(res.data || []);
          loadedTabsRef.current.referrals = true;
          setLoadedTabs((prev) => ({ ...prev, referrals: true }));
        } else if (targetTab === 'audit') {
          const res = await fetchAdminAuditLogs(token, { limit: 30 });
          setAuditLogs(res.data || []);
          loadedTabsRef.current.audit = true;
          setLoadedTabs((prev) => ({ ...prev, audit: true }));
        } else if (targetTab === 'feedback') {
          const res = await fetchFeedback(token, { limit: 30 });
          setBenefitFeedback(res.data || []);
          loadedTabsRef.current.feedback = true;
          setLoadedTabs((prev) => ({ ...prev, feedback: true }));
        }
      } catch (err) {
        setError(err.message || errorTitleRef.current);
      } finally {
        setLoading(false);
        setRefreshing(false);
      }
    },
    [
      activeTab,
      debouncedProviderQ,
      debouncedSchemeQ,
      providerFilters.active,
      providerFilters.category,
      providerFilters.locality,
      providerFilters.verificationStatus,
      schemeFilters.active,
      schemeFilters.category,
      schemeFilters.verificationStatus,
    ]
  );

  useEffect(() => {
    if (activeTab === 'schemes' || activeTab === 'providers' || !loadedTabsRef.current[activeTab]) {
      loadTabData({ silent: Boolean(loadedTabsRef.current[activeTab]), targetTab: activeTab });
    }
  }, [activeTab, loadTabData]);

  async function handleSaveScheme(payload) {
    setSaving(true);
    setFormError(null);
    setFeedback(null);
    try {
      const token = await getCurrentAccessToken();
      if (editingScheme === 'new') {
        await createAdminScheme(token, payload);
      } else {
        await updateAdminScheme(token, editingScheme.id, payload);
      }
      setEditingScheme(null);
      setFeedback(t.admin.schemeSaved);
      await loadTabData({ silent: true });
    } catch (err) {
      setFormError(err.message || t.admin.errorTitle);
    } finally {
      setSaving(false);
    }
  }

  async function handleToggleSchemeActive(scheme) {
    setFeedback(null);
    try {
      const token = await getCurrentAccessToken();
      await updateAdminScheme(token, scheme.id, { active: !scheme.active });
      setFeedback(t.admin.schemeSaved);
      await loadTabData({ silent: true });
    } catch (err) {
      setError(err.message || t.admin.errorTitle);
    }
  }

  async function handleAdminReferralAction(actionFn, successMsg = null) {
    setFeedback(null);
    try {
      const token = await getCurrentAccessToken();
      await actionFn(token);
      if (successMsg) setFeedback(successMsg);
      await loadTabData({ silent: true });
    } catch (err) {
      setError(err.message || t.admin.errorTitle);
    }
  }

  async function handleSaveProvider(payload) {
    setSaving(true);
    setFormError(null);
    setFeedback(null);
    try {
      const token = await getCurrentAccessToken();
      if (editingProvider === 'new') {
        await createAdminProvider(token, payload);
      } else {
        await updateAdminProvider(token, editingProvider.id, payload);
      }
      setEditingProvider(null);
      setFeedback(t.admin.providerSaved);
      await loadTabData({ silent: true });
    } catch (err) {
      setFormError(err.message || t.admin.errorTitle);
    } finally {
      setSaving(false);
    }
  }

  async function handleQuickProviderStatus(provider, verificationStatus) {
    setFeedback(null);
    try {
      const token = await getCurrentAccessToken();
      const body =
        verificationStatus === 'verified'
          ? { verificationStatus, isDemo: false }
          : { verificationStatus };
      await updateAdminProvider(token, provider.id, body);
      setFeedback(t.admin.providerSaved);
      await loadTabData({ silent: true });
    } catch (err) {
      setError(err.message || t.admin.errorTitle);
    }
  }

  const tabs = [
    { id: 'overview', label: t.admin.overviewTab },
    { id: 'schemes', label: t.admin.schemesTab },
    { id: 'providers', label: t.admin.providersTab },
    { id: 'referrals', label: t.admin.referralsTab },
    { id: 'feedback', label: t.admin.feedbackTab },
    { id: 'audit', label: t.admin.auditTab },
  ];

  return (
    <div className="space-y-6">
      <PageHeader
        title={t.admin.title}
        subtitle={t.admin.subtitle}
        action={
          <div className="flex items-center gap-3">
            {refreshing && <span className="text-xs text-muted">{t.common.loading}</span>}
            <Link
              to="/profile"
              className="rounded-md border border-borderline bg-surface px-3 py-1.5 text-xs font-semibold text-primary hover:border-primary"
            >
              {t.admin.editProfileLink}
            </Link>
          </div>
        }
      />

      {profile && (
        <section
          aria-label={t.admin.profileCardTitle}
          className="flex flex-wrap items-center justify-between gap-3 rounded-lg border border-primary/25 bg-surface p-4 text-sm"
        >
          <div className="space-y-0.5">
            <p className="text-xs font-semibold uppercase text-primary">
              {t.admin.profileCardTitle}
            </p>
            <p className="text-base font-bold text-ink">
              {profile.displayName || 'Mysuru Admin'}{' '}
              <span className="ml-2 rounded-full border border-borderline bg-page px-2 py-0.5 text-xs font-semibold text-ink">
                {profile.role || 'admin'}
              </span>
            </p>
            <p className="text-xs text-muted">
              {profile.email} · {profile.locality || profile.district || 'Mysuru'}
            </p>
          </div>
          <button
            type="button"
            onClick={() => setActiveTab('referrals')}
            className="rounded-md bg-primary px-3 py-1.5 text-xs font-semibold text-white hover:bg-primary-dark"
          >
            {t.admin.incomingQueueTitle} ({referrals.filter((r) => r.status === 'SENT').length})
          </button>
        </section>
      )}

      <nav aria-label={t.admin.title} className="flex flex-wrap gap-2 border-b border-borderline pb-3">
        {tabs.map((tab) => (
          <button
            key={tab.id}
            type="button"
            onClick={() => {
              setActiveTab(tab.id);
              setEditingScheme(null);
              setEditingProvider(null);
              setFormError(null);
            }}
            className={`rounded-md px-3 py-1.5 text-sm font-medium ${
              activeTab === tab.id
                ? 'bg-primary text-white'
                : 'border border-borderline bg-surface text-ink hover:bg-page'
            }`}
          >
            {tab.label}
          </button>
        ))}
      </nav>

      {feedback && (
        <p role="status" className="rounded-md border border-success/30 bg-success/10 p-3 text-sm text-success">
          {feedback}
        </p>
      )}

      {loading && !loadedTabs[activeTab] && <LoadingSkeleton count={2} />}

      {!loading && error && (
        <ErrorState
          title={t.admin.errorTitle}
          message={error}
          onRetry={() => loadTabData({ silent: false })}
          retryLabel={t.common.retry}
        />
      )}

      {!(loading && !loadedTabs.overview) && !error && activeTab === 'overview' && overview && (
        <div className="space-y-6">
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
            <StatCard label={t.admin.totalSchemes} value={overview.totalSchemes} />
            <StatCard label={t.admin.verifiedSchemes} value={overview.verifiedSchemes} />
            <StatCard label={t.admin.demoSchemes} value={overview.demoOrUnverifiedSchemes} />
            <StatCard label={t.admin.totalProviders} value={overview.totalProviders} />
            <StatCard label={t.admin.verifiedProviders} value={overview.verifiedProviders} />
            <StatCard label={t.admin.demoProviders} value={overview.demoProviders} />
            <StatCard label={t.admin.totalReferrals} value={overview.totalReferrals} />
            <StatCard label={t.admin.activeReferrals} value={overview.activeReferrals} />
            <StatCard label={t.admin.completedReferrals} value={overview.completedReferrals} />
          </div>

          <section className="space-y-3">
            <h2 className="text-lg font-semibold text-ink">{t.admin.incomingQueueTitle}</h2>
            {referrals.filter((r) => r.status === 'SENT' || r.status === 'ACCEPTED').length === 0 ? (
              <EmptyState title={t.admin.incomingQueueTitle} body={t.admin.noPendingRequests} />
            ) : (
              <div className="space-y-2">
                {referrals
                  .filter((r) => r.status === 'SENT' || r.status === 'ACCEPTED')
                  .map((ref) => (
                    <ReferralActionCard
                      key={ref.id}
                      refItem={ref}
                      t={t}
                      language={language}
                      onAction={handleAdminReferralAction}
                    />
                  ))}
              </div>
            )}
          </section>
        </div>
      )}

      {!(loading && !loadedTabs.schemes) && !error && activeTab === 'schemes' && (
        <div className="space-y-4">
          <div className="flex flex-wrap items-center justify-between gap-3 rounded-lg border border-borderline bg-surface p-4">
            <div className="flex flex-wrap gap-3">
              <input
                type="search"
                aria-label={t.admin.searchPlaceholder}
                placeholder={t.admin.searchPlaceholder}
                value={schemeFilters.q}
                onChange={(e) => setSchemeFilters((f) => ({ ...f, q: e.target.value }))}
                className="rounded-md border border-borderline bg-page px-3 py-1.5 text-sm"
              />
              <select
                aria-label={t.admin.categoryLabel}
                value={schemeFilters.category}
                onChange={(e) => setSchemeFilters((f) => ({ ...f, category: e.target.value }))}
                className="rounded-md border border-borderline bg-page px-3 py-1.5 text-sm"
              >
                <option value="">{t.admin.allCategories}</option>
                <option value="food">{t.categories.food}</option>
                <option value="medicine">{t.categories.medicine}</option>
                <option value="education">{t.categories.education}</option>
                <option value="housing">{t.categories.housing}</option>
                <option value="pensions">{t.categories.pensions}</option>
              </select>
              <select
                aria-label={t.admin.verificationStatusLabel}
                value={schemeFilters.verificationStatus}
                onChange={(e) =>
                  setSchemeFilters((f) => ({ ...f, verificationStatus: e.target.value }))
                }
                className="rounded-md border border-borderline bg-page px-3 py-1.5 text-sm"
              >
                <option value="">{t.admin.allStatuses}</option>
                <option value="verified">verified</option>
                <option value="needs_review">needs_review</option>
                <option value="inactive">inactive</option>
              </select>
              <select
                aria-label={t.admin.statusLabel}
                value={schemeFilters.active}
                onChange={(e) => setSchemeFilters((f) => ({ ...f, active: e.target.value }))}
                className="rounded-md border border-borderline bg-page px-3 py-1.5 text-sm"
              >
                <option value="">{t.admin.allActive}</option>
                <option value="true">{t.admin.activeOnly}</option>
                <option value="false">{t.admin.inactiveOnly}</option>
              </select>
            </div>
            <button
              type="button"
              onClick={() => {
                setEditingScheme('new');
                setFormError(null);
              }}
              className="rounded-md bg-primary px-4 py-2 text-sm font-semibold text-white hover:bg-primary-dark"
            >
              {t.admin.addScheme}
            </button>
          </div>

          {editingScheme && (
            <AdminSchemeForm
              initial={editingScheme === 'new' ? null : editingScheme}
              saving={saving}
              error={formError}
              onSave={handleSaveScheme}
              onCancel={() => {
                setEditingScheme(null);
                setFormError(null);
              }}
            />
          )}

          {schemes.length === 0 ? (
            <EmptyState title={t.admin.noRecords} />
          ) : (
            <div className="space-y-3">
              {schemes.map((scheme) => (
                <article
                  key={scheme.id}
                  className="flex flex-wrap items-start justify-between gap-4 rounded-lg border border-borderline bg-surface p-4"
                >
                  <div className="space-y-1">
                    <div className="flex flex-wrap items-center gap-2">
                      <h3 className="text-base font-semibold text-ink">
                        {pickLocalized(scheme.name, language)}
                      </h3>
                      <VerificationBadge type="scheme" record={scheme} />
                      {!scheme.active && (
                        <span className="rounded bg-page px-2 py-0.5 text-xs text-muted border border-borderline">
                          {t.admin.inactiveOnly}
                        </span>
                      )}
                    </div>
                    <p className="text-xs text-muted">
                      {pickLocalized(scheme.department, language)} · {t.categories[scheme.category] || scheme.category}
                    </p>
                    <p className="text-xs text-muted">
                      {t.schemes.officialSource}: {scheme.sourceTitle} · {t.schemes.lastVerified}:{' '}
                      {formatVerificationDate(scheme.lastVerifiedAt)}
                    </p>
                  </div>
                  <div className="flex flex-wrap gap-2">
                    <button
                      type="button"
                      onClick={() => {
                        setEditingScheme(scheme);
                        setFormError(null);
                      }}
                      className="rounded-md border border-borderline bg-page px-3 py-1.5 text-xs font-medium text-ink hover:border-primary"
                    >
                      {t.admin.editScheme}
                    </button>
                    <button
                      type="button"
                      onClick={() => handleToggleSchemeActive(scheme)}
                      className="rounded-md border border-borderline bg-page px-3 py-1.5 text-xs font-medium text-ink hover:border-danger"
                    >
                      {scheme.active ? t.admin.deactivate : t.admin.reactivate}
                    </button>
                  </div>
                </article>
              ))}
            </div>
          )}
        </div>
      )}

      {!(loading && !loadedTabs.providers) && !error && activeTab === 'providers' && (
        <div className="space-y-4">
          <div className="flex flex-wrap items-center justify-between gap-3 rounded-lg border border-borderline bg-surface p-4">
            <div className="flex flex-wrap gap-3">
              <input
                type="search"
                aria-label={t.admin.searchPlaceholder}
                placeholder={t.admin.searchPlaceholder}
                value={providerFilters.q}
                onChange={(e) => setProviderFilters((f) => ({ ...f, q: e.target.value }))}
                className="rounded-md border border-borderline bg-page px-3 py-1.5 text-sm"
              />
              <select
                aria-label={t.admin.categoryLabel}
                value={providerFilters.category}
                onChange={(e) => setProviderFilters((f) => ({ ...f, category: e.target.value }))}
                className="rounded-md border border-borderline bg-page px-3 py-1.5 text-sm"
              >
                <option value="">{t.admin.allCategories}</option>
                <option value="food">{t.categories.food}</option>
                <option value="medicine">{t.categories.medicine}</option>
              </select>
              <select
                aria-label={t.admin.localityLabel}
                value={providerFilters.locality}
                onChange={(e) => setProviderFilters((f) => ({ ...f, locality: e.target.value }))}
                className="rounded-md border border-borderline bg-page px-3 py-1.5 text-sm"
              >
                <option value="">{t.providers.allLocalities}</option>
                {localities.map((loc) => (
                  <option key={loc} value={loc}>
                    {loc}
                  </option>
                ))}
              </select>
              <select
                aria-label={t.admin.verificationStatusLabel}
                value={providerFilters.verificationStatus}
                onChange={(e) =>
                  setProviderFilters((f) => ({ ...f, verificationStatus: e.target.value }))
                }
                className="rounded-md border border-borderline bg-page px-3 py-1.5 text-sm"
              >
                <option value="">{t.admin.allStatuses}</option>
                <option value="verified">verified</option>
                <option value="pending">pending</option>
                <option value="rejected">rejected</option>
              </select>
            </div>
            <button
              type="button"
              onClick={() => {
                setEditingProvider('new');
                setFormError(null);
              }}
              className="rounded-md bg-primary px-4 py-2 text-sm font-semibold text-white hover:bg-primary-dark"
            >
              {t.admin.addProvider}
            </button>
          </div>

          {editingProvider && (
            <AdminProviderForm
              initial={editingProvider === 'new' ? null : editingProvider}
              localities={localities}
              saving={saving}
              error={formError}
              onSave={handleSaveProvider}
              onCancel={() => {
                setEditingProvider(null);
                setFormError(null);
              }}
            />
          )}

          {providers.length === 0 ? (
            <EmptyState title={t.admin.noRecords} />
          ) : (
            <div className="space-y-3">
              {providers.map((provider) => (
                <article
                  key={provider.id}
                  className="flex flex-wrap items-start justify-between gap-4 rounded-lg border border-borderline bg-surface p-4"
                >
                  <div className="space-y-1">
                    <div className="flex flex-wrap items-center gap-2">
                      <h3 className="text-base font-semibold text-ink">
                        {pickLocalized(provider.name, language)}
                      </h3>
                      <VerificationBadge type="provider" record={provider} />
                    </div>
                    <p className="text-xs text-muted">
                      {provider.locality || provider.district} · {provider.address}
                    </p>
                    {(provider.verificationSource || provider.verificationNote) && (
                      <p className="text-xs text-muted">
                        {provider.verificationSource}
                        {provider.verificationSource && provider.verificationNote ? ' — ' : ''}
                        {provider.verificationNote}
                      </p>
                    )}
                  </div>
                  <div className="flex flex-wrap gap-2">
                    <button
                      type="button"
                      onClick={() => {
                        setEditingProvider(provider);
                        setFormError(null);
                      }}
                      className="rounded-md border border-borderline bg-page px-3 py-1.5 text-xs font-medium text-ink"
                    >
                      {t.admin.editProvider}
                    </button>
                    {!provider.isDemo && provider.verificationStatus !== 'verified' && (
                      <button
                        type="button"
                        onClick={() => handleQuickProviderStatus(provider, 'verified')}
                        className="rounded-md border border-success/40 bg-success/10 px-3 py-1.5 text-xs font-semibold text-success"
                      >
                        {t.admin.verifyAction}
                      </button>
                    )}
                    {provider.verificationStatus !== 'rejected' && (
                      <button
                        type="button"
                        onClick={() => handleQuickProviderStatus(provider, 'rejected')}
                        className="rounded-md border border-danger/40 bg-danger/10 px-3 py-1.5 text-xs font-semibold text-danger"
                      >
                        {t.admin.rejectAction}
                      </button>
                    )}
                  </div>
                </article>
              ))}
            </div>
          )}
        </div>
      )}

      {!(loading && !loadedTabs.referrals) && !error && activeTab === 'referrals' && (
        referrals.length === 0 ? (
          <EmptyState title={t.admin.noRecords} />
        ) : (
          <div className="space-y-2">
            {referrals.map((ref) => (
              <ReferralActionCard
                key={ref.id}
                refItem={ref}
                t={t}
                language={language}
                onAction={handleAdminReferralAction}
              />
            ))}
          </div>
        )
      )}

      {!(loading && !loadedTabs.audit) && !error && activeTab === 'audit' && (
        auditLogs.length === 0 ? (
          <EmptyState title={t.admin.noRecords} />
        ) : (
          <div className="space-y-2">
            {auditLogs.map((log) => (
              <div
                key={log.id}
                className="flex flex-wrap items-center justify-between gap-3 rounded-lg border border-borderline bg-surface p-3 text-xs"
              >
                <div>
                  <p className="font-semibold text-ink">{log.action}</p>
                  <p className="text-muted">
                    {t.admin.targetLabel}: {log.resourceType}/{log.resourceId || '—'} ·{' '}
                    {t.admin.actorLabel}: {log.actorId || 'system'}
                  </p>
                </div>
                <span className="text-muted">{formatVerificationDate(log.createdAt)}</span>
              </div>
            ))}
          </div>
        )
      )}

      {!(loading && !loadedTabs.feedback) && !error && activeTab === 'feedback' && (
        benefitFeedback.length === 0 ? (
          <EmptyState title={t.admin.noRecords} />
        ) : (
          <div className="space-y-2">
            {benefitFeedback.map((item) => (
              <div
                key={item.id}
                className="flex flex-wrap items-center justify-between gap-3 rounded-lg border border-borderline bg-surface p-3 text-xs"
              >
                <div>
                  <p className="font-semibold text-ink">
                    [{item.targetType}] {item.targetName}
                    {item.rating ? ` · ${item.rating}/5` : ''}
                  </p>
                  {item.comment && <p className="text-muted">{item.comment}</p>}
                  <p className="text-muted">{formatVerificationDate(item.createdAt)}</p>
                </div>
                <span className="rounded-full border border-borderline bg-page px-2.5 py-0.5 text-xs font-semibold text-ink">
                  {item.outcomeStatus}
                </span>
              </div>
            ))}
          </div>
        )
      )}
    </div>
  );
}
