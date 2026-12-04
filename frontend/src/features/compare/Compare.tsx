import { useEffect, useState } from 'react';
import { api, apiBlob } from '../../lib/api';
import ProgressBar from '../../components/ProgressBar';
import type { BBox } from '../viewer/Viewer';

export interface CompareSourceRef {
  document_id: string;
  document_name: string;
  page: number;
  quote: string;
  bboxes?: BBox[];
  verified?: boolean;
}

export interface CompareItem {
  topic: string;
  status: 'contradiction' | 'aligned' | 'unique_a' | 'unique_b';
  explanation: string;
  source_a: CompareSourceRef | null;
  source_b: CompareSourceRef | null;
}

export interface CompareReport {
  doc_a: { id: string; name: string; page_count: number | null };
  doc_b: { id: string; name: string; page_count: number | null };
  topic: string;
  summary: string;
  counts: Record<string, number>;
  comparisons: CompareItem[];
  usage?: { model: string; tokens: number; cost_usd: number | null; latency_ms: number };
}

interface ReadyDoc {
  id: string;
  name: string;
  status: string;
  page_count: number | null;
}

interface Props {
  docs: ReadyDoc[];
  activeDocumentId: string | null;
  preferredDocIds?: string[];
  projectTitle?: string | null;
  sideBySideActive: boolean;
  onToggleSideBySide: (enabled: boolean) => void;
  onInspectComparison: (item: CompareItem, report: CompareReport) => void;
}

const COMPARE_PRESETS = [
  'Identify contradictions, conflicting figures, and differing deadlines.',
  'Compare pricing, payment terms, and liability obligations.',
  'Compare verification outcomes, counts, and status claims.',
];

