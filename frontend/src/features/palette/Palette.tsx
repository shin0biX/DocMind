import { useEffect, useState } from 'react';

interface Props {
  open: boolean;
  onClose: () => void;
  actions: { label: string; run: () => void }[];
}

export default function Palette({ open, onClose, actions }: Props) {
  const [q, setQ] = useState('');
  const [idx, setIdx] = useState(0);
  const filtered = actions.filter((a) => a.label.toLowerCase().includes(q.toLowerCase()));

  useEffect(() => {
    if (!open) { setQ(''); setIdx(0); }
  }, [open]);

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if (!open) return;
      if (e.key === 'Escape') onClose();
      if (e.key === 'ArrowDown') { e.preventDefault(); setIdx((i) => Math.min(filtered.length - 1, i + 1)); }
      if (e.key === 'ArrowUp') { e.preventDefault(); setIdx((i) => Math.max(0, i - 1)); }
      if (e.key === 'Enter' && filtered[idx]) { e.preventDefault(); filtered[idx].run(); onClose(); }
    };
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
  }, [open, filtered, idx, onClose]);

  if (!open) return null;
  return (
    <div className="fixed inset-0 z-50 bg-slate-950/50 backdrop-blur-[1px] flex items-start justify-center pt-28 p-4" onClick={onClose}>
      <div
        className="w-full max-w-lg rounded-xl bg-surface text-ink border border-edge shadow-sheet overflow-hidden"
        onClick={(e) => e.stopPropagation()}
      >
        <input
          autoFocus
          value={q}
          onChange={(e) => { setQ(e.target.value); setIdx(0); }}
          placeholder="Type a command…"
          className="w-full bg-surface text-ink border-b border-edge font-mono text-sm p-4 outline-none placeholder:text-muted"
        />
        <ul className="p-1.5 max-h-80 overflow-auto">
          {filtered.map((a, i) => (
            <li key={a.label}>
              <button
                type="button"
                onMouseEnter={() => setIdx(i)}
                onClick={() => { a.run(); onClose(); }}
                className={`w-full text-left rounded-lg px-3.5 py-2.5 text-sm transition-colors ${
                  i === idx ? 'bg-action text-white font-medium' : 'text-ink hover:bg-subtle'
                }`}
              >
                {a.label}
              </button>
            </li>
          ))}
          {filtered.length === 0 && (
            <li className="px-4 py-3 font-mono text-xs text-muted">NO COMMANDS</li>
          )}
        </ul>
      </div>
    </div>
  );
}
