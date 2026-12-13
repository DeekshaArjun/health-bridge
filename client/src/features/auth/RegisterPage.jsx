import { useEffect, useState } from 'react';
import { Link, Navigate, useNavigate } from 'react-router-dom';
import PageHeader from '../../components/PageHeader';
import { getHomeRouteForRole, useAuth } from '../../hooks/useAuth';
import { useLanguage } from '../../hooks/useLanguage';
import { fetchCategories } from '../../lib/apiClient';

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

export default function RegisterPage() {
  const { t, language } = useLanguage();
  const { isAuthenticated, role, isConfigured, register } = useAuth();
  const navigate = useNavigate();

  const [accountType, setAccountType] = useState('citizen');
  const [displayName, setDisplayName] = useState('');
  const [email, setEmail] = useState('');
  const [preferredLanguage, setPreferredLanguage] = useState(language === 'kn' ? 'kn' : 'en');
  const [locality, setLocality] = useState('');
  const [localities, setLocalities] = useState(DEFAULT_LOCALITIES);
  const [password, setPassword] = useState('');
  const [confirmPassword, setConfirmPassword] = useState('');
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState(null);

  useEffect(() => {
    fetchCategories()
      .then((res) => {
        if (Array.isArray(res?.data?.localities) && res.data.localities.length > 0) {
          setLocalities(res.data.localities);
        }
      })
      .catch(() => {});
  }, []);

  if (isAuthenticated && role) {
    return <Navigate to={getHomeRouteForRole(role)} replace />;
  }

  async function handleSubmit(e) {
    e.preventDefault();
    setError(null);

    if (!displayName.trim()) {
      setError(t.auth.nameRequired);
      return;
    }
    if (password.length < 6) {
      setError(t.auth.passwordTooShort);
      return;
    }
    if (password !== confirmPassword) {
      setError(t.auth.passwordMismatch);
      return;
    }

    setSubmitting(true);
    try {
      const result = await register({
        email: email.trim(),
        password,
        displayName: displayName.trim(),
        locality: locality || null,
        preferredLanguage,
        accountType,
      });
      navigate('/login', {
        replace: true,
        state: {
          registered: true,
          requiresEmailConfirmation: Boolean(result?.requiresEmailConfirmation),
          email: email.trim(),
          accountType,
        },
      });
    } catch (err) {
      setError(err.message || 'Registration failed.');
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <div className="mx-auto max-w-md space-y-6">
      <PageHeader title={t.auth.registerTitle} subtitle={t.auth.registerSubtitle} />

      {!isConfigured && (
        <div role="status" className="rounded-md border border-warning/30 bg-warning/10 p-4 text-sm text-ink">
          {t.auth.supabaseNotConfigured}
        </div>
      )}

      {error && (
        <div role="alert" className="rounded-md border border-danger/30 bg-danger/10 p-3 text-sm text-danger">
          {error}
        </div>
      )}

      <form onSubmit={handleSubmit} className="space-y-4 rounded-lg border border-borderline bg-surface p-6">
        <div>
          <span className="block text-sm font-medium text-ink">{t.auth.accountTypeLabel}</span>
          <div
            role="group"
            aria-label={t.auth.accountTypeLabel}
            className="mt-1 grid grid-cols-2 gap-1 rounded-md border border-borderline bg-page p-1"
          >
            <button
              type="button"
              aria-pressed={accountType === 'citizen'}
              onClick={() => {
                setAccountType('citizen');
                setError(null);
              }}
              className={`rounded px-3 py-2 text-sm font-semibold transition-colors ${
                accountType === 'citizen'
                  ? 'bg-primary text-white shadow-sm'
                  : 'text-ink hover:bg-surface'
              }`}
            >
              {t.auth.accountTypeCitizen}
            </button>
            <button
              type="button"
              aria-pressed={accountType === 'admin'}
              onClick={() => {
                setAccountType('admin');
                setError(null);
              }}
              className={`rounded px-3 py-2 text-sm font-semibold transition-colors ${
                accountType === 'admin'
                  ? 'bg-primary text-white shadow-sm'
                  : 'text-ink hover:bg-surface'
              }`}
            >
              {t.auth.accountTypeAdmin}
            </button>
          </div>
        </div>

        <div>
          <label htmlFor="register-name" className="block text-sm font-medium text-ink">
            {t.auth.displayName}
          </label>
          <input
            id="register-name"
            type="text"
            required
            autoComplete="name"
            value={displayName}
            onChange={(e) => setDisplayName(e.target.value)}
            className="mt-1 w-full rounded-md border border-borderline bg-surface px-3 py-2 text-sm text-ink"
          />
        </div>

        <div>
          <label htmlFor="register-email" className="block text-sm font-medium text-ink">
            {t.auth.email}
          </label>
          <input
            id="register-email"
            type="email"
            required
            autoComplete="email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            className="mt-1 w-full rounded-md border border-borderline bg-surface px-3 py-2 text-sm text-ink"
          />
        </div>

        <div className="grid gap-4 sm:grid-cols-2">
          <div>
            <label htmlFor="register-language" className="block text-sm font-medium text-ink">
              {t.profile.languageLabel}
            </label>
            <select
              id="register-language"
              value={preferredLanguage}
              onChange={(e) => setPreferredLanguage(e.target.value)}
              className="mt-1 w-full rounded-md border border-borderline bg-surface px-3 py-2 text-sm text-ink"
            >
              <option value="en">{t.language.english}</option>
              <option value="kn">{t.language.kannada}</option>
            </select>
          </div>

          <div>
            <label htmlFor="register-locality" className="block text-sm font-medium text-ink">
              {t.profile.localityLabel}
            </label>
            <select
              id="register-locality"
              value={locality}
              onChange={(e) => setLocality(e.target.value)}
              className="mt-1 w-full rounded-md border border-borderline bg-surface px-3 py-2 text-sm text-ink"
            >
              <option value="">{t.profile.selectLocality}</option>
              {localities.map((loc) => (
                <option key={loc} value={loc}>
                  {loc}
                </option>
              ))}
            </select>
          </div>
        </div>

        <div>
          <label htmlFor="register-password" className="block text-sm font-medium text-ink">
            {t.auth.password}
          </label>
          <input
            id="register-password"
            type="password"
            required
            minLength={6}
            autoComplete="new-password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            className="mt-1 w-full rounded-md border border-borderline bg-surface px-3 py-2 text-sm text-ink"
          />
        </div>

        <div>
          <label htmlFor="register-confirm-password" className="block text-sm font-medium text-ink">
            {t.auth.confirmPassword}
          </label>
          <input
            id="register-confirm-password"
            type="password"
            required
            minLength={6}
            autoComplete="new-password"
            value={confirmPassword}
            onChange={(e) => setConfirmPassword(e.target.value)}
            className="mt-1 w-full rounded-md border border-borderline bg-surface px-3 py-2 text-sm text-ink"
          />
        </div>

        <button
          type="submit"
          disabled={submitting || !isConfigured}
          className="w-full rounded-md bg-primary px-4 py-2.5 text-sm font-semibold text-white hover:bg-primary-dark disabled:cursor-not-allowed disabled:opacity-60"
        >
          {submitting
            ? t.auth.registering
            : accountType === 'admin'
              ? t.auth.registerAdminButton
              : t.auth.registerButton}
        </button>

        <p className="text-center text-sm text-muted">
          {t.auth.haveAccount}{' '}
          <Link to="/login" className="font-semibold text-primary hover:underline">
            {t.nav.signIn}
          </Link>
        </p>
      </form>
    </div>
  );
}
