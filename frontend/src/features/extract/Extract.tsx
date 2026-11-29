import { useState } from 'react';
import { api } from '../../lib/api';
import ProgressBar from '../../components/ProgressBar';

interface Props { documentId: string | null }

export default function Extract({ documentId }: Props) {
  const [preset, setPreset] = useState('invoice');
  const [data, setData] = useState<any>(null);
  const [loading, setLoading] = useState(false);

  const run = async () => {
    if (!documentId) return;
    setLoading(true);
    try {
      const res = await api<any>(`/documents/${documentId}/extract`, {
        method: 'POST', body: JSON.stringify({ preset }),
      });
      setData(res.result);
    } finally { setLoading(false); }
  };

  const exportJson = () => {
    const blob = new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' });
    const a = document.createElement('a');
    a.href = URL.createObjectURL(blob); a.download = 'extraction.json'; a.click();
  };

  return (
    <div className="p-6 overflow-auto h-full">
      <p className="font-mono text-xs uppercase tracking-widest text-muted mb-4">EXTRACT · STRUCTURED FIELDS</p>
      <div className="flex gap-2 mb-6">
        {['invoice', 'contract'].map((p) => (
          <button key={p} onClick={() => setPreset(p)}
            className={`px-4 py-2 border-2 border-ink font-mono text-xs uppercase min-h-[44px] ${preset === p ? 'bg-ink text-bone' : 'bg-paper'}`}>
            {p}
          </button>
        ))}
      </div>
      <button onClick={run} disabled={loading} className="bg-action text-white px-6 py-3 font-mono font-bold min-h-[44px]">
        {loading ? 'EXTRACTING…' : 'RUN'}
      </button>

      <ProgressBar label="EXTRACTING FIELDS" active={loading} />

      {data && (
        <div className="mt-6 grid grid-cols-1 sm:grid-cols-2 gap-3">
          {Object.entries(data).map(([field, item]: [string, any]) => (
            <div key={field} className={`border-3 border-ink bg-paper p-3 ${item.source && !item.source.verified ? 'border-dashed' : ''}`}>
              <p className="font-mono text-[11px] uppercase tracking-wider text-muted">{field.replace(/_/g, ' ')}</p>
              <p className="text-lg font-semibold mt-1">{String(item.value ?? '—')}</p>
              <div className="flex items-center gap-2 mt-2">
                {[0, 1, 2].map((i) => (
                  <span key={i} className={`w-3 h-3 border-2 border-ink ${i < (item.confidence === 'high' ? 3 : item.confidence === 'medium' ? 2 : 1) ? 'bg-evidence' : ''}`} />
                ))}
                {item.source && <span className="bg-evidence border-2 border-ink px-2 font-mono text-[10px]">P.{item.source.page}</span>}
              </div>
            </div>
          ))}
        </div>
      )}
      {data && <button onClick={exportJson} className="mt-6 border-3 border-ink bg-paper px-6 py-3 font-mono min-h-[44px]">EXPORT JSON</button>}
    </div>
  );
}