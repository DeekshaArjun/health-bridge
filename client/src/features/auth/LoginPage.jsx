import { useState } from 'react';
import { Link, Navigate, useLocation, useNavigate } from 'react-router-dom';
import PageHeader from '../../components/PageHeader';
import { getHomeRouteForRole, useAuth } from '../../hooks/useAuth';
import { useLanguage } from '../../hooks/useLanguage';

export default function LoginPage() {
  const { t } = useLanguage();
  const { isAuthenticated, role, isConfigured, login, logout, authError } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();

  const [loginRoleTab, setLoginRoleTab] = useState(
    location.state?.accountType === 'admin' ? 'admin' : 'user'
  );
  const [email, setEmail] = useState(location.state?.email || '');
  const [password, setPassword] = useState('');
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState(null);
  const registeredState = Boolean(location.state?.registered);
  const requiresEmailConfirmation = Boolean(location.state?.requiresEmailConfirmation);

  if (isAuthenticated && role) {
    return <Navigate to={getHomeRouteForRole(role)} replace />;
  }

  function handleSelectRoleTab(nextRole) {
    setLoginRoleTab(nextRole);
    setError(null);
  }

  async function handleSubmit(e) {
    e.preventDefault();
    setError(null);
    setSubmitting(true);
    try {
      const result = await login({ email: email.trim(), password });
      const actualRole = result?.profile?.role;

      if (loginRoleTab === 'admin' && actualRole !== 'admin') {
        await logout();
        setError(t.auth.notAdminAccountError);
        return;
      }

      const redirectTo =
        location.state?.from || getHomeRouteForRole(actualRole);
      navigate(redirectTo, { replace: true });
    } catch (err) {
      setError(err.message || 'Sign-in failed.');
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <div className="mx-auto max-w-md space-y-6">
      <PageHeader
        title={t.auth.loginTitle}
        subtitle={loginRoleTab === 'admin' ? t.auth.adminTabSubtitle : t.auth.loginSubtitle}
      />

      {!isConfigured && (
        <div role="status" className="rounded-md border border-warning/30 bg-warning/10 p-4 text-sm text-ink">
          {t.auth.supabaseNotConfigured}
        </div>
      )}

      {registeredState && (
        <div role="status" className="rounded-md border border-success/30 bg-success/10 p-4 text-sm text-success">
          {requiresEmailConfirmation
            ? t.auth.registerConfirmEmailSuccess
            : t.auth.registerSavedSuccess}
        </div>
      )}

      {(error || authError) && (
        <div role="alert" className="rounded-md border border-danger/30 bg-danger/10 p-3 text-sm text-danger">
          {error || authError}
        </div>
      )}

      <form onSubmit={handleSubmit} className="space-y-4 rounded-lg border border-borderline bg-surface p-6">
        <div>
          <span className="block text-sm font-medium text-ink">{t.auth.signInAsLabel}</span>
          <div
            role="group"
            aria-label={t.auth.signInAsLabel}
            className="mt-1 grid grid-cols-2 gap-1 rounded-md border border-borderline bg-canvas p-1"
          >
            <button
              type="button"
              aria-pressed={loginRoleTab === 'user'}
              onClick={() => handleSelectRoleTab('user')}
              className={`rounded px-3 py-2 text-sm font-semibold transition-colors ${
                loginRoleTab === 'user'
                  ? 'bg-primary text-white shadow-sm'
                  : 'text-ink hover:bg-surface'
              }`}
            >
              {t.auth.roleUserTab}
            </button>
            <button
              type="button"
              aria-pressed={loginRoleTab === 'admin'}
              onClick={() => handleSelectRoleTab('admin')}
              className={`rounded px-3 py-2 text-sm font-semibold transition-colors ${
                loginRoleTab === 'admin'
                  ? 'bg-primary text-white shadow-sm'
                  : 'text-ink hover:bg-surface'
              }`}
            >
              {t.auth.roleAdminTab}
            </button>
          </div>
        </div>

        <div>
          <label htmlFor="login-email" className="block text-sm font-medium text-ink">
            {t.auth.email}
          </label>
          <input
            id="login-email"
            type="email"
            required
            autoComplete="email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            className="mt-1 w-full rounded-md border border-borderline bg-surface px-3 py-2 text-sm text-ink"
          />
        </div>

        <div>
          <label htmlFor="login-password" className="block text-sm font-medium text-ink">
            {t.auth.password}
          </label>
          <input
            id="login-password"
            type="password"
            required
            autoComplete="current-password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            className="mt-1 w-full rounded-md border border-borderline bg-surface px-3 py-2 text-sm text-ink"
          />
        </div>

        <button
          type="submit"
          disabled={submitting || !isConfigured}
          className="w-full rounded-md bg-primary px-4 py-2.5 text-sm font-semibold text-white hover:bg-primary-dark disabled:cursor-not-allowed disabled:opacity-60"
        >
          {submitting ? t.auth.signingIn : t.auth.signInButton}
        </button>

        {loginRoleTab === 'user' ? (
          <p className="text-center text-sm text-muted">
            {t.auth.noAccount}{' '}
            <Link to="/register" className="font-semibold text-primary hover:underline">
              {t.nav.register}
            </Link>
          </p>
        ) : (
          <p className="text-center text-xs text-muted">{t.auth.adminProvisionedNote}</p>
        )}
      </form>
    </div>
  );
}
