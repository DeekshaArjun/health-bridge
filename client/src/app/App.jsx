import { Navigate, Route, Routes } from 'react-router-dom';
import AppShell from '../components/AppShell';
import ProtectedRoute from '../components/ProtectedRoute';
import LoginPage from '../features/auth/LoginPage';
import RegisterPage from '../features/auth/RegisterPage';
import CitizenDashboard from '../features/citizen/CitizenDashboard';
import CitizenProfilePage from '../features/citizen/CitizenProfilePage';
import LandingPage from '../features/landing/LandingPage';
import ProviderDetailPage from '../features/providers/ProviderDetailPage';
import ProvidersPage from '../features/providers/ProvidersPage';
import ConsentsPage from '../features/referrals/ConsentsPage';
import ReferralConsentPage from '../features/referrals/ReferralConsentPage';
import ReferralDetailPage from '../features/referrals/ReferralDetailPage';
import AdminDashboard from '../features/roles/AdminDashboard';
import ProviderDashboard from '../features/roles/ProviderDashboard';
import WorkerDashboard from '../features/roles/WorkerDashboard';
import SchemeDetailPage from '../features/schemes/SchemeDetailPage';
import SchemesPage from '../features/schemes/SchemesPage';
import NeedDetailPage from '../features/screening/NeedDetailPage';
import NeedsAssessmentPage from '../features/screening/NeedsAssessmentPage';

export default function App() {
  return (
    <AppShell>
      <Routes>
        {/* Public routes (no login required) */}
        <Route path="/" element={<LandingPage />} />
        <Route path="/schemes" element={<SchemesPage />} />
        <Route path="/schemes/:schemeId" element={<SchemeDetailPage />} />
        <Route path="/providers" element={<ProvidersPage />} />
        <Route path="/providers/:providerId" element={<ProviderDetailPage />} />
        <Route path="/login" element={<LoginPage />} />
        <Route path="/register" element={<RegisterPage />} />

        {/* Protected citizen & worker screening / matching routes */}
        <Route
          path="/dashboard"
          element={
            <ProtectedRoute allowedRoles={['citizen']}>
              <CitizenDashboard />
            </ProtectedRoute>
          }
        />
        <Route
          path="/assess"
          element={
            <ProtectedRoute allowedRoles={['citizen', 'health_worker']}>
              <NeedsAssessmentPage />
            </ProtectedRoute>
          }
        />
        <Route
          path="/needs/:needId"
          element={
            <ProtectedRoute allowedRoles={['citizen', 'health_worker', 'admin']}>
              <NeedDetailPage />
            </ProtectedRoute>
          }
        />
        <Route
          path="/consents"
          element={
            <ProtectedRoute allowedRoles={['citizen']}>
              <ConsentsPage />
            </ProtectedRoute>
          }
        />
        <Route
          path="/referrals/new"
          element={
            <ProtectedRoute allowedRoles={['citizen', 'health_worker']}>
              <ReferralConsentPage />
            </ProtectedRoute>
          }
        />
        <Route
          path="/referrals/:referralId"
          element={
            <ProtectedRoute allowedRoles={['citizen', 'provider', 'health_worker', 'admin']}>
              <ReferralDetailPage />
            </ProtectedRoute>
          }
        />
        <Route
          path="/profile"
          element={
            <ProtectedRoute>
              <CitizenProfilePage />
            </ProtectedRoute>
          }
        />

        {/* Role portals */}
        <Route
          path="/provider"
          element={
            <ProtectedRoute allowedRoles={['provider']}>
              <ProviderDashboard />
            </ProtectedRoute>
          }
        />
        <Route
          path="/worker"
          element={
            <ProtectedRoute allowedRoles={['health_worker']}>
              <WorkerDashboard />
            </ProtectedRoute>
          }
        />
        <Route
          path="/admin"
          element={
            <ProtectedRoute allowedRoles={['admin']}>
              <AdminDashboard />
            </ProtectedRoute>
          }
        />

        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </AppShell>
  );
}
