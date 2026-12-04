interface Props {
  label: string;
  active: boolean;
}

export default function ProgressBar({ label, active }: Props) {
  if (!active) return null;
  return (
    <div className="rounded-lg border border-edge bg-surface p-3 shadow-soft" role="status" aria-live="polite">
      <p className="font-mono text-[11px] uppercase tracking-wider text-muted mb-2">{label}</p>
      <div className="h-2 rounded-full bg-subtle border border-edge overflow-hidden">
        <div className="dm-progress-fill h-full rounded-full bg-action" />
      </div>
    </div>
  );
}
