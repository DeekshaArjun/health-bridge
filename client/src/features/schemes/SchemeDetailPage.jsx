import { useCallback, useEffect, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import AssistantExplainBox from '../../components/AssistantExplainBox';
import BenefitFeedbackBox from '../../components/BenefitFeedbackBox';
import ErrorState from '../../components/ErrorState';
import LoadingSkeleton from '../../components/LoadingSkeleton';
import PageHeader from '../../components/PageHeader';
import VerificationBadge from '../../components/VerificationBadge';
import { useLanguage } from '../../hooks/useLanguage';
import { fetchSchemeById } from '../../lib/apiClient';
import { formatVerificationDate, pickLocalized } from '../../lib/localize';

export default function SchemeDetailPage() {
  const { schemeId } = useParams();
  const { t, language } = useLanguage();
  const [state, setState] = useState({ loading: true, scheme: null, error: null });

  const loadScheme = useCallback(async () => {
    setState({ loading: true, scheme: null, error: null });
    try {
      const response = await fetchSchemeById(schemeId);
      setState({ loading: false, scheme: response.data, error: null });
    } catch (err) {
      setState({
        loading: false,
        scheme: null,
        error: err.message || t.schemes.errorTitle,
      });
    }
  }, [schemeId, t.schemes.errorTitle]);

  useEffect(() => {
    loadScheme();
  }, [loadScheme]);

  if (state.loading) return <LoadingSkeleton count={2} />;
  if (state.error) {
    return (
      <ErrorState
        title={t.schemes.errorTitle}
        message={state.error}
        onRetry={loadScheme}
        retryLabel={t.common.retry}
      />
    );
  }

  const scheme = state.scheme;

  return (
    <div className="space-y-6">
      <Link to="/schemes" className="inline-block text-sm font-medium text-primary hover:underline">
        ← {t.common.back}
      </Link>

      <PageHeader
        title={pickLocalized(scheme.name, language)}
        subtitle={pickLocalized(scheme.department, language)}
        action={<VerificationBadge type="scheme" record={scheme} />}
      />

      <div className="space-y-5 rounded-lg border border-borderline bg-surface p-6">
        <p className="text-base text-ink">{pickLocalized(scheme.description, language)}</p>

        <div>
          <h2 className="text-base font-semibold text-ink">{t.schemes.authoritativeText}</h2>
          <p className="mt-1 rounded border border-borderline bg-page p-3 text-sm text-ink">
            {scheme.authoritativeCriteriaText}
          </p>
        </div>

        {Array.isArray(scheme.benefits) && scheme.benefits.length > 0 && (
          <div>
            <h2 className="text-base font-semibold text-ink">{t.schemes.benefits}</h2>
            <ul className="mt-1 list-disc space-y-1 pl-5 text-sm text-muted">
              {scheme.benefits.map((item, idx) => (
                <li key={idx}>{pickLocalized(item, language)}</li>
              ))}
            </ul>
          </div>
        )}

        {Array.isArray(scheme.requiredDocuments) && scheme.requiredDocuments.length > 0 && (
          <div>
            <h2 className="text-base font-semibold text-ink">{t.schemes.requiredDocuments}</h2>
            <ul className="mt-1 list-disc space-y-1 pl-5 text-sm text-muted">
              {scheme.requiredDocuments.map((item, idx) => (
                <li key={idx}>{pickLocalized(item, language)}</li>
              ))}
            </ul>
          </div>
        )}

        {Array.isArray(scheme.applicationSteps) && scheme.applicationSteps.length > 0 && (
          <div>
            <h2 className="text-base font-semibold text-ink">{t.schemes.applicationSteps}</h2>
            <ol className="mt-1 list-decimal space-y-1 pl-5 text-sm text-muted">
              {scheme.applicationSteps.map((item, idx) => (
                <li key={idx}>{pickLocalized(item, language)}</li>
              ))}
            </ol>
          </div>
        )}

        <div className="flex flex-wrap items-center justify-between gap-4 border-t border-borderline pt-4 text-sm">
          <div className="text-muted">
            <p>
              <span className="font-semibold text-ink">{t.schemes.officialSource}:</span>{' '}
              {scheme.sourceTitle}
            </p>
            <p>
              <span className="font-semibold text-ink">{t.schemes.lastVerified}:</span>{' '}
              {formatVerificationDate(scheme.lastVerifiedAt)}
            </p>
          </div>
          {scheme.officialUrl && (
            <a
              href={scheme.officialUrl}
              target="_blank"
              rel="noopener noreferrer"
              className="rounded-md bg-primary px-4 py-2 text-sm font-semibold text-white hover:bg-primary-dark"
            >
              {t.schemes.openOfficialSite}
            </a>
          )}
        </div>

        <p className="rounded bg-page p-3 text-xs text-muted border border-borderline">
          {t.schemes.authorityNote}
        </p>

        <AssistantExplainBox contextIds={[scheme.id]} />

        <BenefitFeedbackBox targetType="scheme" targetId={scheme.id} />
      </div>
    </div>
  );
}
