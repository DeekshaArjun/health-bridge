import { Link, NavLink, useNavigate } from 'react-router-dom';
import { useAuth } from '../hooks/useAuth';
import { useLanguage } from '../hooks/useLanguage';
import LanguageSwitcher from './LanguageSwitcher';

function navLinkClass({ isActive }) {
  return `rounded px-2.5 py-1.5 text-sm font-medium transition-colors ${
    isActive
      ? 'bg-primary text-white'
      : 'text-primary hover:bg-page'
  }`;
}

export default function AppShell({ children }) {
  const { t } = useLanguage();
  const { isAuthenticated, role, logout } = useAuth();
  const navigate = useNavigate();

  async function handleLogout() {
    await logout();
    navigate('/');
  }

  return (
    <div className="min-h-screen flex flex-col bg-page text-ink">
      <header className="border-b border-borderline bg-surface">
        <div className="mx-auto flex max-w-5xl flex-wrap items-center justify-between gap-3 px-4 py-3">
          <Link to="/" className="flex flex-col">
            <span className="text-lg font-bold text-primary leading-tight">
              {t.appName}
            </span>
            <span className="text-xs text-muted">{t.regionBadge}</span>
          </Link>

          <nav aria-label="Primary navigation" className="flex flex-wrap items-center gap-2">
            <NavLink to="/" end className={navLinkClass}>
              {t.nav.home}
            </NavLink>
            <NavLink to="/schemes" className={navLinkClass}>
              {t.nav.schemes}
            </NavLink>
            <NavLink to="/providers" className={navLinkClass}>
              {t.nav.providers}
            </NavLink>

            {isAuthenticated && role === 'citizen' && (
              <>
                <NavLink to="/dashboard" className={navLinkClass}>
                  {t.nav.dashboard}
                </NavLink>
                <NavLink to="/assess" className={navLinkClass}>
                  {t.nav.assess}
                </NavLink>
                <NavLink to="/consents" className={navLinkClass}>
                  {t.nav.consents}
                </NavLink>
              </>
            )}
            {isAuthenticated && role === 'provider' && (
              <NavLink to="/provider" className={navLinkClass}>
                {t.nav.providerPortal}
              </NavLink>
            )}
            {isAuthenticated && role === 'health_worker' && (
              <>
                <NavLink to="/worker" className={navLinkClass}>
                  {t.nav.workerPortal}
                </NavLink>
                <NavLink to="/assess" className={navLinkClass}>
                  {t.nav.assess}
                </NavLink>
              </>
            )}
            {isAuthenticated && role === 'admin' && (
              <NavLink to="/admin" className={navLinkClass}>
                {t.nav.adminPortal}
              </NavLink>
            )}

            {isAuthenticated ? (
              <>
                <NavLink to="/profile" className={navLinkClass}>
                  {t.nav.profile}
                </NavLink>
                <button
                  type="button"
                  onClick={handleLogout}
                  className="rounded border border-borderline bg-page px-2.5 py-1.5 text-sm font-medium text-ink hover:bg-borderline/40"
                >
                  {t.nav.signOut}
                </button>
              </>
            ) : (
              <>
                <NavLink to="/login" className={navLinkClass}>
                  {t.nav.signIn}
                </NavLink>
                <NavLink
                  to="/register"
                  className="rounded border border-primary px-2.5 py-1.5 text-sm font-medium text-primary hover:bg-primary/5"
                >
                  {t.nav.register}
                </NavLink>
              </>
            )}

            <LanguageSwitcher />
          </nav>
        </div>
      </header>

      <main className="mx-auto w-full max-w-5xl flex-1 px-4 py-6 sm:py-8">
        {children}
      </main>

      <footer className="border-t border-borderline bg-surface">
        <div className="mx-auto flex max-w-5xl flex-col gap-1 px-4 py-4 text-sm text-muted sm:flex-row sm:items-center sm:justify-between">
          <span>
            {t.appName} — {t.tagline}
          </span>
          <span>{t.footer.privacy}</span>
        </div>
      </footer>
    </div>
  );
}
