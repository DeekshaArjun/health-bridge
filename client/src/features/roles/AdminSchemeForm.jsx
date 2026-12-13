import { useState } from 'react';
import { useLanguage } from '../../hooks/useLanguage';

const SCHEME_CATEGORIES = ['food', 'medicine', 'education', 'housing', 'pensions'];
const SCHEME_STATUSES = ['verified', 'needs_review', 'inactive'];
const SCHEME_COVERAGES = ['district', 'state', 'national'];

function buildInitialSchemeState(initial) {
  return {
    nameEn: initial?.name?.en || '',
    nameKn: initial?.name?.kn || '',
    departmentEn: initial?.department?.en || '',
    departmentKn: initial?.department?.kn || '',
    descriptionEn: initial?.description?.en || '',
    descriptionKn: initial?.description?.kn || '',
    category: initial?.category || 'food',
    verificationStatus: initial?.verificationStatus || 'needs_review',
    coverage: initial?.coverage || 'district',
    isDemo: initial ? Boolean(initial.isDemo) : true,
    active: initial ? Boolean(initial.active) : true,
    sourceTitle: initial?.sourceTitle || '',
    officialUrl: initial?.officialUrl || 'https://',
    authoritativeCriteriaText: initial?.authoritativeCriteriaText || '',
  };
}

export default function AdminSchemeForm({ initial, saving, error, onSave, onCancel }) {
  const { t } = useLanguage();
  const [form, setForm] = useState(() => buildInitialSchemeState(initial));

  function updateField(field, value) {
    setForm((prev) => {
      const next = { ...prev, [field]: value };
      if (field === 'isDemo' && value && next.verificationStatus === 'verified') {
        next.verificationStatus = 'needs_review';
      }
      if (field === 'verificationStatus' && value === 'verified' && next.isDemo) {
        next.isDemo = false;
      }
      return next;
    });
  }

  function handleSubmit(event) {
    event.preventDefault();
    onSave({
      name: { en: form.nameEn.trim(), kn: form.nameKn.trim() || form.nameEn.trim() },
      department: {
        en: form.departmentEn.trim(),
        kn: form.departmentKn.trim() || form.departmentEn.trim(),
      },
      description: {
        en: form.descriptionEn.trim(),
        kn: form.descriptionKn.trim() || form.descriptionEn.trim(),
      },
      category: form.category,
      verificationStatus: form.verificationStatus,
      coverage: form.coverage,
      isDemo: form.isDemo,
      active: form.active,
      sourceTitle: form.sourceTitle.trim(),
      officialUrl: form.officialUrl.trim(),
      authoritativeCriteriaText: form.authoritativeCriteriaText.trim(),
    });
  }

  return (
    <form
      onSubmit={handleSubmit}
      className="space-y-4 rounded-lg border border-borderline bg-surface p-5 shadow-sm"
    >
      <div className="flex items-center justify-between">
        <h3 className="text-base font-semibold text-ink">
          {initial ? t.admin.editScheme : t.admin.addScheme}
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
          {t.admin.departmentEn}
          <input
            type="text"
            required
            value={form.departmentEn}
            onChange={(e) => updateField('departmentEn', e.target.value)}
            className="mt-1 w-full rounded-md border border-borderline bg-page px-3 py-2 text-sm"
          />
        </label>
        <label className="block text-xs font-medium text-ink">
          {t.admin.departmentKn}
          <input
            type="text"
            value={form.departmentKn}
            onChange={(e) => updateField('departmentKn', e.target.value)}
            className="mt-1 w-full rounded-md border border-borderline bg-page px-3 py-2 text-sm"
          />
        </label>
        <label className="block text-xs font-medium text-ink">
          {t.admin.descriptionEn}
          <textarea
            rows={2}
            required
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

      <div className="grid gap-4 sm:grid-cols-3">
        <label className="block text-xs font-medium text-ink">
          {t.admin.categoryLabel}
          <select
            value={form.category}
            onChange={(e) => updateField('category', e.target.value)}
            className="mt-1 w-full rounded-md border border-borderline bg-page px-3 py-2 text-sm"
          >
            {SCHEME_CATEGORIES.map((cat) => (
              <option key={cat} value={cat}>
                {t.categories[cat] || cat}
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
            {SCHEME_STATUSES.map((status) => (
              <option key={status} value={status} disabled={status === 'verified' && form.isDemo}>
                {status}
              </option>
            ))}
          </select>
        </label>

        <label className="block text-xs font-medium text-ink">
          {t.admin.coverageLabel}
          <select
            value={form.coverage}
            onChange={(e) => updateField('coverage', e.target.value)}
            className="mt-1 w-full rounded-md border border-borderline bg-page px-3 py-2 text-sm"
          >
            {SCHEME_COVERAGES.map((cov) => (
              <option key={cov} value={cov}>
                {cov}
              </option>
            ))}
          </select>
        </label>
      </div>

      <div className="grid gap-4 sm:grid-cols-2">
        <label className="block text-xs font-medium text-ink">
          {t.admin.sourceTitleLabel}
          <input
            type="text"
            required
            value={form.sourceTitle}
            onChange={(e) => updateField('sourceTitle', e.target.value)}
            className="mt-1 w-full rounded-md border border-borderline bg-page px-3 py-2 text-sm"
          />
        </label>
        <label className="block text-xs font-medium text-ink">
          {t.admin.officialUrlLabel}
          <input
            type="url"
            required
            value={form.officialUrl}
            onChange={(e) => updateField('officialUrl', e.target.value)}
            className="mt-1 w-full rounded-md border border-borderline bg-page px-3 py-2 text-sm"
          />
        </label>
      </div>

      <label className="block text-xs font-medium text-ink">
        {t.admin.authoritativeTextLabel}
        <textarea
          rows={2}
          required
          value={form.authoritativeCriteriaText}
          onChange={(e) => updateField('authoritativeCriteriaText', e.target.value)}
          className="mt-1 w-full rounded-md border border-borderline bg-page px-3 py-2 text-sm"
        />
      </label>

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
