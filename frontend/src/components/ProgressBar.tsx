interface Props {
  label: string;
  active: boolean;
}

export default function ProgressBar({ label, active }: Props) {
  if (!active) return null;
  return (
    <div className="border-3 border-ink bg-paper p-3" role="status" aria-live="polite">
      <p className="font-mono text-[11px] uppercase tracking-widest mb-2">{label}</p>
      <div className="h-3 border-2 border-ink bg-bone overflow-hidden">
        <div className="dm-progress-fill h-full bg-action" />
      </div>
    </div>
  );
}
