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
    <div className="p-6 overflow-auto h-full">
      <p className="font-mono text-xs uppercase tracking-widest text-muted mb-4">SUMMARY · TL;DR</p>
      {data && (
        <div className="space-y-6">
          <p className="text-2xl font-semibold leading-snug">{data.tldr}</p>
          <div>
            <h3 className="font-mono text-xs uppercase tracking-widest border-b-2 border-ink pb-2 mb-3">KEY POINTS</h3>
            <ul className="space-y-3">
              {(data.key_points ?? []).map((p: any, i: number) => {
                const firstPage = Array.isArray(p.pages) && p.pages.length > 0 ? p.pages[0] : null;
                return (
                  <li key={i} className="flex gap-3 items-start">
                    <button
                      type="button"
                      disabled={!firstPage}
                      onClick={() => firstPage && onJumpPage?.(firstPage)}
                      className="bg-evidence border-2 border-ink px-2 font-mono text-xs min-h-[28px] shrink-0 disabled:opacity-50"
                    >
                      {p.pages?.join(',') || '—'}
                    </button>
                    <span className="text-sm">{p.text}</span>
                  </li>
                );
              })}
            </ul>
          </div>
          <div>
            <h3 className="font-mono text-xs uppercase tracking-widest border-b-2 border-ink pb-2 mb-3">ACTION ITEMS</h3>
            <ul className="space-y-3">
              {(data.action_items ?? []).map((p: any, i: number) => {
                const done = Boolean(checkedItems[i]);
                return (
                  <li key={i}>
                    <label className="flex gap-3 items-start cursor-pointer">
                      <input
                        type="checkbox"
                        checked={done}
                        onChange={() => setCheckedItems((prev) => ({ ...prev, [i]: !prev[i] }))}
                        className="mt-1 w-4 h-4 accent-action shrink-0"
                      />
                      <span className={`text-sm ${done ? 'line-through text-muted' : ''}`}>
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
        <div className="border-3 border-dashed border-ink dm-hatched p-8 text-center font-mono text-sm text-muted">
          NO SUMMARY YET
        </div>
      )}
      <ProgressBar label="SUMMARIZING DOCUMENT" active={loading} />
      {error && <p className="border-3 border-dashed border-ink bg-evidence p-3 font-mono text-xs font-bold mt-4">{error}</p>}
      <div className="flex flex-wrap gap-3 mt-6">
        <button
          onClick={() => run(Boolean(data))}
          disabled={loading}
          className="bg-action text-white px-6 py-3 font-mono font-bold min-h-[44px]"
        >
          {loading ? 'GENERATING…' : (data ? 'REGENERATE' : 'SUMMARIZE')}
        </button>
        {data && (
          <>
            <button
              type="button"
              onClick={() => void downloadSummary('pdf')}
              className="border-3 border-ink bg-evidence px-4 py-3 font-mono text-xs font-bold min-h-[44px] hover:bg-action hover:text-white"
            >
              EXPORT PDF
            </button>
            <button
              type="button"
              onClick={() => void downloadSummary('md')}
              className="border-3 border-ink bg-paper px-4 py-3 font-mono text-xs font-bold min-h-[44px] hover:bg-evidence"
            >
              EXPORT MD
            </button>
          </>
        )}
      </div>
    </div>
  );
}
