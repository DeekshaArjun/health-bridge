import { useLanguage } from '../hooks/useLanguage';

export default function LanguageSwitcher() {
  const { language, setLanguage, t } = useLanguage();

  return (
    <div
      className="inline-flex items-center rounded-md border border-borderline bg-surface p-0.5"
      role="group"
      aria-label={t.language.label}
    >
      <button
        type="button"
        onClick={() => setLanguage('en')}
        aria-pressed={language === 'en'}
        className={`rounded px-2.5 py-1 text-sm font-medium transition-colors ${
          language === 'en'
            ? 'bg-primary text-white'
            : 'text-ink hover:bg-page'
        }`}
      >
        {t.language.english}
      </button>
      <button
        type="button"
        onClick={() => setLanguage('kn')}
        aria-pressed={language === 'kn'}
        className={`rounded px-2.5 py-1 text-sm font-medium transition-colors ${
          language === 'kn'
            ? 'bg-primary text-white'
            : 'text-ink hover:bg-page'
        }`}
      >
        {t.language.kannada}
      </button>
    </div>
  );
}
