import { useEffect, useState } from 'react';
import { api, apiBlob, apiText } from '../../lib/api';
import ProgressBar from '../../components/ProgressBar';

interface DocOption {
  id: string;
  name: string;
  status: string;
}

interface Props {
  documentId: string | null;
  selectedDocIds?: string[];
  docs?: DocOption[];
  projectTitle?: string | null;
  onJumpPage?: (page: number) => void;
  onJumpSource?: (page: number, documentId?: string | null) => void;
}

export default function Summary({
  documentId,
  selectedDocIds = [],
  docs = [],
  projectTitle,
  onJumpPage,
  onJumpSource,
}: Props) {
  const selectedReadyDocs = docs.filter(
    (d) => selectedDocIds.includes(d.id) && d.status === 'ready'
  );
  const hasMulti = selectedReadyDocs.length > 1;
  const multiKey = selectedReadyDocs.map((d) => d.id).join(',');

  const [scope, setScope] = useState<'multi' | 'single'>(hasMulti ? 'multi' : 'single');
  const [data, setData] = useState<any>(null);
  const [summaryModel, setSummaryModel] = useState<string>('unknown');
  const [checkedItems, setCheckedItems] = useState<Record<number, boolean>>({});
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    setScope(hasMulti ? 'multi' : 'single');
  }, [hasMulti]);

  const effectiveMulti = hasMulti && scope === 'multi';
  const scopeKey = effectiveMulti ? `multi:${multiKey}` : `single:${documentId ?? ''}`;

  useEffect(() => {
    setData(null);
    setCheckedItems({});
    setError('');
  }, [scopeKey]);

  const resolveDocFromPoint = (text?: string): string | null => {
    if (!effectiveMulti || !text) return documentId;
    const bracket = text.match(/^\s*\[([^\]]+)\]/);
    if (bracket) {
      const targetName = bracket[1].trim().toLowerCase();
      const matched = selectedReadyDocs.find(
        (d) => d.name.toLowerCase() === targetName || d.name.toLowerCase().includes(targetName)
      );
      if (matched) return matched.id;
    }
    const low = text.toLowerCase();
    const fallback = selectedReadyDocs.find((d) => low.includes(d.name.toLowerCase()));
    return fallback?.id ?? documentId;
  };

  const jumpPoint = (page: number, text?: string) => {
    const targetDocId = resolveDocFromPoint(text);
    if (onJumpSource) {
      onJumpSource(page, targetDocId);
      return;
    }
    onJumpPage?.(page);
  };

  const run = async (refresh = false) => {
    if (effectiveMulti) {
      setLoading(true);
      setError('');
      try {
        const res = await api<any>('/summaries/multi', {
          method: 'POST',
          body: JSON.stringify({
            document_ids: selectedReadyDocs.map((d) => d.id),
            title: projectTitle || `${selectedReadyDocs.length} Project Files`,
            refresh,
          }),
        });
        setData(res.result);
        setSummaryModel(res.model || 'unknown');
        setCheckedItems({});
      } catch (e: any) {
        setError(e.message);
      } finally {
        setLoading(false);
      }
      return;
    }
    if (!documentId) return;
    setLoading(true);
    setError('');
    try {
      const res = await api<any>(`/documents/${documentId}/summarize`, {
        method: 'POST',
        body: JSON.stringify({ refresh }),
      });
      setData(res.result);
      setSummaryModel(res.model || 'unknown');
      setCheckedItems({});
    } catch (e: any) {
      setError(e.message);
    } finally {
      setLoading(false);
    }
  };

  const downloadSummary = async (format: 'pdf' | 'md') => {
    setError('');
    try {
      if (effectiveMulti && data) {
        const blob = await apiBlob('/summaries/multi/export', {
          method: 'POST',
          body: JSON.stringify({
            title: projectTitle || `Project Summary (${selectedReadyDocs.length} files)`,
            model: summaryModel,
            format,
            result: data,
          }),
        });
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `docmind-project-summary.${format}`;
        a.click();
        URL.revokeObjectURL(url);
        return;
      }
      if (!documentId) return;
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
      <div className="flex flex-wrap items-center justify-between gap-2 mb-4">
        <p className="font-mono text-[11px] uppercase tracking-wider text-muted">
          {effectiveMulti ? `SUMMARY · ${selectedReadyDocs.length} FILES` : 'SUMMARY · TL;DR'}
        </p>
        {hasMulti && (
          <div className="inline-flex rounded-md border border-edge bg-subtle p-0.5">
            <button
              type="button"
              onClick={() => setScope('multi')}
              className={`rounded px-2 py-1 font-mono text-[10px] font-medium ${
                effectiveMulti ? 'bg-action text-white' : 'text-muted hover:text-ink'
              }`}
            >
              ALL {selectedReadyDocs.length} FILES
            </button>
            <button
              type="button"
              onClick={() => setScope('single')}
              className={`rounded px-2 py-1 font-mono text-[10px] font-medium ${
                !effectiveMulti ? 'bg-action text-white' : 'text-muted hover:text-ink'
              }`}
            >
              ACTIVE FILE
            </button>
          </div>
        )}
      </div>
      {effectiveMulti && (
        <div className="flex flex-wrap gap-1 mb-4">
          {selectedReadyDocs.map((d) => (
            <span
              key={d.id}
              className="rounded border border-edge bg-subtle px-2 py-0.5 font-mono text-[10px] text-muted"
            >
              + {d.name}
            </span>
          ))}
        </div>
      )}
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
                      onClick={() => firstPage && jumpPoint(firstPage, p.text)}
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
        <ProgressBar label={effectiveMulti ? `SUMMARIZING ${selectedReadyDocs.length} DOCUMENTS` : 'SUMMARIZING DOCUMENT'} active={loading} />
      </div>
      {error && (
        <p className="rounded-lg border border-danger-edge bg-danger-bg text-danger-ink p-3 font-mono text-xs mt-4">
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
