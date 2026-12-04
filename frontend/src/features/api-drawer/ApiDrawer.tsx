import { useEffect, useState } from 'react';
import { api } from '../../lib/api';

interface ApiKeyItem {
  id: string;
  name: string;
  prefix: string;
  last_used_at: string | null;
}

export default function ApiDrawer({ open, onClose }: { open: boolean; onClose: () => void }) {
  const [keys, setKeys] = useState<ApiKeyItem[]>([]);
  const [name, setName] = useState('default');
  const [secret, setSecret] = useState<string | null>(null);
  const [copied, setCopied] = useState<string | null>(null);
  const [error, setError] = useState('');

  const loadKeys = async () => {
    try {
      setKeys(await api<ApiKeyItem[]>('/api-keys'));
    } catch {
      setKeys([]);
    }
  };

  useEffect(() => {
    if (open) void loadKeys();
  }, [open]);

  if (!open) return null;

  const baseUrl = typeof window !== 'undefined' ? window.location.origin : 'http://localhost:8000';
  const keyPlaceholder = secret ?? '<YOUR_API_KEY>';

  const create = async () => {
    setError('');
    try {
      const res = await api<{ id: string; secret: string }>('/api-keys', {
        method: 'POST',
        body: JSON.stringify({ name: name.trim() || 'default' }),
      });
      setSecret(res.secret);
      await loadKeys();
    } catch (err) {
      setError(err instanceof Error ? err.message : 'COULD NOT CREATE KEY');
    }
  };

  const revoke = async (id: string) => {
    setError('');
    try {
      await api(`/api-keys/${id}`, { method: 'DELETE' });
      setKeys((prev) => prev.filter((k) => k.id !== id));
    } catch (err) {
      setError(err instanceof Error ? err.message : 'COULD NOT REVOKE KEY');
    }
  };

  const copy = async (id: string, text: string) => {
    try {
      await navigator.clipboard.writeText(text);
      setCopied(id);
      window.setTimeout(() => setCopied((c) => (c === id ? null : c)), 1500);
    } catch {
      // Clipboard unavailable in insecure contexts
    }
  };

  const uploadCurl = `curl -X POST ${baseUrl}/api/v1/documents \\
  -H "X-API-Key: ${keyPlaceholder}" \\
  -F "files=@document.pdf"`;

  const chatCurl = `curl -N -X POST ${baseUrl}/api/v1/chat \\
  -H "X-API-Key: ${keyPlaceholder}" \\
  -H "Content-Type: application/json" \\
  -d '{"document_ids":["<DOC_ID>"],"question":"What is the total?"}'`;

  const summarizeCurl = `curl -X POST ${baseUrl}/api/v1/documents/<DOC_ID>/summarize \\
  -H "X-API-Key: ${keyPlaceholder}" \\
  -H "Content-Type: application/json" \\
  -d '{}'`;

  const exportPdfCurl = `curl -L ${baseUrl}/api/v1/conversations/<CONV_ID>/export?format=pdf \\
  -H "X-API-Key: ${keyPlaceholder}" -o chat-report.pdf`;

  return (
    <div className="fixed inset-0 z-50 bg-ink/80 flex justify-end" onClick={onClose}>
      <div
        role="dialog"
        aria-label="API access"
        className="w-full max-w-xl bg-surface border-l-3 border-ink p-6 overflow-auto"
        onClick={(e) => e.stopPropagation()}
      >
        <div className="flex justify-between items-center mb-6">
          <h2 className="text-2xl font-bold">TRY THE API</h2>
          <button onClick={onClose} aria-label="Close API drawer" className="w-11 h-11 border-2 border-ink font-mono">×</button>
        </div>

        <div className="flex gap-2">
          <input
            aria-label="API key name"
            value={name}
            onChange={(e) => setName(e.target.value)}
            placeholder="Key label"
            className="flex-1 border-2 border-ink bg-paper px-3 font-mono text-xs min-h-[44px]"
          />
          <button onClick={() => void create()} className="bg-action text-white px-5 font-mono text-xs font-bold min-h-[44px]">
            CREATE API KEY
          </button>
        </div>

        {error && <p className="mt-3 border-2 border-dashed border-ink bg-evidence p-2 font-mono text-xs">{error}</p>}

        {secret && (
          <div className="mt-4 bg-paper border-3 border-ink p-3">
            <div className="flex items-center justify-between gap-2 mb-1">
              <span className="font-mono text-[10px] uppercase tracking-widest text-muted">COPY NOW · SHOWN ONCE</span>
              <button
                type="button"
                onClick={() => void copy('secret', secret)}
                className="border-2 border-ink px-3 font-mono text-[10px] min-h-[44px] hover:bg-evidence"
              >
                {copied === 'secret' ? 'COPIED' : 'COPY'}
              </button>
            </div>
            <p className="font-mono text-xs break-all">{secret}</p>
          </div>
        )}

        {keys.length > 0 && (
          <div className="mt-5 space-y-2">
            <p className="font-mono text-xs uppercase tracking-widest text-muted">ACTIVE KEYS</p>
            {keys.map((k) => (
              <div key={k.id} className="border-2 border-ink bg-paper px-3 py-2 flex items-center justify-between gap-2 font-mono text-xs">
                <div>
                  <span className="font-bold">{k.name}</span>
                  <span className="text-muted ml-2">{k.prefix}…</span>
                </div>
                <button
                  type="button"
                  onClick={() => void revoke(k.id)}
                  className="border-2 border-ink px-3 min-h-[44px] hover:bg-evidence text-[11px]"
                >
                  REVOKE
                </button>
              </div>
            ))}
          </div>
        )}

        {[
          { id: 'upload', title: 'UPLOAD', cmd: uploadCurl },
          { id: 'chat', title: 'CHAT (SSE)', cmd: chatCurl },
          { id: 'summarize', title: 'SUMMARIZE', cmd: summarizeCurl },
          { id: 'export', title: 'EXPORT CHAT PDF', cmd: exportPdfCurl },
        ].map((item) => (
          <div key={item.id} className="mt-6">
            <div className="flex items-center justify-between mb-2">
              <h3 className="font-mono text-xs uppercase tracking-widest">{item.title}</h3>
              <button
                type="button"
                onClick={() => void copy(item.id, item.cmd)}
                className="border-2 border-ink px-3 font-mono text-[10px] min-h-[44px] hover:bg-evidence"
              >
                {copied === item.id ? 'COPIED' : 'COPY'}
              </button>
            </div>
            <pre className="bg-ink text-bone p-4 font-mono text-xs whitespace-pre-wrap break-all">{item.cmd}</pre>
          </div>
        ))}
      </div>
    </div>
  );
}
