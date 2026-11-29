import { jsx as _jsx, jsxs as _jsxs } from "react/jsx-runtime";
import { useEffect, useRef, useState } from 'react';
import { api } from '../../lib/api';
import ProgressBar from '../../components/ProgressBar';
export default function QuestionBank({ documentId }) {
    const fileRef = useRef(null);
    const [banks, setBanks] = useState([]);
    const [busy, setBusy] = useState(false);
    const [error, setError] = useState('');
    const [count, setCount] = useState(10);
    const [pasted, setPasted] = useState('');
    const load = async () => {
        if (!documentId)
            return;
        try {
            setBanks(await api(`/documents/${documentId}/question-bank`));
        }
        catch {
            setError('COULD NOT LOAD QUESTION BANK');
        }
    };
    useEffect(() => {
        void load();
        if (!banks.some((b) => b.status === 'processing'))
            return;
        const timer = window.setInterval(() => void load(), 1500);
        return () => window.clearInterval(timer);
    }, [documentId, banks]);
    async function upload(files) {
        if (!documentId || !files.length)
            return;
        setBusy(true);
        setError('');
        try {
            const form = new FormData();
            for (const file of files)
                form.append('files', file);
            await api(`/documents/${documentId}/question-bank/upload`, { method: 'POST', body: form });
            await load();
        }
        catch (err) {
            setError(`UPLOAD FAILED · ${err instanceof Error ? err.message : 'UNKNOWN ERROR'}`);
        }
        finally {
            setBusy(false);
            if (fileRef.current)
                fileRef.current.value = '';
        }
    }
    async function generate() {
        if (!documentId)
            return;
        setBusy(true);
        setError('');
        try {
            await api(`/documents/${documentId}/question-bank/generate`, {
                method: 'POST', body: JSON.stringify({ count }),
            });
            await load();
        }
        catch (err) {
            setError(`GENERATION FAILED · ${err instanceof Error ? err.message : 'UNKNOWN ERROR'}`);
        }
        finally {
            setBusy(false);
        }
    }
    function exportBank(bank, format) {
        const body = format === 'json'
            ? JSON.stringify(bank, null, 2)
            : ['question,answer,confidence,pages', ...bank.items.map((item) => [
                    `"${String(item.question).replace(/"/g, '""')}"`,
                    `"${String(item.answer ?? '').replace(/"/g, '""')}"`,
                    item.status,
                    `"${(item.citations ?? []).map((c) => c.page_start).join(';')}"`,
                ].join(','))].join('\n');
        const blob = new Blob([body], { type: format === 'json' ? 'application/json' : 'text/csv' });
        const a = document.createElement('a');
        a.href = URL.createObjectURL(blob);
        a.download = `question-bank.${format}`;
        a.click();
    }
    return (_jsxs("div", { className: "p-6 overflow-auto h-full", children: [_jsx("p", { className: "font-mono text-xs uppercase tracking-widest text-muted mb-4", children: "QUESTION BANK \u00B7 ANSWERS WITH CITATIONS" }), _jsx("input", { ref: fileRef, type: "file", accept: ".txt,.csv,text/plain,text/csv", multiple: true, className: "hidden", onChange: (e) => e.target.files && upload(Array.from(e.target.files)) }), _jsxs("div", { className: "space-y-3 border-3 border-ink bg-paper p-4 mb-4", children: [_jsx("button", { onClick: () => fileRef.current?.click(), disabled: busy, className: "w-full bg-action text-white border-2 border-ink px-4 py-3 font-mono text-xs font-bold min-h-[44px] disabled:opacity-50", children: "UPLOAD QUESTIONS (.TXT / .CSV)" }), _jsx("label", { htmlFor: "pasted-questions", className: "block font-mono text-[11px] uppercase tracking-widest", children: "OR PASTE ONE QUESTION PER LINE" }), _jsx("textarea", { id: "pasted-questions", value: pasted, onChange: (e) => setPasted(e.target.value), rows: 3, className: "w-full border-2 border-ink bg-bone p-2 font-mono text-xs" }), _jsx("button", { onClick: () => {
                            const text = pasted.trim();
                            if (text)
                                upload([new File([text], 'pasted-questions.txt', { type: 'text/plain' })]);
                        }, disabled: busy || !pasted.trim(), className: "w-full border-3 border-ink bg-surface px-4 py-3 font-mono text-xs font-bold min-h-[44px] disabled:opacity-50", children: "USE PASTED QUESTIONS" }), _jsxs("div", { className: "flex items-center gap-2", children: [_jsx("label", { htmlFor: "q-count", className: "font-mono text-[11px] uppercase tracking-widest", children: "GENERATE" }), _jsx("input", { id: "q-count", type: "number", min: 1, max: 50, value: count, onChange: (e) => setCount(Number(e.target.value)), className: "w-20 border-2 border-ink bg-bone p-2 font-mono text-xs" }), _jsx("button", { onClick: () => void generate(), disabled: busy, className: "bg-ink text-bone border-2 border-ink px-4 py-3 font-mono text-xs font-bold min-h-[44px] disabled:opacity-50", children: "QUESTIONS FROM PDF" })] })] }), _jsx(ProgressBar, { label: busy ? 'PREPARING QUESTION BANK' : '', active: busy }), error && _jsx("p", { className: "border-3 border-dashed border-ink bg-evidence p-3 font-mono text-xs font-bold mb-4", children: error }), banks.length === 0 ? (_jsx("div", { className: "border-3 border-dashed border-ink p-8 text-center font-mono text-sm text-muted", children: "NO QUESTION BANK YET" })) : (_jsx("div", { className: "space-y-6", children: banks.map((bank) => (_jsxs("section", { className: "border-3 border-ink bg-paper", children: [_jsxs("header", { className: "flex items-center justify-between gap-3 border-b-3 border-ink p-3", children: [_jsxs("div", { children: [_jsxs("p", { className: "font-mono text-[11px] uppercase tracking-widest", children: [bank.source, " \u00B7 ", bank.item_count, " QUESTIONS"] }), _jsx("p", { className: "font-bold text-sm break-all", children: bank.name })] }), _jsx("span", { className: "bg-ink text-bone px-2 py-1 font-mono text-[10px] uppercase", children: bank.status })] }), _jsx(ProgressBar, { label: "ANSWERING QUESTIONS", active: bank.status === 'processing' }), _jsx("div", { className: "divide-y-2 divide-ink", children: bank.items.map((item, i) => (_jsxs("article", { className: "p-4", children: [_jsxs("p", { className: "font-mono text-[11px] uppercase tracking-wider text-muted", children: ["Q", i + 1] }), _jsx("p", { className: "text-base font-bold mb-2", children: item.question }), item.headline && _jsx("p", { className: "text-xl font-semibold mb-2", children: item.headline }), item.answer && _jsx("p", { className: "text-sm whitespace-pre-wrap", children: item.answer }), _jsxs("div", { className: "flex flex-wrap items-center gap-2 mt-3", children: [_jsx("span", { className: "font-mono text-[10px] uppercase border-2 border-ink px-2", children: item.status }), (item.citations ?? []).map((c) => (_jsxs("span", { className: "bg-evidence border-2 border-ink px-2 py-1 font-mono text-[10px] font-bold", children: ["P.", c.page_start] }, c.n)))] })] }, i))) }), _jsxs("footer", { className: "flex gap-2 border-t-3 border-ink p-3", children: [_jsx("button", { onClick: () => exportBank(bank, 'json'), className: "border-2 border-ink bg-surface px-4 py-2 font-mono text-[11px] min-h-[44px]", children: "EXPORT JSON" }), _jsx("button", { onClick: () => exportBank(bank, 'csv'), className: "border-2 border-ink bg-surface px-4 py-2 font-mono text-[11px] min-h-[44px]", children: "EXPORT CSV" })] })] }, bank.id))) }))] }));
}
