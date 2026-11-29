import { jsx as _jsx, jsxs as _jsxs } from "react/jsx-runtime";
import { useState } from 'react';
import { api } from '../../lib/api';
import ProgressBar from '../../components/ProgressBar';
export default function Summary({ documentId }) {
    const [data, setData] = useState(null);
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState('');
    const run = async (refresh = false) => {
        if (!documentId)
            return;
        setLoading(true);
        setError('');
        try {
            const res = await api(`/documents/${documentId}/summarize`, {
                method: 'POST', body: JSON.stringify({ refresh }),
            });
            setData(res.result);
        }
        catch (e) {
            setError(e.message);
        }
        finally {
            setLoading(false);
        }
    };
    return (_jsxs("div", { className: "p-6 overflow-auto h-full", children: [_jsx("p", { className: "font-mono text-xs uppercase tracking-widest text-muted mb-4", children: "SUMMARY \u00B7 TL;DR" }), data && (_jsxs("div", { className: "space-y-6", children: [_jsx("p", { className: "text-2xl font-semibold leading-snug", children: data.tldr }), _jsxs("div", { children: [_jsx("h3", { className: "font-mono text-xs uppercase tracking-widest border-b-2 border-ink pb-2 mb-3", children: "KEY POINTS" }), _jsx("ul", { className: "space-y-3", children: (data.key_points ?? []).map((p, i) => (_jsxs("li", { className: "flex gap-3", children: [_jsx("span", { className: "bg-evidence border-2 border-ink px-2 font-mono text-xs h-6", children: p.pages?.join(',') ?? '—' }), _jsx("span", { className: "text-sm", children: p.text })] }, i))) })] }), _jsxs("div", { children: [_jsx("h3", { className: "font-mono text-xs uppercase tracking-widest border-b-2 border-ink pb-2 mb-3", children: "ACTION ITEMS" }), _jsx("ul", { className: "space-y-3", children: (data.action_items ?? []).map((p, i) => (_jsxs("li", { className: "flex gap-3 items-start", children: [_jsx("span", { className: "w-4 h-4 border-2 border-ink shrink-0 mt-1" }), _jsxs("span", { className: "text-sm", children: [p.text, " ", p.owner && _jsxs("em", { className: "text-muted", children: ["\u2014 ", p.owner] })] })] }, i))) })] })] })), !data && !loading && _jsx("div", { className: "border-3 border-dashed border-ink p-8 text-center font-mono text-sm text-muted", children: "NO SUMMARY YET" }), _jsx(ProgressBar, { label: "SUMMARIZING DOCUMENT", active: loading }), error && _jsx("p", { className: "text-red-700 font-mono text-sm mt-3", children: error }), _jsx("button", { onClick: () => run(false), disabled: loading, className: "mt-6 bg-action text-white px-6 py-3 font-mono font-bold min-h-[44px]", children: loading ? 'GENERATING…' : (data ? 'REGENERATE' : 'SUMMARIZE') })] }));
}