export default function Compare({
  docs,
  activeDocumentId,
  preferredDocIds = [],
  projectTitle,
  sideBySideActive,
  onToggleSideBySide,
  onInspectComparison,
}: Props) {
  const readyDocsRaw = docs.filter((d) => d.status === 'ready');
  const preferredSet = new Set(preferredDocIds);
  const projectDocs = readyDocsRaw.filter((d) => preferredSet.has(d.id));
  const otherDocs = readyDocsRaw.filter((d) => !preferredSet.has(d.id));
  const readyDocs = projectDocs.length > 0 ? [...projectDocs, ...otherDocs] : readyDocsRaw;
  const scopeKey = preferredDocIds.join(',');

  const [docAId, setDocAId] = useState('');
  const [docBId, setDocBId] = useState('');
  const [topic, setTopic] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [report, setReport] = useState<CompareReport | null>(null);

  useEffect(() => {
    if (!readyDocs.length) return;
    const pool = projectDocs.length >= 2 ? projectDocs : readyDocs;
    const nextA = activeDocumentId && pool.some((d) => d.id === activeDocumentId)
      ? activeDocumentId
      : pool[0].id;
    const nextB = pool.find((d) => d.id !== nextA)?.id ?? readyDocs.find((d) => d.id !== nextA)?.id ?? '';
    setDocAId(nextA);
    setDocBId(nextB);
  }, [scopeKey, activeDocumentId]);

  useEffect(() => {
    if (!readyDocs.length) return;
    if (!docAId || !readyDocs.some((d) => d.id === docAId)) {
      const pool = projectDocs.length > 0 ? projectDocs : readyDocs;
      setDocAId(activeDocumentId && pool.some((d) => d.id === activeDocumentId) ? activeDocumentId : pool[0].id);
    }
    const candidateB = readyDocs.find((d) => d.id !== (docAId || activeDocumentId));
    if ((!docBId || docBId === docAId || !readyDocs.some((d) => d.id === docBId)) && candidateB) {
      setDocBId(candidateB.id);
    }
  }, [readyDocs.length, activeDocumentId, docAId, docBId]);

  const runCompare = async (focusOverride?: string) => {
    if (!docAId || !docBId || docAId === docBId) {
      setError('Select two different documents to compare.');
      return;
    }
    const chosenTopic = (focusOverride ?? topic).trim();
    if (focusOverride !== undefined) setTopic(focusOverride);
    setLoading(true);
    setError('');
    try {
      const res = await api<CompareReport>('/compare', {
        method: 'POST',
        body: JSON.stringify({ document_ids: [docAId, docBId], topic: chosenTopic }),
      });
      setReport(res);
      if (res.comparisons.length > 0) {
        onInspectComparison(res.comparisons[0], res);
      }
    } catch (err: any) {
      setError(err?.message ?? 'COMPARISON FAILED');
    } finally {
      setLoading(false);
    }
  };

  const downloadReport = async (format: 'md' | 'pdf') => {
    if (!report) return;
    setError('');
    try {
      const blob = await apiBlob('/compare/export', {
        method: 'POST',
        body: JSON.stringify({ ...report, format }),
      });
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `docmind-comparison.${format}`;
      a.click();
      URL.revokeObjectURL(url);
    } catch (err: any) {
      setError(err?.message ?? 'EXPORT FAILED');
    }
  };

  const badgeClass = (status: CompareItem['status']) => {
    if (status === 'contradiction') return 'bg-danger-bg text-danger-ink border-danger-edge';
    if (status === 'aligned') return 'bg-success-bg text-success-ink border-success-edge';
    return 'bg-warn-bg text-warn-ink border-warn-edge';
  };

  const statusLabel = (status: CompareItem['status']) => {
    if (status === 'contradiction') return 'CONTRADICTION';
    if (status === 'aligned') return 'ALIGNED';
    if (status === 'unique_a') return 'ONLY IN DOC A';
    return 'ONLY IN DOC B';
  };

  return (
    <div className="p-5 overflow-auto h-full space-y-5">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div>
          <p className="font-mono text-[11px] uppercase tracking-wider text-muted">
            CROSS-DOCUMENT COMPARISON
          </p>
          <p className="text-xs text-muted mt-0.5">
            Compare claims, detect contradictions, and view source passages side by side.
          </p>
        </div>
        {report && (
          <div className="flex flex-wrap items-center gap-1.5">
            <button
              type="button"
              onClick={() => onToggleSideBySide(!sideBySideActive)}
              className={`rounded-lg border px-2.5 py-1.5 font-mono text-[10px] font-semibold min-h-[34px] ${
                sideBySideActive
                  ? 'bg-action text-white border-action'
                  : 'bg-subtle text-ink border-edge hover:border-action'
              }`}
            >
              {sideBySideActive ? 'EXIT SPLIT VIEW' : 'SIDE-BY-SIDE VIEW'}
            </button>
            <button
              type="button"
              onClick={() => void downloadReport('md')}
              className="rounded-lg border border-edge bg-subtle px-2.5 py-1.5 font-mono text-[10px] font-semibold text-ink min-h-[34px] hover:border-action hover:text-action"
            >
              EXPORT MD
            </button>
            <button
              type="button"
              onClick={() => void downloadReport('pdf')}
              className="rounded-lg border border-edge bg-subtle px-2.5 py-1.5 font-mono text-[10px] font-semibold text-ink min-h-[34px] hover:border-action hover:text-action"
            >
              EXPORT PDF
            </button>
          </div>
        )}
      </div>

      {readyDocs.length < 2 ? (
        <div className="rounded-xl border border-dashed border-edge bg-subtle/60 p-6 text-center font-mono text-xs text-muted">
          UPLOAD AT LEAST 2 READY DOCUMENTS TO COMPARE
        </div>
      ) : (
        <div className="rounded-xl border border-edge bg-subtle/60 p-3.5 space-y-3">
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-2.5">
            <div>
              <label htmlFor="compare-doc-a" className="block font-mono text-[10px] uppercase tracking-wider text-muted mb-1">
                DOCUMENT A
              </label>
              <select
                id="compare-doc-a"
                value={docAId}
                onChange={(e) => setDocAId(e.target.value)}
                className="w-full rounded-lg border border-edge bg-surface text-ink px-2.5 py-2 font-mono text-xs min-h-[40px]"
              >
                {projectDocs.length > 0 && otherDocs.length > 0 ? (
                  <>
                    <optgroup label={projectTitle ? `PROJECT · ${projectTitle}` : 'WORKSPACE FILES'}>
                      {projectDocs.map((d) => (
                        <option key={d.id} value={d.id}>{d.name}</option>
                      ))}
                    </optgroup>
                    <optgroup label="OTHER LIBRARY FILES">
                      {otherDocs.map((d) => (
                        <option key={d.id} value={d.id}>{d.name}</option>
                      ))}
                    </optgroup>
                  </>
                ) : (
                  readyDocs.map((d) => (
                    <option key={d.id} value={d.id}>{d.name}</option>
                  ))
                )}
              </select>
            </div>
            <div>
              <label htmlFor="compare-doc-b" className="block font-mono text-[10px] uppercase tracking-wider text-muted mb-1">
                DOCUMENT B
              </label>
              <select
                id="compare-doc-b"
                value={docBId}
                onChange={(e) => setDocBId(e.target.value)}
                className="w-full rounded-lg border border-edge bg-surface text-ink px-2.5 py-2 font-mono text-xs min-h-[40px]"
              >
                {projectDocs.length > 0 && otherDocs.length > 0 ? (
                  <>
                    <optgroup label={projectTitle ? `PROJECT · ${projectTitle}` : 'WORKSPACE FILES'}>
                      {projectDocs.map((d) => (
                        <option key={d.id} value={d.id}>{d.name}</option>
                      ))}
                    </optgroup>
                    <optgroup label="OTHER LIBRARY FILES">
                      {otherDocs.map((d) => (
                        <option key={d.id} value={d.id}>{d.name}</option>
                      ))}
                    </optgroup>
                  </>
                ) : (
                  readyDocs.map((d) => (
                    <option key={d.id} value={d.id}>{d.name}</option>
                  ))
                )}
              </select>
            </div>
          </div>

          <div>
            <label htmlFor="compare-topic" className="block font-mono text-[10px] uppercase tracking-wider text-muted mb-1">
              COMPARISON FOCUS
            </label>
            <input
              id="compare-topic"
              value={topic}
              onChange={(e) => setTopic(e.target.value)}
              placeholder="Notice period, pricing, deliverables, metrics…"
              className="w-full rounded-lg border border-edge bg-surface text-ink px-3 py-2 text-xs min-h-[40px] placeholder:text-muted"
            />
          </div>

          <div className="flex flex-wrap gap-1.5">
            {COMPARE_PRESETS.map((preset) => (
              <button
                key={preset}
                type="button"
                onClick={() => void runCompare(preset)}
                className="rounded-md border border-edge bg-surface px-2.5 py-1 text-left text-[11px] text-muted hover:text-ink hover:border-action"
              >
                {preset}
              </button>
            ))}
          </div>

          <button
            type="button"
            onClick={() => void runCompare()}
            disabled={loading || docAId === docBId}
            className="w-full rounded-lg bg-action text-white px-4 py-2.5 font-mono text-xs font-semibold min-h-[42px] hover:opacity-95 disabled:opacity-50"
          >
            {loading ? 'COMPARING DOCUMENTS…' : 'COMPARE DOCUMENTS'}
          </button>
        </div>
      )}

      <ProgressBar label="COMPARING CLAIMS ACROSS DOCUMENTS" active={loading} />
      {error && (
        <p className="rounded-lg border border-danger-edge bg-danger-bg text-danger-ink p-3 font-mono text-xs">
          {error}
        </p>
      )}

      {report && (
        <div className="space-y-4">
          <div className="rounded-xl border border-edge bg-surface p-4 space-y-2.5 shadow-soft">
            <p className="text-sm font-medium text-ink leading-relaxed">{report.summary}</p>
            <div className="flex flex-wrap gap-2 font-mono text-[10px] font-semibold">
              <span className="rounded-full border border-danger-edge bg-danger-bg text-danger-ink px-2.5 py-0.5">
                {report.counts.contradiction ?? 0} CONTRADICTIONS
              </span>
              <span className="rounded-full border border-success-edge bg-success-bg text-success-ink px-2.5 py-0.5">
                {report.counts.aligned ?? 0} ALIGNED
              </span>
              <span className="rounded-full border border-warn-edge bg-warn-bg text-warn-ink px-2.5 py-0.5">
                {(report.counts.unique_a ?? 0) + (report.counts.unique_b ?? 0)} UNIQUE
              </span>
            </div>
          </div>

          <div className="space-y-3">
            {report.comparisons.map((item, idx) => (
              <div
                key={idx}
                className="rounded-xl border border-edge bg-surface p-3.5 space-y-3 shadow-soft"
              >
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <span className="font-semibold text-sm text-ink">{item.topic}</span>
                  <span className={`rounded-full border px-2.5 py-0.5 font-mono text-[9px] font-semibold uppercase ${badgeClass(item.status)}`}>
                    {statusLabel(item.status)}
                  </span>
                </div>
                <p className="text-xs leading-relaxed text-muted">{item.explanation}</p>

                <div className="grid grid-cols-1 sm:grid-cols-2 gap-2">
                  <div className="rounded-lg border border-edge bg-subtle p-2.5">
                    <div className="flex items-center justify-between gap-1 mb-1">
                      <span className="font-mono text-[10px] font-semibold text-ink truncate">
                        A · {report.doc_a.name}
                      </span>
                      {item.source_a && (
                        <span className="rounded bg-evidence text-evidence-ink px-1.5 py-0.5 font-mono text-[9px] font-semibold">
                          P.{item.source_a.page}
                        </span>
                      )}
                    </div>
                    <p className="font-serif text-xs text-ink/90 leading-relaxed">
                      {item.source_a?.quote ?? 'No matching passage in Document A.'}
                    </p>
                  </div>

                  <div className="rounded-lg border border-edge bg-subtle p-2.5">
                    <div className="flex items-center justify-between gap-1 mb-1">
                      <span className="font-mono text-[10px] font-semibold text-ink truncate">
                        B · {report.doc_b.name}
                      </span>
                      {item.source_b && (
                        <span className="rounded bg-evidence text-evidence-ink px-1.5 py-0.5 font-mono text-[9px] font-semibold">
                          P.{item.source_b.page}
                        </span>
                      )}
                    </div>
                    <p className="font-serif text-xs text-ink/90 leading-relaxed">
                      {item.source_b?.quote ?? 'No matching passage in Document B.'}
                    </p>
                  </div>
                </div>

                <button
                  type="button"
                  onClick={() => onInspectComparison(item, report)}
                  className="w-full rounded-lg border border-edge bg-subtle hover:border-action hover:text-action px-3 py-1.5 font-mono text-[10px] font-semibold text-ink min-h-[34px]"
                >
                  VIEW PASSAGES SIDE BY SIDE
                </button>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
