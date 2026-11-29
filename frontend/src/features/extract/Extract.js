import { jsx as _jsx, jsxs as _jsxs } from "react/jsx-runtime";
import { useState } from 'react';
import { api } from '../../lib/api';
import ProgressBar from '../../components/ProgressBar';
export default function Extract({ documentId }) {
    const [preset, setPreset] = useState('invoice');
    const [data, setData] = useState(null);
    const [loading, setLoading] = useState(false);
    const run = async () => {
        if (!documentId)
            return;
        setLoading(true);
        try {
            const res = await api(`/documents/${documentId}/extract`, {
                method: 'POST', body: JSON.stringify({ preset }),
            });
            setData(res.result);
        }
        finally {
            setLoading(false);
        }
    };
    const exportJson = () => {
        const blob = new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' });
        const a = document.createElement('a');
        a.href = URL.createObjectURL(blob);
        a.download = 'extraction.json';
        a.click();
    };
    return (_jsxs("div", { className: "p-6 overflow-auto h-full", children: [_jsx("p", { className: "font-mono text-xs uppercase tracking-widest text-muted mb-4", children: "EXTRACT \u00B7 STRUCTURED FIELDS" }), _jsx("div", { className: "flex gap-2 mb-6", children: ['invoice', 'contract'].map((p) => (_jsx("button", { onClick: () => setPreset(p), className: `px-4 py-2 border-2 border-ink font-mono text-xs uppercase min-h-[44px] ${preset === p ? 'bg-ink text-bone' : 'bg-paper'}`, children: p }, p))) }), _jsx("button", { onClick: run, disabled: loading, className: "bg-action text-white px-6 py-3 font-mono font-bold min-h-[44px]", children: loading ? 'EXTRACTING…' : 'RUN' }), _jsx(ProgressBar, { label: "EXTRACTING FIELDS", active: loading }), data && (_jsx("div", { className: "mt-6 grid grid-cols-1 sm:grid-cols-2 gap-3", children: Object.entries(data).map(([field, item]) => (_jsxs("div", { className: `border-3 border-ink bg-paper p-3 ${item.source && !item.source.verified ? 'border-dashed' : ''}`, children: [_jsx("p", { className: "font-mono text-[11px] uppercase tracking-wider text-muted", children: field.replace(/_/g, ' ') }), _jsx("p", { className: "text-lg font-semibold mt-1", children: String(item.value ?? '—') }), _jsxs("div", { className: "flex items-center gap-2 mt-2", children: [[0, 1, 2].map((i) => (_jsx("span", { className: `w-3 h-3 border-2 border-ink ${i < (item.confidence === 'high' ? 3 : item.confidence === 'medium' ? 2 : 1) ? 'bg-evidence' : ''}` }, i))), item.source && _jsxs("span", { className: "bg-evidence border-2 border-ink px-2 font-mono text-[10px]", children: ["P.", item.source.page] })] })] }, field))) })), data && _jsx("button", { onClick: exportJson, className: "mt-6 border-3 border-ink bg-paper px-6 py-3 font-mono min-h-[44px]", children: "EXPORT JSON" })] }));
}
