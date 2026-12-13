import { useState } from 'react';
import { useLanguage } from '../../hooks/useLanguage';

const CATEGORIES = ['food', 'medicine', 'education', 'housing', 'pensions'];
const VERIFICATION_STATUSES = ['verified', 'pending', 'rejected'];
const AVAILABILITY_STATUSES = ['available', 'unavailable', 'unknown'];

function buildInitialProviderState(initial) {
  return {
    nameEn: initial?.name?.en || '',
    nameKn: initial?.name?.kn || '',
    descriptionEn: initial?.description?.en || '',
    descriptionKn: initial?.description?.kn || '',
    categories: Array.isArray(initial?.categories) && initial.categories.length
      ? initial.categories
      : ['food'],
    locality: initial?.locality || '',
    address: initial?.address || '',
    contactMethod: initial?.contactMethod || '',
    availabilityStatus: initial?.availabilityStatus || 'unknown',
    verificationStatus: initial?.verificationStatus || 'pending',
    verificationSource: initial?.verificationSource || '',
    verificationNote: initial?.verificationNote || '',
    latitude: initial?.latitude ?? '',
    longitude: initial?.longitude ?? '',
    isDemo: initial ? Boolean(initial.isDemo) : true,
    active: initial ? Boolean(initial.active) : true,
  };
}

