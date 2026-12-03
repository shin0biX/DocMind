import { useEffect, useState } from 'react';
import { api, apiText } from '../../lib/api';
import ProgressBar from '../../components/ProgressBar';
import type { ViewerHighlight } from '../viewer/Viewer';

interface CustomField {
  name: string;
  type: 'string' | 'number' | 'date';
  description: string;
}

interface Props {
  documentId: string | null;
  onSelectSource?: (highlight: ViewerHighlight) => void;
}

export default function Extract({ documentId, onSelectSource }: Props) {
  const [preset, setPreset] = useState<'invoice' | 'contract' | 'custom'>('invoice');
  const [customFields, setCustomFields] = useState<CustomField[]>([
    { name: 'party_a', type: 'string', description: 'Primary party name' },
    { name: 'effective_date', type: 'date', description: 'Agreement effective date' },
  ]);
  const [extractionId, setExtractionId] = useState<string | null>(null);
  const [data, setData] = useState<any>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    setExtractionId(null);
    setData(null);
    setError('');
  }, [documentId]);

  const run = async () => {
    if (!documentId) return;
    setLoading(true);
    setError('');
    try {
      const payload: Record<string, unknown> = preset === 'custom'
        ? {
          name: 'custom',
          schema: {
            type: 'object',
            properties: Object.fromEntries(
              customFields
                .filter((f) => f.name.trim())
                .map((f) => [
                  f.name.trim(),
                  {
                    type: f.type === 'date' ? 'string' : f.type,
                    ...(f.type === 'date' ? { format: 'date' } : {}),
                    description: f.description || f.name,
                  },
                ])
            ),
          },
        }
        : { preset };
      const res = await api<any>(`/documents/${documentId}/extract`, {
        method: 'POST',
        body: JSON.stringify(payload),
      });
      setExtractionId(res.id ?? null);
      setData(res.result);
    } catch (e: any) {
      setError(e.message);
    } finally {
      setLoading(false);
    }
  };

  const downloadBlob = (content: string, filename: string, mime: string) => {
    const blob = new Blob([content], { type: mime });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = filename;
    a.click();
    URL.revokeObjectURL(url);
  };

  const exportJson = async () => {
    if (extractionId) {
      const text = await apiText(`/extractions/${extractionId}/export?format=json`);
      downloadBlob(text, 'extraction.json', 'application/json');
      return;
    }
    downloadBlob(JSON.stringify(data, null, 2), 'extraction.json', 'application/json');
  };

  const exportCsv = async () => {
    if (extractionId) {
      const text = await apiText(`/extractions/${extractionId}/export?format=csv`);
      downloadBlob(text, 'extraction.csv', 'text/csv');
      return;
    }
    const rows = ['field,value,confidence,page,verified,quote'];
    for (const [k, v] of Object.entries(data ?? {}) as [string, any][]) {
      rows.push([
        k,
        JSON.stringify(v?.value ?? ''),
        v?.confidence ?? 'low',
        v?.source?.page ?? '',
        String(Boolean(v?.source?.verified)),
        JSON.stringify(v?.source?.quote ?? ''),
      ].join(','));
    }
    downloadBlob(rows.join('\n'), 'extraction.csv', 'text/csv');
  };

  return (
    <div className="p-6 overflow-auto h-full">
      <p className="font-mono text-xs uppercase tracking-widest text-muted mb-4">EXTRACT · STRUCTURED FIELDS</p>
      <div className="flex flex-wrap gap-2 mb-6">
        {(['invoice', 'contract', 'custom'] as const).map((p) => (
          <button
            key={p}
            onClick={() => setPreset(p)}
            className={`px-4 py-2 border-2 border-ink font-mono text-xs uppercase min-h-[44px] ${preset === p ? 'bg-ink text-bone' : 'bg-paper'}`}
          >
            {p}
          </button>
        ))}
      </div>

      {preset === 'custom' && (
        <div className="mb-6 space-y-2 border-3 border-ink bg-paper p-3">
          {customFields.map((field, idx) => (
            <div key={idx} className="grid grid-cols-[1fr_90px_1fr_44px] gap-2">
              <input
                aria-label={`Field name ${idx + 1}`}
                value={field.name}
                onChange={(e) => setCustomFields((prev) => prev.map((f, i) => i === idx ? { ...f, name: e.target.value } : f))}
                placeholder="field_name"
                className="border-2 border-ink px-2 py-2 font-mono text-xs min-h-[44px]"
              />
              <select
                aria-label={`Field type ${idx + 1}`}
                value={field.type}
                onChange={(e) => setCustomFields((prev) => prev.map((f, i) => i === idx ? { ...f, type: e.target.value as CustomField['type'] } : f))}
                className="border-2 border-ink px-2 py-2 font-mono text-xs min-h-[44px] bg-paper"
              >
                <option value="string">string</option>
                <option value="number">number</option>
                <option value="date">date</option>
              </select>
              <input
                aria-label={`Field description ${idx + 1}`}
                value={field.description}
                onChange={(e) => setCustomFields((prev) => prev.map((f, i) => i === idx ? { ...f, description: e.target.value } : f))}
                placeholder="Description"
                className="border-2 border-ink px-2 py-2 font-mono text-xs min-h-[44px]"
              />
              <button
                type="button"
                aria-label={`Remove field ${idx + 1}`}
                onClick={() => setCustomFields((prev) => prev.filter((_, i) => i !== idx))}
                className="border-2 border-ink font-mono text-xs min-h-[44px] hover:bg-evidence"
              >
                ×
              </button>
            </div>
          ))}
          <button
            type="button"
            onClick={() => setCustomFields((prev) => [...prev, { name: '', type: 'string', description: '' }])}
            className="border-2 border-ink px-3 py-2 font-mono text-xs min-h-[44px] hover:bg-evidence"
          >
            + ADD FIELD
          </button>
        </div>
      )}

      <button onClick={run} disabled={loading} className="bg-action text-white px-6 py-3 font-mono font-bold min-h-[44px]">
        {loading ? 'EXTRACTING…' : 'RUN'}
      </button>

      <ProgressBar label="EXTRACTING FIELDS" active={loading} />
      {error && <p className="border-3 border-dashed border-ink bg-evidence p-3 font-mono text-xs font-bold mt-4">{error}</p>}

      {data && (
        <div className="mt-6 grid grid-cols-1 sm:grid-cols-2 gap-3">
          {Object.entries(data).map(([field, item]: [string, any]) => {
            const unverified = Boolean(item.source && !item.source.verified);
            return (
              <button
                key={field}
                type="button"
                onClick={() => item.source?.page && onSelectSource?.({
                  page: item.source.page,
                  bboxes: item.source.bboxes,
                  quote: item.source.quote,
                  snippet: item.source.quote,
                } as ViewerHighlight)}
                className={`text-left border-3 border-ink bg-paper p-3 min-h-[44px] hover:bg-surface ${unverified ? 'border-dashed dm-hatched' : ''}`}
              >
                <p className="font-mono text-[11px] uppercase tracking-wider text-muted">{field.replace(/_/g, ' ')}</p>
                <p className="text-lg font-semibold mt-1 break-words">{String(item.value ?? '—')}</p>
                <div className="flex items-center gap-2 mt-2">
                  {[0, 1, 2].map((i) => (
                    <span
                      key={i}
                      className={`w-3 h-3 border-2 border-ink ${
                        i < (item.confidence === 'high' ? 3 : item.confidence === 'medium' ? 2 : 1) ? 'bg-evidence' : ''
                      }`}
                    />
                  ))}
                  {item.source && (
                    <span className="bg-evidence border-2 border-ink px-2 font-mono text-[10px]">
                      P.{item.source.page}{unverified ? ' · UNVERIFIED' : ''}
                    </span>
                  )}
                </div>
              </button>
            );
          })}
        </div>
      )}
      {data && (
        <div className="flex flex-wrap gap-3 mt-6">
          <button onClick={() => void exportCsv()} className="border-3 border-ink bg-paper px-6 py-3 font-mono min-h-[44px] hover:bg-evidence">
            EXPORT CSV
          </button>
          <button onClick={() => void exportJson()} className="border-3 border-ink bg-paper px-6 py-3 font-mono min-h-[44px] hover:bg-evidence">
            EXPORT JSON
          </button>
        </div>
      )}
    </div>
  );
}
