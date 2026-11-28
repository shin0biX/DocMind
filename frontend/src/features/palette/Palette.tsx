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
    <div className="fixed inset-0 z-50 bg-ink/80 flex items-start justify-center pt-32" onClick={onClose}>
      <div className="w-full max-w-lg bg-surface border-3 border-ink shadow-[8px_8px_0_#111]" onClick={(e) => e.stopPropagation()}>
        <input autoFocus value={q} onChange={(e) => { setQ(e.target.value); setIdx(0); }}
          placeholder="COMMAND…" className="w-full bg-ink text-bone font-mono p-4 outline-none" />
        <ul>
          {filtered.map((a, i) => (
            <li key={a.label}>
              <button onMouseEnter={() => setIdx(i)} onClick={() => { a.run(); onClose(); }}
                className={`w-full text-left px-4 py-3 font-mono text-sm ${i === idx ? 'bg-evidence' : ''}`}>
                {a.label}
              </button>
            </li>
          ))}
          {filtered.length === 0 && <li className="px-4 py-3 font-mono text-sm text-muted">NO COMMANDS</li>}
        </ul>
      </div>
    </div>
  );
}