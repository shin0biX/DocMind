import { useState } from 'react';
import { api } from '../../lib/api';

export default function ApiDrawer({ open, onClose }: { open: boolean; onClose: () => void }) {
  const [key, setKey] = useState<string | null>(null);

  const create = async () => {
    const res = await api<any>('/api-keys', { method: 'POST', body: JSON.stringify({ name: 'demo' }) });
    setKey(res.secret);
  };

  if (!open) return null;
  const curl = `curl -X POST http://localhost:8000/api/v1/chat \\
  -H "Authorization: Bearer ${key ?? '<YOUR_KEY>'}" \\
  -H "Content-Type: application/json" \\
  -d '{"document_ids":["<DOC_ID>"],"question":"What is the total?"}'`;

  return (
    <div className="fixed inset-0 z-50 bg-ink/80 flex justify-end" onClick={onClose}>
      <div className="w-full max-w-xl bg-surface border-l-3 border-ink p-6 overflow-auto" onClick={(e) => e.stopPropagation()}>
        <div className="flex justify-between items-center mb-6">
          <h2 className="text-2xl font-bold">TRY THE API</h2>
          <button onClick={onClose} className="w-11 h-11 border-2 border-ink">×</button>
        </div>
        <button onClick={create} className="bg-action text-white px-6 py-3 font-mono min-h-[44px]">CREATE API KEY</button>
        {key && <p className="mt-4 font-mono text-xs break-all bg-paper border-3 border-ink p-3">{key}</p>}
        <h3 className="font-mono text-xs uppercase tracking-widest mt-8 mb-2">CHAT (SSE)</h3>
        <pre className="bg-ink text-bone p-4 font-mono text-xs whitespace-pre-wrap">{curl}</pre>
      </div>
    </div>
  );
}