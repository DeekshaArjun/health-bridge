import { Navigate, useLocation } from 'react-router-dom';
import { useAuth } from '../hooks/useAuth';
import { useLanguage } from '../hooks/useLanguage';
import LoadingSkeleton from './LoadingSkeleton';
import ErrorState from './ErrorState';

/**
 * UX-level route guard for authenticated and role-specific views.
 * Security is still enforced independently on every Flask API endpoint.
 */
export default function ProtectedRoute({ allowedRoles, children }) {
  const { isAuthenticated, role, authLoading } = useAuth();
  const { t } = useLanguage();
  const location = useLocation();

  if (authLoading) {
    return <LoadingSkeleton count={2} />;
  }

  if (!isAuthenticated) {
    return <Navigate to="/login" state={{ from: location.pathname }} replace />;
  }

  if (allowedRoles && !allowedRoles.includes(role)) {
    return (
      <ErrorState
        title={t.common.accessDeniedTitle}
        message={t.common.accessDeniedBody}
      />
    );
  }

  return children;
}
