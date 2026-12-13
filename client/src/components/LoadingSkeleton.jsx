export default function LoadingSkeleton({ count = 3 }) {
  return (
    <div className="space-y-4" aria-busy="true" aria-live="polite">
      {Array.from({ length: count }).map((_, index) => (
        <div
          key={index}
          className="animate-pulse rounded-lg border border-borderline bg-surface p-5"
        >
          <div className="h-4 w-1/3 rounded bg-borderline/70" />
          <div className="mt-3 h-5 w-2/3 rounded bg-borderline" />
          <div className="mt-2 h-4 w-full rounded bg-borderline/60" />
        </div>
      ))}
    </div>
  );
}
