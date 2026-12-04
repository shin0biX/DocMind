import { useState } from 'react';
import { api, apiBlob } from '../../lib/api';
import ProgressBar from '../../components/ProgressBar';
import type { ViewerHighlight } from '../viewer/Viewer';

type Preset = 'invoice' | 'contract' | 'custom';
type Confidence = 'high' | 'medium' | 'low';

interface ExtractSource {
  page: number;
  quote: string;
  verified: boolean;
  bboxes?: unknown[];
}

interface ExtractField {
  value: unknown;
  confidence: Confidence;
  source: ExtractSource | null;
}

export interface ExtractReport {
  id: string;
  document_id: string;
  name: string;
  schema: Record<string, unknown>;
  result: Record<string, ExtractField>;
  usage?: { model: string; prompt_tokens: number; completion_tokens: number; cost_usd: number | null };
}

interface CustomField {
  name: string;
  type: 'string' | 'number' | 'date' | 'boolean';
  description: string;
}

interface Props {
  documentId: string | null;
  documentName?: string;
  onJumpPage: (page: number) => void;
  onHighlightSnippet: (highlight: ViewerHighlight) => void;
}

const PRESETS: { id: Preset; label: string }[] = [
  { id: 'invoice', label: 'INVOICE' },
  { id: 'contract', label: 'CONTRACT' },
  { id: 'custom', label: 'CUSTOM' },
];

const FIELD_LABELS: Record<string, string> = {
  vendor: 'Vendor',
  invoice_number: 'Invoice number',
  issue_date: 'Issue date',
  due_date: 'Due date',
  currency: 'Currency',
  subtotal: 'Subtotal',
  tax: 'Tax',
  total: 'Total',
  line_items: 'Line items',
  parties: 'Parties',
  effective_date: 'Effective date',
  term: 'Term',
  auto_renewal: 'Auto-renewal',
  termination_notice_period: 'Termination notice',
  governing_law: 'Governing law',
  payment_terms: 'Payment terms',
  liability_cap: 'Liability cap',
  confidentiality_term: 'Confidentiality term',
};

const CONFIDENCE_SQUARES: Record<Confidence, number> = { high: 3, medium: 2, low: 1 };

function fieldLabel(name: string): string {
  return FIELD_LABELS[name] ?? name.replace(/_/g, ' ').replace(/\b\w/g, (c) => c.toUpperCase());
}

function displayValue(value: unknown): string {
  if (value === null || value === undefined || value === '') return '—';
  if (typeof value === 'object') return JSON.stringify(value, null, 2);
  return String(value);
}

