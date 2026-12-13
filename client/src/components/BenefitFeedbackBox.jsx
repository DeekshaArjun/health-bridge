import { useId, useState } from 'react';
import { Link } from 'react-router-dom';
import { useAuth } from '../hooks/useAuth';
import { useLanguage } from '../hooks/useLanguage';
import { submitFeedback } from '../lib/apiClient';
import { getCurrentAccessToken } from '../lib/supabase';

export default function BenefitFeedbackBox({ targetType, targetId, onSubmitted }) {
  const { isAuthenticated } = useAuth();
  const { t } = useLanguage();
  const statusId = useId();
  const ratingId = useId();
  const commentId = useId();

  const [outcomeStatus, setOutcomeStatus] = useState('received');
  const [rating, setRating] = useState('5');
  const [comment, setComment] = useState('');
  const [submitting, setSubmitting] = useState(false);
  const [savedRecord, setSavedRecord] = useState(null);
  const [error, setError] = useState(null);

  async function handleSubmit(event) {
    event.preventDefault();
    setSubmitting(true);
    setError(null);
    setSavedRecord(null);
    try {
      const token = await getCurrentAccessToken();
      const response = await submitFeedback(token, {
        targetType,
        targetId,
        outcomeStatus,
        rating: rating ? Number(rating) : null,
        comment: comment.trim() || null,
      });
      setSavedRecord(response.data);
      setComment('');
      if (onSubmitted) onSubmitted(response.data);
    } catch (err) {
      setError(err.message || t.feedback.errorMessage);
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <section
      id="feedback"
      aria-label={t.feedback.title}
      className="space-y-3 rounded-lg border border-borderline bg-page p-5"
    >
      <div>
        <h2 className="text-base font-semibold text-ink">{t.feedback.title}</h2>
        <p className="text-xs text-muted">{t.feedback.subtitle}</p>
      </div>

      {!isAuthenticated ? (
        <div className="flex flex-wrap items-center justify-between gap-3 rounded-md border border-borderline bg-surface p-3 text-sm">
          <p className="text-muted">{t.feedback.signInPrompt}</p>
          <Link
            to="/login"
            className="rounded-md bg-primary px-3 py-1.5 text-xs font-semibold text-white hover:bg-primary-dark"
          >
            {t.feedback.signInAction}
          </Link>
        </div>
      ) : (
        <form onSubmit={handleSubmit} className="space-y-3">
          {error && (
            <p role="alert" className="rounded border border-danger/30 bg-danger/10 p-2.5 text-xs text-danger">
              {error}
            </p>
          )}
          {savedRecord && (
            <p role="status" className="rounded border border-success/30 bg-success/10 p-2.5 text-xs text-success">
              {t.feedback.successMessage}
            </p>
          )}

          <div className="grid gap-3 sm:grid-cols-2">
            <div>
              <label htmlFor={statusId} className="block text-xs font-medium text-ink">
                {t.feedback.outcomeLabel}
              </label>
              <select
                id={statusId}
                value={outcomeStatus}
                onChange={(e) => setOutcomeStatus(e.target.value)}
                className="mt-1 w-full rounded-md border border-borderline bg-surface px-3 py-2 text-sm text-ink"
              >
                <option value="received">{t.feedback.receivedOption}</option>
                <option value="applied_pending">{t.feedback.appliedPendingOption}</option>
                <option value="facing_issue">{t.feedback.facingIssueOption}</option>
              </select>
            </div>

            <div>
              <label htmlFor={ratingId} className="block text-xs font-medium text-ink">
                {t.feedback.ratingLabel}
              </label>
              <select
                id={ratingId}
                value={rating}
                onChange={(e) => setRating(e.target.value)}
                className="mt-1 w-full rounded-md border border-borderline bg-surface px-3 py-2 text-sm text-ink"
              >
                <option value="5">5 / 5</option>
                <option value="4">4 / 5</option>
                <option value="3">3 / 5</option>
                <option value="2">2 / 5</option>
                <option value="1">1 / 5</option>
                <option value="">{t.feedback.noRating}</option>
              </select>
            </div>
          </div>

          <div>
            <label htmlFor={commentId} className="block text-xs font-medium text-ink">
              {t.feedback.commentLabel}
            </label>
            <textarea
              id={commentId}
              rows={2}
              maxLength={400}
              value={comment}
              onChange={(e) => setComment(e.target.value)}
              placeholder={t.feedback.commentPlaceholder}
              className="mt-1 w-full rounded-md border border-borderline bg-surface px-3 py-2 text-sm text-ink"
            />
          </div>

          <button
            type="submit"
            disabled={submitting}
            className="rounded-md bg-primary px-4 py-2 text-sm font-semibold text-white hover:bg-primary-dark disabled:opacity-60"
          >
            {submitting ? t.feedback.submitting : t.feedback.submitButton}
          </button>
        </form>
      )}
    </section>
  );
}
