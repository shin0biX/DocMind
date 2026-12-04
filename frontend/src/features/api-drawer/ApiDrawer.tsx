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
      if (navigator.clipboard?.writeText) {
        await navigator.clipboard.writeText(text);
      } else {
        const ta = document.createElement('textarea');
        ta.value = text;
        ta.style.position = 'fixed';
        ta.style.opacity = '0';
        document.body.appendChild(ta);
        ta.select();
        document.execCommand('copy');
        document.body.removeChild(ta);
      }
      setCopied(id);
      window.setTimeout(() => setCopied((c) => (c === id ? null : c)), 1500);
    } catch {
      // Clipboard unavailable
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
    <div className="fixed inset-0 z-50 bg-slate-950/50 backdrop-blur-[1px] flex justify-end" onClick={onClose}>
      <div
        role="dialog"
        aria-label="API access"
        className="w-full max-w-xl bg-surface text-ink border-l border-edge p-6 overflow-auto shadow-sheet"
        onClick={(e) => e.stopPropagation()}
      >
        <div className="flex justify-between items-center mb-6">
          <h2 className="text-lg font-semibold tracking-tight">TRY THE API</h2>
          <button
            type="button"
            onClick={onClose}
            aria-label="Close API drawer"
            className="w-9 h-9 rounded-lg border border-edge bg-subtle hover:bg-canvas font-mono text-muted hover:text-ink"
          >
            ×
          </button>
        </div>

        <div className="flex gap-2">
          <input
            aria-label="API key name"
            value={name}
            onChange={(e) => setName(e.target.value)}
            placeholder="Key label"
            className="flex-1 rounded-lg border border-edge bg-subtle text-ink px-3 font-mono text-xs min-h-[42px]"
          />
          <button
            type="button"
            onClick={() => void create()}
            className="rounded-lg bg-action text-white px-4 font-mono text-xs font-semibold min-h-[42px] hover:opacity-95"
          >
            CREATE API KEY
          </button>
        </div>

        {error && (
          <p className="mt-3 rounded-lg border border-danger-edge bg-danger-bg text-danger-ink p-2.5 font-mono text-xs">
            {error}
          </p>
        )}

        {secret && (
          <div className="mt-4 rounded-xl bg-subtle border border-action/40 p-3.5">
            <div className="flex items-center justify-between gap-2 mb-1">
              <span className="font-mono text-[10px] uppercase tracking-wider text-action font-semibold">
                COPY NOW · SHOWN ONCE
              </span>
              <button
                type="button"
                onClick={() => void copy('secret', secret)}
                className="rounded-md border border-edge bg-surface px-2.5 font-mono text-[10px] min-h-[34px] hover:border-action"
              >
                {copied === 'secret' ? 'COPIED' : 'COPY'}
              </button>
            </div>
            <p className="font-mono text-xs break-all text-ink">{secret}</p>
          </div>
        )}

        {keys.length > 0 && (
          <div className="mt-5 space-y-2">
            <p className="font-mono text-[11px] uppercase tracking-wider text-muted">ACTIVE KEYS</p>
            {keys.map((k) => (
              <div key={k.id} className="rounded-lg border border-edge bg-subtle px-3 py-2 flex items-center justify-between gap-2 font-mono text-xs">
                <div>
                  <span className="font-semibold text-ink">{k.name}</span>
                  <span className="text-muted ml-2">{k.prefix}…</span>
                </div>
                <button
                  type="button"
                  onClick={() => void revoke(k.id)}
                  className="rounded-md border border-edge bg-surface px-2.5 min-h-[34px] hover:text-red-600 text-[11px]"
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
              <h3 className="font-mono text-[11px] uppercase tracking-wider text-muted">{item.title}</h3>
              <button
                type="button"
                onClick={() => void copy(item.id, item.cmd)}
                className="rounded-md border border-edge bg-subtle px-2.5 font-mono text-[10px] min-h-[32px] hover:border-action"
              >
                {copied === item.id ? 'COPIED' : 'COPY'}
              </button>
            </div>
            <pre className="rounded-lg bg-slate-900 text-slate-100 border border-edge p-3.5 font-mono text-xs whitespace-pre-wrap break-all">
              {item.cmd}
            </pre>
          </div>
        ))}
      </div>
    </div>
  );
}