export default function Extract({ documentId, documentName, onJumpPage, onHighlightSnippet }: Props) {
  const [preset, setPreset] = useState<Preset>('invoice');
  const [customFields, setCustomFields] = useState<CustomField[]>([{ name: '', type: 'string', description: '' }]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [report, setReport] = useState<ExtractReport | null>(null);

  const updateField = (idx: number, patch: Partial<CustomField>) => {
    setCustomFields((prev) => prev.map((f, i) => (i === idx ? { ...f, ...patch } : f)));
  };

  const run = async () => {
    if (!documentId) return;
    setError('');
    let body: Record<string, unknown>;
    if (preset === 'custom') {
      const fields = customFields
        .map((f) => ({ ...f, name: f.name.trim() }))
        .filter((f) => f.name.length > 0);
      if (!fields.length) {
        setError('Add at least one field name for a custom schema.');
        return;
      }
      body = {
        name: 'custom',
        schema: {
          type: 'object',
          properties: Object.fromEntries(
            fields.map((f) => [
              f.name,
              { type: f.type, description: f.description.trim() || f.name.replace(/_/g, ' ') },
            ])
          ),
        },
      };
    } else {
      body = { preset, name: preset };
    }
    setLoading(true);
    try {
      const res = await api<ExtractReport>(`/documents/${documentId}/extract`, {
        method: 'POST',
        body: JSON.stringify(body),
      });
      setReport(res);
    } catch (e: any) {
      setError(e?.message ?? 'EXTRACTION FAILED');
    } finally {
      setLoading(false);
    }
  };

  const download = async (format: 'csv' | 'json') => {
    if (!report) return;
    setError('');
    try {
      const blob = await apiBlob(`/extractions/${report.id}/export?format=${format}`);
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `docmind-extraction-${report.id.slice(0, 8)}.${format}`;
      a.click();
      URL.revokeObjectURL(url);
    } catch (e: any) {
      setError(e?.message ?? 'EXPORT FAILED');
    }
  };

  if (!documentId) {
    return (
      <div className="p-5 font-mono text-xs text-muted">
        OPEN A READY DOCUMENT TO EXTRACT FIELDS WITH PROVENANCE.
      </div>
    );
  }

  const entries = Object.entries(report?.result ?? {});

  return (
    <div className="p-5 overflow-auto h-full space-y-5">
      <div>
        <p className="font-mono text-[11px] uppercase tracking-wider text-muted">
          FIELD EXTRACTION · PROVENANCE CHECKED
        </p>
        {documentName && <p className="text-xs text-muted mt-0.5 break-all">{documentName}</p>}
      </div>

      <div className="rounded-xl border border-edge bg-subtle/60 p-3.5 space-y-3">
        <div className="flex flex-wrap gap-1.5">
          {PRESETS.map((p) => (
            <button
              key={p.id}
              type="button"
              onClick={() => setPreset(p.id)}
              className={`rounded-md border px-2.5 py-1.5 font-mono text-[10px] font-semibold min-h-[34px] ${
                preset === p.id
                  ? 'border-action bg-action text-white'
                  : 'border-edge bg-surface text-ink hover:border-action'
              }`}
            >
              {p.label}
            </button>
          ))}
        </div>

        {preset === 'custom' && (
          <div className="space-y-2">
            {customFields.map((field, idx) => (
              <div key={idx} className="grid grid-cols-1 sm:grid-cols-[1fr_auto] gap-2">
                <div className="grid grid-cols-1 sm:grid-cols-[1fr_1fr] gap-2">
                  <label className="block">
                    <span className="block font-mono text-[10px] uppercase tracking-wider text-muted mb-1">
                      FIELD NAME
                    </span>
                    <input
                      value={field.name}
                      onChange={(e) => updateField(idx, { name: e.target.value })}
                      placeholder="po_number"
                      className="w-full rounded-lg border border-edge bg-surface text-ink px-2.5 py-2 font-mono text-xs min-h-[38px]"
                    />
                  </label>
                  <label className="block">
                    <span className="block font-mono text-[10px] uppercase tracking-wider text-muted mb-1">
                      DESCRIPTION
                    </span>
                    <input
                      value={field.description}
                      onChange={(e) => updateField(idx, { description: e.target.value })}
                      placeholder="Purchase order reference"
                      className="w-full rounded-lg border border-edge bg-surface text-ink px-2.5 py-2 text-xs min-h-[38px]"
                    />
                  </label>
                </div>
                <label className="block">
                  <span className="block font-mono text-[10px] uppercase tracking-wider text-muted mb-1">TYPE</span>
                  <select
                    value={field.type}
                    onChange={(e) => updateField(idx, { type: e.target.value as CustomField['type'] })}
                    className="w-full rounded-lg border border-edge bg-surface text-ink px-2 py-2 font-mono text-xs min-h-[38px]"
                  >
                    <option value="string">string</option>
                    <option value="number">number</option>
                    <option value="date">date</option>
                    <option value="boolean">boolean</option>
                  </select>
                </label>
              </div>
            ))}
            <div className="flex gap-1.5">
              <button
                type="button"
                onClick={() => setCustomFields((prev) => [...prev, { name: '', type: 'string', description: '' }])}
                className="rounded-md border border-edge bg-surface px-2.5 py-1 font-mono text-[10px] font-semibold text-ink min-h-[30px] hover:border-action"
              >
                + ADD FIELD
              </button>
              {customFields.length > 1 && (
                <button
                  type="button"
                  onClick={() => setCustomFields((prev) => prev.slice(0, -1))}
                  className="rounded-md border border-edge bg-surface px-2.5 py-1 font-mono text-[10px] font-semibold text-muted min-h-[30px] hover:border-danger-edge hover:text-danger-ink"
                >
                  REMOVE LAST
                </button>
              )}
            </div>
          </div>
        )}

        <button
          type="button"
          onClick={() => void run()}
          disabled={loading}
          className="w-full rounded-lg bg-action text-white px-4 py-2.5 font-mono text-xs font-semibold min-h-[42px] hover:opacity-95 disabled:opacity-50"
        >
          {loading ? 'EXTRACTING FIELDS…' : 'RUN EXTRACTION'}
        </button>
      </div>

      <ProgressBar label="READING DOCUMENT · VERIFYING QUOTES" active={loading} />
      {error && (
        <p className="rounded-lg border border-danger-edge bg-danger-bg text-danger-ink p-3 font-mono text-xs">
          {error}
        </p>
      )}

      {report && (
        <div className="space-y-3">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <p className="font-mono text-[10px] uppercase tracking-wider text-muted">
              {report.name.toUpperCase()} · {entries.length} FIELDS
              {report.usage?.model ? ` · ${report.usage.model}` : ''}
            </p>
            <div className="flex gap-1.5">
              <button
                type="button"
                onClick={() => void download('csv')}
                className="rounded-md border border-edge bg-surface px-2.5 py-1.5 font-mono text-[10px] font-semibold text-ink min-h-[34px] hover:border-action hover:text-action"
              >
                EXPORT CSV
              </button>
              <button
                type="button"
                onClick={() => void download('json')}
                className="rounded-md border border-edge bg-surface px-2.5 py-1.5 font-mono text-[10px] font-semibold text-ink min-h-[34px] hover:border-action hover:text-action"
              >
                EXPORT JSON
              </button>
            </div>
          </div>

          <div className="grid grid-cols-1 gap-2.5">
            {entries.map(([name, field]) => {
              const source = field.source;
              const verified = Boolean(source?.verified);
              const squares = CONFIDENCE_SQUARES[field.confidence] ?? 1;
              return (
                <div
                  key={name}
                  className={`rounded-xl border bg-surface p-3.5 space-y-2 ${
                    verified ? 'border-edge' : 'border-dashed border-warn-edge'
                  }`}
                >
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <span className="font-mono text-[10px] uppercase tracking-wider text-muted">
                      {fieldLabel(name)}
                    </span>
                    <div className="flex items-center gap-2">
                      <span
                        className="flex items-center gap-0.5"
                        title={`${field.confidence} confidence`}
                        aria-label={`${field.confidence} confidence`}
                      >
                        {[0, 1, 2].map((i) => (
                          <span
                            key={i}
                            className={`inline-block h-2.5 w-2.5 border border-ink/60 ${
                              i < squares ? 'bg-ink' : 'bg-transparent'
                            }`}
                          />
                        ))}
                      </span>
                      {source && (
                        <button
                          type="button"
                          onClick={() => {
                            if (source.quote) onHighlightSnippet({ page: source.page, snippet: source.quote });
                            onJumpPage(source.page);
                          }}
                          className="rounded bg-evidence text-evidence-ink px-1.5 py-0.5 font-mono text-[10px] font-semibold min-h-[24px]"
                        >
                          P.{source.page}
                        </button>
                      )}
                    </div>
                  </div>

                  <p className="text-base font-medium text-ink break-words whitespace-pre-wrap">
                    {displayValue(field.value)}
                  </p>

                  {source?.quote && (
                    <p className="font-serif text-xs text-ink/80 leading-relaxed border-l-2 border-evidence pl-2.5">
                      “{source.quote}”
                    </p>
                  )}
                  {!verified && (
                    <p className="font-mono text-[10px] uppercase tracking-wider text-warn-ink">
                      QUOTE NOT VERIFIED IN DOCUMENT · TREAT AS LOW TRUST
                    </p>
                  )}
                </div>
              );
            })}
          </div>
        </div>
      )}
    </div>
  );
}