export default function AdminProviderForm({
  initial,
  localities = [],
  saving,
  error,
  onSave,
  onCancel,
}) {
  const { t } = useLanguage();
  const [form, setForm] = useState(() => buildInitialProviderState(initial));

  function updateField(field, value) {
    setForm((prev) => {
      const next = { ...prev, [field]: value };
      if (field === 'isDemo' && value && next.verificationStatus === 'verified') {
        next.verificationStatus = 'pending';
      }
      if (field === 'verificationStatus' && value === 'verified' && next.isDemo) {
        next.isDemo = false;
      }
      return next;
    });
  }

  function toggleCategory(cat) {
    setForm((prev) => {
      const exists = prev.categories.includes(cat);
      const nextCats = exists
        ? prev.categories.filter((c) => c !== cat)
        : [...prev.categories, cat];
      return { ...prev, categories: nextCats.length ? nextCats : [cat] };
    });
  }

  function handleSubmit(event) {
    event.preventDefault();
    const latNum = form.latitude === '' ? null : Number(form.latitude);
    const lngNum = form.longitude === '' ? null : Number(form.longitude);

    onSave({
      name: { en: form.nameEn.trim(), kn: form.nameKn.trim() || form.nameEn.trim() },
      description: {
        en: form.descriptionEn.trim(),
        kn: form.descriptionKn.trim() || form.descriptionEn.trim(),
      },
      categories: form.categories,
      district: 'Mysuru',
      locality: form.locality || null,
      address: form.address.trim(),
      contactMethod: form.contactMethod.trim() || null,
      availabilityStatus: form.availabilityStatus,
      verificationStatus: form.verificationStatus,
      verificationSource: form.verificationSource.trim() || null,
      verificationNote: form.verificationNote.trim() || null,
      latitude: Number.isFinite(latNum) ? latNum : null,
      longitude: Number.isFinite(lngNum) ? lngNum : null,
      isDemo: form.isDemo,
      active: form.active,
    });
  }

  return (
    <form
      onSubmit={handleSubmit}
      className="space-y-4 rounded-lg border border-borderline bg-surface p-5 shadow-sm"
    >
      <div className="flex items-center justify-between">
        <h3 className="text-base font-semibold text-ink">
          {initial ? t.admin.editProvider : t.admin.addProvider}
        </h3>
        <button
          type="button"
          onClick={onCancel}
          className="text-sm font-medium text-muted hover:text-ink"
        >
          {t.admin.cancel}
        </button>
      </div>

      {form.isDemo && (
        <p className="rounded border border-warning/30 bg-warning/10 p-2.5 text-xs text-ink">
          {t.admin.demoWarning}
        </p>
      )}

      {error && (
        <p role="alert" className="rounded border border-danger/30 bg-danger/10 p-2.5 text-xs text-danger">
          {error}
        </p>
      )}

      <div className="grid gap-4 sm:grid-cols-2">
        <label className="block text-xs font-medium text-ink">
          {t.admin.nameEn}
          <input
            type="text"
            required
            value={form.nameEn}
            onChange={(e) => updateField('nameEn', e.target.value)}
            className="mt-1 w-full rounded-md border border-borderline bg-page px-3 py-2 text-sm"
          />
        </label>
        <label className="block text-xs font-medium text-ink">
          {t.admin.nameKn}
          <input
            type="text"
            value={form.nameKn}
            onChange={(e) => updateField('nameKn', e.target.value)}
            className="mt-1 w-full rounded-md border border-borderline bg-page px-3 py-2 text-sm"
          />
        </label>
        <label className="block text-xs font-medium text-ink">
          {t.admin.descriptionEn}
          <textarea
            rows={2}
            value={form.descriptionEn}
            onChange={(e) => updateField('descriptionEn', e.target.value)}
            className="mt-1 w-full rounded-md border border-borderline bg-page px-3 py-2 text-sm"
          />
        </label>
        <label className="block text-xs font-medium text-ink">
          {t.admin.descriptionKn}
          <textarea
            rows={2}
            value={form.descriptionKn}
            onChange={(e) => updateField('descriptionKn', e.target.value)}
            className="mt-1 w-full rounded-md border border-borderline bg-page px-3 py-2 text-sm"
          />
        </label>
      </div>

      <div>
        <span className="block text-xs font-medium text-ink">{t.admin.categoryLabel}</span>
        <div className="mt-1.5 flex flex-wrap gap-3 text-xs text-ink">
          {CATEGORIES.map((cat) => (
            <label key={cat} className="inline-flex items-center gap-1.5">
              <input
                type="checkbox"
                checked={form.categories.includes(cat)}
                onChange={() => toggleCategory(cat)}
              />
              <span>{t.categories[cat] || cat}</span>
            </label>
          ))}
        </div>
      </div>

      <div className="grid gap-4 sm:grid-cols-3">
        <label className="block text-xs font-medium text-ink">
          {t.admin.localityLabel}
          <select
            value={form.locality}
            onChange={(e) => updateField('locality', e.target.value)}
            className="mt-1 w-full rounded-md border border-borderline bg-page px-3 py-2 text-sm"
          >
            <option value="">{t.profile.selectLocality}</option>
            {localities.map((loc) => (
              <option key={loc} value={loc}>
                {loc}
              </option>
            ))}
          </select>
        </label>

        <label className="block text-xs font-medium text-ink">
          {t.admin.availabilityLabel}
          <select
            value={form.availabilityStatus}
            onChange={(e) => updateField('availabilityStatus', e.target.value)}
            className="mt-1 w-full rounded-md border border-borderline bg-page px-3 py-2 text-sm"
          >
            {AVAILABILITY_STATUSES.map((status) => (
              <option key={status} value={status}>
                {status}
              </option>
            ))}
          </select>
        </label>

        <label className="block text-xs font-medium text-ink">
          {t.admin.verificationStatusLabel}
          <select
            value={form.verificationStatus}
            onChange={(e) => updateField('verificationStatus', e.target.value)}
            className="mt-1 w-full rounded-md border border-borderline bg-page px-3 py-2 text-sm"
          >
            {VERIFICATION_STATUSES.map((status) => (
              <option key={status} value={status} disabled={status === 'verified' && form.isDemo}>
                {status}
              </option>
            ))}
          </select>
        </label>
      </div>

      <div className="grid gap-4 sm:grid-cols-2">
        <label className="block text-xs font-medium text-ink">
          {t.admin.addressLabel}
          <input
            type="text"
            required
            value={form.address}
            onChange={(e) => updateField('address', e.target.value)}
            className="mt-1 w-full rounded-md border border-borderline bg-page px-3 py-2 text-sm"
          />
        </label>
        <label className="block text-xs font-medium text-ink">
          {t.admin.contactMethodLabel}
          <input
            type="text"
            value={form.contactMethod}
            onChange={(e) => updateField('contactMethod', e.target.value)}
            className="mt-1 w-full rounded-md border border-borderline bg-page px-3 py-2 text-sm"
          />
        </label>
        <label className="block text-xs font-medium text-ink">
          {t.admin.verificationSourceLabel}
          <input
            type="text"
            value={form.verificationSource}
            onChange={(e) => updateField('verificationSource', e.target.value)}
            className="mt-1 w-full rounded-md border border-borderline bg-page px-3 py-2 text-sm"
          />
        </label>
        <label className="block text-xs font-medium text-ink">
          {t.admin.verificationNoteLabel}
          <input
            type="text"
            value={form.verificationNote}
            onChange={(e) => updateField('verificationNote', e.target.value)}
            className="mt-1 w-full rounded-md border border-borderline bg-page px-3 py-2 text-sm"
          />
        </label>
        <label className="block text-xs font-medium text-ink">
          {t.admin.latitudeLabel}
          <input
            type="number"
            step="any"
            value={form.latitude}
            onChange={(e) => updateField('latitude', e.target.value)}
            className="mt-1 w-full rounded-md border border-borderline bg-page px-3 py-2 text-sm"
          />
        </label>
        <label className="block text-xs font-medium text-ink">
          {t.admin.longitudeLabel}
          <input
            type="number"
            step="any"
            value={form.longitude}
            onChange={(e) => updateField('longitude', e.target.value)}
            className="mt-1 w-full rounded-md border border-borderline bg-page px-3 py-2 text-sm"
          />
        </label>
      </div>

      <div className="flex flex-wrap gap-6 text-sm text-ink">
        <label className="inline-flex items-center gap-2">
          <input
            type="checkbox"
            checked={form.isDemo}
            onChange={(e) => updateField('isDemo', e.target.checked)}
          />
          <span>{t.admin.isDemoLabel}</span>
        </label>
        <label className="inline-flex items-center gap-2">
          <input
            type="checkbox"
            checked={form.active}
            onChange={(e) => updateField('active', e.target.checked)}
          />
          <span>{t.admin.activeLabel}</span>
        </label>
      </div>

      <div className="flex flex-wrap justify-end gap-3 pt-2">
        <button
          type="button"
          onClick={onCancel}
          className="rounded-md border border-borderline bg-page px-4 py-2 text-sm font-medium text-ink"
        >
          {t.admin.cancel}
        </button>
        <button
          type="submit"
          disabled={saving}
          className="rounded-md bg-primary px-4 py-2 text-sm font-semibold text-white hover:bg-primary-dark disabled:opacity-60"
        >
          {saving ? t.admin.saving : t.admin.save}
        </button>
      </div>
    </form>
  );
}
