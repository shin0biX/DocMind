import { useEffect, useState } from 'react';
import { api, apiBlob, apiText } from '../../lib/api';
import ProgressBar from '../../components/ProgressBar';

interface Props {
  documentId: string | null;
  onJumpPage?: (page: number) => void;
}

export default function Summary({ documentId, onJumpPage }: Props) {
  const [data, setData] = useState<any>(null);
  const [checkedItems, setCheckedItems] = useState<Record<number, boolean>>({});
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    setData(null);
    setCheckedItems({});
    setError('');
  }, [documentId]);

  const run = async (refresh = false) => {
    if (!documentId) return;
    setLoading(true);
    setError('');
    try {
      const res = await api<any>(`/documents/${documentId}/summarize`, {
        method: 'POST',
        body: JSON.stringify({ refresh }),
      });
      setData(res.result);
      setCheckedItems({});
    } catch (e: any) {
      setError(e.message);
    } finally {
      setLoading(false);
    }
  };

  const downloadSummary = async (format: 'pdf' | 'md') => {
    if (!documentId) return;
    setError('');
    try {
      const url = format === 'pdf'
        ? URL.createObjectURL(await apiBlob(`/documents/${documentId}/summarize/export?format=pdf`))
        : URL.createObjectURL(
          new Blob([await apiText(`/documents/${documentId}/summarize/export?format=md`)], { type: 'text/markdown' })
        );
      const a = document.createElement('a');
      a.href = url;
      a.download = `docmind-summary-${documentId.slice(0, 8)}.${format}`;
      a.click();
      URL.revokeObjectURL(url);
    } catch (e: any) {
      setError(e?.message ?? 'EXPORT FAILED');
    }
  };

  return (
    <div className="p-5 overflow-auto h-full">
      <p className="font-mono text-[11px] uppercase tracking-wider text-muted mb-4">SUMMARY · TL;DR</p>
      {data && (
        <div className="space-y-6">
          <p className="text-lg font-semibold leading-snug text-ink">{data.tldr}</p>
          <div>
            <h3 className="font-mono text-[11px] uppercase tracking-wider text-muted border-b border-edge pb-2 mb-3">
              KEY POINTS
            </h3>
            <ul className="space-y-2.5">
              {(data.key_points ?? []).map((p: any, i: number) => {
                const firstPage = Array.isArray(p.pages) && p.pages.length > 0 ? p.pages[0] : null;
                return (
                  <li key={i} className="flex gap-2.5 items-start">
                    <button
                      type="button"
                      disabled={!firstPage}
                      onClick={() => firstPage && onJumpPage?.(firstPage)}
                      className="rounded-md bg-evidence text-evidence-ink border border-amber-400/60 px-2 py-0.5 font-mono text-[11px] font-medium min-h-[26px] shrink-0 disabled:opacity-50"
                    >
                      {p.pages?.join(',') || '—'}
                    </button>
                    <span className="text-sm leading-relaxed text-ink">{p.text}</span>
                  </li>
                );
              })}
            </ul>
          </div>
          <div>
            <h3 className="font-mono text-[11px] uppercase tracking-wider text-muted border-b border-edge pb-2 mb-3">
              ACTION ITEMS
            </h3>
            <ul className="space-y-2.5">
              {(data.action_items ?? []).map((p: any, i: number) => {
                const done = Boolean(checkedItems[i]);
                return (
                  <li key={i}>
                    <label className="flex gap-2.5 items-start cursor-pointer">
                      <input
                        type="checkbox"
                        checked={done}
                        onChange={() => setCheckedItems((prev) => ({ ...prev, [i]: !prev[i] }))}
                        className="mt-1 w-4 h-4 rounded accent-action shrink-0"
                      />
                      <span className={`text-sm leading-relaxed ${done ? 'line-through text-muted' : 'text-ink'}`}>
                        {p.text} {p.owner && <em className="text-muted">— {p.owner}</em>}
                      </span>
                    </label>
                  </li>
                );
              })}
            </ul>
          </div>
        </div>
      )}
      {!data && !loading && (
        <div className="rounded-xl border border-dashed border-edge bg-subtle/60 p-8 text-center font-mono text-xs text-muted">
          NO SUMMARY YET
        </div>
      )}
      <div className="mt-4">
        <ProgressBar label="SUMMARIZING DOCUMENT" active={loading} />
      </div>
      {error && (
        <p className="rounded-lg border border-red-500/40 bg-red-500/10 text-red-700 dark:text-red-300 p-3 font-mono text-xs mt-4">
          {error}
        </p>
      )}
      <div className="flex flex-wrap gap-2.5 mt-5">
        <button
          type="button"
          onClick={() => run(Boolean(data))}
          disabled={loading}
          className="rounded-lg bg-action text-white px-5 py-2.5 font-mono text-xs font-semibold min-h-[42px] shadow-soft hover:opacity-95 disabled:opacity-50"
        >
          {loading ? 'GENERATING…' : (data ? 'REGENERATE' : 'SUMMARIZE')}
        </button>
        {data && (
          <>
            <button
              type="button"
              onClick={() => void downloadSummary('pdf')}
              className="rounded-lg border border-edge bg-subtle px-4 py-2.5 font-mono text-xs font-medium text-ink min-h-[42px] hover:border-action hover:text-action"
            >
              EXPORT PDF
            </button>
            <button
              type="button"
              onClick={() => void downloadSummary('md')}
              className="rounded-lg border border-edge bg-surface px-4 py-2.5 font-mono text-xs font-medium text-muted min-h-[42px] hover:text-ink"
            >
              EXPORT MD
            </button>
          </>
        )}
      </div>
    </div>
  );
}
