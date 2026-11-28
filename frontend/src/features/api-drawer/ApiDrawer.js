import { jsx as _jsx, jsxs as _jsxs } from "react/jsx-runtime";
import { useState } from 'react';
import { api } from '../../lib/api';
export default function ApiDrawer({ open, onClose }) {
    const [key, setKey] = useState(null);
    const create = async () => {
        const res = await api('/api-keys', { method: 'POST', body: JSON.stringify({ name: 'demo' }) });
        setKey(res.secret);
    };
    if (!open)
        return null;
    const curl = `curl -X POST http://localhost:8000/api/v1/chat \\
  -H "Authorization: Bearer ${key ?? '<YOUR_KEY>'}" \\
  -H "Content-Type: application/json" \\
  -d '{"document_ids":["<DOC_ID>"],"question":"What is the total?"}'`;
    return (_jsx("div", { className: "fixed inset-0 z-50 bg-ink/80 flex justify-end", onClick: onClose, children: _jsxs("div", { className: "w-full max-w-xl bg-surface border-l-3 border-ink p-6 overflow-auto", onClick: (e) => e.stopPropagation(), children: [_jsxs("div", { className: "flex justify-between items-center mb-6", children: [_jsx("h2", { className: "text-2xl font-bold", children: "TRY THE API" }), _jsx("button", { onClick: onClose, className: "w-11 h-11 border-2 border-ink", children: "\u00D7" })] }), _jsx("button", { onClick: create, className: "bg-action text-white px-6 py-3 font-mono min-h-[44px]", children: "CREATE API KEY" }), key && _jsx("p", { className: "mt-4 font-mono text-xs break-all bg-paper border-3 border-ink p-3", children: key }), _jsx("h3", { className: "font-mono text-xs uppercase tracking-widest mt-8 mb-2", children: "CHAT (SSE)" }), _jsx("pre", { className: "bg-ink text-bone p-4 font-mono text-xs whitespace-pre-wrap", children: curl })] }) }));
}
