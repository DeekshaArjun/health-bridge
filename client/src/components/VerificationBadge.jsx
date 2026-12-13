import { useLanguage } from '../hooks/useLanguage';

/**
 * Displays verification status using both text, icon, and accessible contrast
 * (never relying on color alone). Never marks demo or unverified records as verified.
 */
export default function VerificationBadge({ type = 'scheme', record }) {
  const { t } = useLanguage();
  if (!record) return null;

  const isOfficiallyVerified =
    record.verificationStatus === 'verified' && record.isDemo === false;

  if (type === 'scheme') {
    return isOfficiallyVerified ? (
      <span className="inline-flex items-center gap-1.5 rounded-full border border-success/30 bg-success/10 px-2.5 py-0.5 text-xs font-semibold text-success">
        <span aria-hidden="true">✓</span>
        <span>{t.badges.schemeVerified}</span>
      </span>
    ) : (
      <span className="inline-flex items-center gap-1.5 rounded-full border border-warning/30 bg-warning/10 px-2.5 py-0.5 text-xs font-semibold text-warning">
        <span aria-hidden="true">!</span>
        <span>{t.badges.schemeDemo}</span>
      </span>
    );
  }

  if (isOfficiallyVerified) {
    return (
      <span className="inline-flex items-center gap-1.5 rounded-full border border-success/30 bg-success/10 px-2.5 py-0.5 text-xs font-semibold text-success">
        <span aria-hidden="true">✓</span>
        <span>{t.badges.providerVerified}</span>
      </span>
    );
  }

  const label = record.isDemo ? t.badges.providerDemo : t.badges.providerPending;
  return (
    <span className="inline-flex items-center gap-1.5 rounded-full border border-warning/30 bg-warning/10 px-2.5 py-0.5 text-xs font-semibold text-warning">
      <span aria-hidden="true">!</span>
      <span>{label}</span>
    </span>
  );
}
