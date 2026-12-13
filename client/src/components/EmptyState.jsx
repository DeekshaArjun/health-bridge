export default function EmptyState({ title, body, action }) {
  return (
    <div className="rounded-lg border border-borderline bg-surface p-6 text-center">
      <h2 className="text-base font-semibold text-ink">{title}</h2>
      <p className="mx-auto mt-2 max-w-md text-sm text-muted">{body}</p>
      {action && <div className="mt-4">{action}</div>}
    </div>
  );
}
