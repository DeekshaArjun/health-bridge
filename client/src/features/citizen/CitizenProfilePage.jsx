import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import PageHeader from '../../components/PageHeader';
import { useAuth } from '../../hooks/useAuth';
import { useLanguage } from '../../hooks/useLanguage';
import { fetchCategories } from '../../lib/apiClient';

export default function CitizenProfilePage() {
  const { profile, saveProfile } = useAuth();
  const { t } = useLanguage();

  const [displayName, setDisplayName] = useState(profile?.displayName || '');
  const [preferredLanguage, setPreferredLanguage] = useState(profile?.preferredLanguage || 'en');
  const [locality, setLocality] = useState(profile?.locality || '');
  const [phone, setPhone] = useState(profile?.phone || '');
  const [localities, setLocalities] = useState([]);
  const [saving, setSaving] = useState(false);
  const [statusMessage, setStatusMessage] = useState(null);
  const [error, setError] = useState(null);

  useEffect(() => {
    setDisplayName(profile?.displayName || '');
    setPreferredLanguage(profile?.preferredLanguage || 'en');
    setLocality(profile?.locality || '');
    setPhone(profile?.phone || '');
  }, [profile]);

  useEffect(() => {
    fetchCategories()
      .then((res) => setLocalities(res.data?.localities || []))
      .catch(() => setLocalities([]));
  }, []);

  async function handleSubmit(e) {
    e.preventDefault();
    setSaving(true);
    setStatusMessage(null);
    setError(null);
    try {
      await saveProfile({
        displayName: displayName.trim(),
        preferredLanguage,
        locality: locality || null,
        phone: phone.trim() || null,
      });
      setStatusMessage(t.profile.saveSuccess);
    } catch (err) {
      setError(err.message || t.profile.saveError);
    } finally {
      setSaving(false);
    }
  }

  return (
    <div className="mx-auto max-w-xl space-y-6">
      <PageHeader title={t.profile.title} subtitle={t.profile.subtitle} />

      {profile?.role === 'admin' && (
        <div className="flex flex-wrap items-center justify-between gap-3 rounded-lg border border-primary/30 bg-surface p-4 text-sm">
          <div>
            <p className="font-semibold text-ink">{t.admin.profileCardTitle}</p>
            <p className="text-xs text-muted">{t.profile.adminShortcut}</p>
          </div>
          <Link
            to="/admin"
            className="rounded-md bg-primary px-3 py-1.5 text-xs font-semibold text-white hover:bg-primary-dark"
          >
            {t.nav.adminPortal} →
          </Link>
        </div>
      )}

      {statusMessage && (
        <div role="status" className="rounded-md border border-success/30 bg-success/10 p-3 text-sm font-medium text-success">
          {statusMessage}
        </div>
      )}

      {error && (
        <div role="alert" className="rounded-md border border-danger/30 bg-danger/10 p-3 text-sm text-danger">
          {error}
        </div>
      )}

      <form onSubmit={handleSubmit} className="space-y-4 rounded-lg border border-borderline bg-surface p-6">
        <div className="grid gap-4 sm:grid-cols-2">
          <div>
            <label htmlFor="profile-email" className="block text-sm font-medium text-ink">
              {t.profile.emailLabel}
            </label>
            <input
              id="profile-email"
              type="text"
              readOnly
              value={profile?.email || ''}
              className="mt-1 w-full rounded-md border border-borderline bg-page px-3 py-2 text-sm text-muted"
            />
          </div>

          <div>
            <label htmlFor="profile-role" className="block text-sm font-medium text-ink">
              {t.profile.roleLabel}
            </label>
            <input
              id="profile-role"
              type="text"
              readOnly
              value={profile?.role || ''}
              className="mt-1 w-full rounded-md border border-borderline bg-page px-3 py-2 text-sm text-muted"
            />
          </div>
        </div>

        <div>
          <label htmlFor="profile-district" className="block text-sm font-medium text-ink">
            {t.profile.districtLabel}
          </label>
          <input
            id="profile-district"
            type="text"
            readOnly
            value={profile?.district || 'Mysuru'}
            className="mt-1 w-full rounded-md border border-borderline bg-page px-3 py-2 text-sm text-muted"
          />
        </div>

        <div>
          <label htmlFor="profile-name" className="block text-sm font-medium text-ink">
            {t.profile.displayNameLabel}
          </label>
          <input
            id="profile-name"
            type="text"
            required
            maxLength={80}
            value={displayName}
            onChange={(e) => setDisplayName(e.target.value)}
            className="mt-1 w-full rounded-md border border-borderline bg-surface px-3 py-2 text-sm text-ink"
          />
        </div>

        <div>
          <label htmlFor="profile-language" className="block text-sm font-medium text-ink">
            {t.profile.languageLabel}
          </label>
          <select
            id="profile-language"
            value={preferredLanguage}
            onChange={(e) => setPreferredLanguage(e.target.value)}
            className="mt-1 w-full rounded-md border border-borderline bg-surface px-3 py-2 text-sm text-ink"
          >
            <option value="en">{t.language.english}</option>
            <option value="kn">{t.language.kannada}</option>
          </select>
        </div>

        <div>
          <label htmlFor="profile-locality" className="block text-sm font-medium text-ink">
            {t.profile.localityLabel}
          </label>
          <select
            id="profile-locality"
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

        <div>
          <label htmlFor="profile-phone" className="block text-sm font-medium text-ink">
            {t.profile.phoneLabel}
          </label>
          <input
            id="profile-phone"
            type="tel"
            maxLength={20}
            value={phone}
            onChange={(e) => setPhone(e.target.value)}
            className="mt-1 w-full rounded-md border border-borderline bg-surface px-3 py-2 text-sm text-ink"
          />
        </div>

        <button
          type="submit"
          disabled={saving}
          className="rounded-md bg-primary px-5 py-2.5 text-sm font-semibold text-white hover:bg-primary-dark disabled:cursor-not-allowed disabled:opacity-60"
        >
          {saving ? t.profile.saving : t.profile.saveButton}
        </button>
      </form>
    </div>
  );
}
