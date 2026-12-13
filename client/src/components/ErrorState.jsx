export default function ErrorState({ title, message, onRetry, retryLabel }) {
  return (
    <div
      role="alert"
      className="rounded-lg border border-danger/30 bg-surface p-5 text-ink"
    >
      <h2 className="text-base font-semibold text-danger">{title}</h2>
      {message && <p className="mt-1 text-sm text-muted">{message}</p>}
      {onRetry && (
        <button
          type="button"
          onClick={onRetry}
          className="mt-3 rounded-md border border-borderline bg-page px-3 py-1.5 text-sm font-medium text-ink hover:bg-borderline/40"
        >
          {retryLabel || 'Try again'}
        </button>
      )}
    </div>
  );
}
