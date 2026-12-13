import PageHeader from '../../components/PageHeader';
import { useAuth } from '../../hooks/useAuth';

export default function RolePortalPage({ title, description }) {
  const { profile } = useAuth();

  return (
    <div className="space-y-6">
      <PageHeader title={title} subtitle={description} />

      <div className="rounded-lg border border-borderline bg-surface p-6 space-y-2 text-sm">
        <p>
          <span className="font-semibold text-ink">Signed in as:</span>{' '}
          <span className="text-muted">{profile?.displayName}</span>
        </p>
        <p>
          <span className="font-semibold text-ink">Verified role:</span>{' '}
          <span className="rounded bg-page px-2 py-0.5 font-mono text-xs text-primary border border-borderline">
            {profile?.role}
          </span>
        </p>
        {profile?.providerId && (
          <p>
            <span className="font-semibold text-ink">Assigned Provider ID:</span>{' '}
            <span className="font-mono text-xs text-muted">{profile.providerId}</span>
          </p>
        )}
        <p className="pt-2 text-muted">
          Role-based access control is active. Operational workflows for this role will be enabled in the next batch.
        </p>
      </div>
    </div>
  );
}
