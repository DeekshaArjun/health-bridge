import { useId, useState } from 'react';
import { Link } from 'react-router-dom';
import { useAuth } from '../hooks/useAuth';
import { useLanguage } from '../hooks/useLanguage';
import { explainWithAssistant } from '../lib/apiClient';
import { getCurrentAccessToken } from '../lib/supabase';

/**
 * Bounded plain-language explanation widget grounded strictly in approved/demo records.
 * Never predicts or grants eligibility and never provides medical diagnosis.
 */
export default function AssistantExplainBox({
  contextIds = [],
  defaultQuestion = '',
  compact = false,
}) {
  const { isAuthenticated } = useAuth();
  const { t, language } = useLanguage();
  const inputId = useId();
  const [question, setQuestion] = useState(defaultQuestion);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);

  const normalizedContextIds = Array.isArray(contextIds)
    ? contextIds.filter(Boolean)
    : [];

  async function handleExplain(event) {
    event.preventDefault();
    if (normalizedContextIds.length === 0) return;

    setLoading(true);
    setError(null);
    try {
      const token = await getCurrentAccessToken();
      const response = await explainWithAssistant(token, {
        language,
        question: question.trim(),
        contextIds: normalizedContextIds,
      });
      setResult(response.data);
    } catch (err) {
      setError(err.message || t.assistant.errorMessage);
    } finally {
      setLoading(false);
    }
  }

  return (
    <section
      aria-label={t.assistant.title}
      className={`rounded-lg border border-borderline bg-page ${compact ? 'p-4' : 'p-5'} space-y-3`}
    >
      <div className="flex flex-wrap items-start justify-between gap-2">
        <div>
          <h2 className="text-base font-semibold text-ink">{t.assistant.title}</h2>
          <p className="text-xs text-muted">{t.assistant.subtitle}</p>
        </div>
        {result && (
          <span className="inline-flex items-center rounded-full border border-borderline bg-surface px-2.5 py-0.5 text-xs font-medium text-muted">
            {result.mode === 'llm' ? t.assistant.modeLlm : t.assistant.modeFallback}
          </span>
        )}
      </div>

      {!isAuthenticated ? (
        <div className="flex flex-wrap items-center justify-between gap-3 rounded-md border border-borderline bg-surface p-3 text-sm">
          <p className="text-muted">{t.assistant.signInNotice}</p>
          <Link
            to="/login"
            className="rounded-md bg-primary px-3 py-1.5 text-xs font-semibold text-white hover:bg-primary-dark"
          >
            {t.assistant.signInLink}
          </Link>
        </div>
      ) : (
        <form onSubmit={handleExplain} className="space-y-3">
          <div>
            <label htmlFor={inputId} className="block text-xs font-medium text-ink">
              {t.assistant.questionLabel}
            </label>
            <div className="mt-1 flex flex-col gap-2 sm:flex-row">
              <input
                id={inputId}
                type="text"
                maxLength={400}
                value={question}
                onChange={(e) => setQuestion(e.target.value)}
                placeholder={t.assistant.questionPlaceholder}
                className="w-full rounded-md border border-borderline bg-surface px-3 py-2 text-sm text-ink focus:border-primary focus:outline-none"
              />
              <button
                type="submit"
                disabled={loading || normalizedContextIds.length === 0}
                className="shrink-0 rounded-md bg-secondary px-4 py-2 text-sm font-semibold text-white hover:opacity-95 disabled:cursor-not-allowed disabled:opacity-60"
              >
                {loading ? t.assistant.explaining : t.assistant.askButton}
              </button>
            </div>
          </div>

          {error && (
            <p role="alert" className="rounded border border-danger/30 bg-danger/10 p-2.5 text-xs text-danger">
              {error}
            </p>
          )}

          {result && (
            <div className="space-y-3 rounded-md border border-borderline bg-surface p-4 text-sm text-ink">
              <div className="whitespace-pre-line leading-relaxed">{result.explanation}</div>

              {Array.isArray(result.sources) && result.sources.length > 0 && (
                <div className="border-t border-borderline pt-2 text-xs text-muted">
                  <span className="font-semibold text-ink">{t.assistant.sourcesLabel}: </span>
                  {result.sources.map((src, idx) => {
                    const href = src.officialUrl || src.url;
                    return (
                      <span key={`${src.id || src.title}-${idx}`}>
                        {idx > 0 && ' · '}
                        {href ? (
                          <a
                            href={href}
                            target="_blank"
                            rel="noopener noreferrer"
                            className="text-primary hover:underline"
                          >
                            {src.title} ↗
                          </a>
                        ) : (
                          <span>{src.title}</span>
                        )}
                      </span>
                    );
                  })}
                </div>
              )}

              <p className="rounded border border-warning/30 bg-warning/10 p-2 text-xs text-ink">
                {result.disclaimer}
              </p>
            </div>
          )}
        </form>
      )}
    </section>
  );
}
