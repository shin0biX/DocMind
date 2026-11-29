import { jsx as _jsx, jsxs as _jsxs } from "react/jsx-runtime";
import { useEffect, useRef, useState } from 'react';
import { api } from '../../lib/api';
import ProgressBar from '../../components/ProgressBar';
export default function Library({ docs, onOpen, onRefresh }) {
    const inputRef = useRef(null);
    const [dragging, setDragging] = useState(false);
    const [uploading, setUploading] = useState(false);
    const [deleting, setDeleting] = useState(false);
    const [confirmId, setConfirmId] = useState(null);
    const [error, setError] = useState('');
    useEffect(() => {
        if (!docs.some((d) => !['ready', 'failed'].includes(d.status)))
            return;
        const timer = window.setInterval(onRefresh, 1000);
        return () => window.clearInterval(timer);
    }, [docs, onRefresh]);
    async function upload(files) {
        const list = Array.from(files);
        if (!list.length)
            return;
        setError('');
        setUploading(true);
        try {
            const form = new FormData();
            for (const file of list)
                form.append('files', file);
            await api('/documents', { method: 'POST', body: form });
            onRefresh();
        }
        catch (err) {
            setError(`UPLOAD FAILED · ${err instanceof Error ? err.message : 'UNKNOWN ERROR'}`);
        }
        finally {
            setUploading(false);
            if (inputRef.current)
                inputRef.current.value = '';
        }
    }
    async function remove(id) {
        setError('');
        setDeleting(true);
        try {
            await api(`/documents/${id}`, { method: 'DELETE' });
            setConfirmId(null);
            onRefresh();
        }
        catch (err) {
            setError(`DELETE FAILED · ${err instanceof Error ? err.message : 'UNKNOWN ERROR'}`);
        }
        finally {
            setDeleting(false);
        }
    }
    return (_jsxs("div", { className: "min-h-screen bg-bone text-ink font-sans flex flex-col", children: [_jsxs("header", { className: "bg-ink text-bone h-14 flex items-center px-6 shrink-0", children: [_jsx("div", { className: "w-5 h-5 bg-evidence mr-3" }), _jsx("span", { className: "font-bold tracking-tight", children: "DOCMIND" }), _jsx("span", { className: "font-mono text-xs text-bone/70 ml-4", children: "LIBRARY" })] }), _jsxs("main", { className: "flex-1 max-w-5xl w-full mx-auto p-6 md:p-10", children: [_jsxs("div", { className: "flex items-end justify-between gap-4 mb-8", children: [_jsxs("div", { children: [_jsx("p", { className: "font-mono text-xs uppercase tracking-widest text-muted mb-2", children: "DOCUMENT WORKBENCH" }), _jsx("h1", { className: "text-4xl md:text-5xl font-bold tracking-tight", children: "Your files" })] }), _jsx("button", { onClick: () => inputRef.current?.click(), className: "bg-action text-white border-2 border-ink px-5 font-mono text-xs font-bold min-h-[44px] shadow-[3px_3px_0_#111]", children: "UPLOAD PDF" })] }), _jsx("input", { ref: inputRef, type: "file", accept: ".pdf,.docx,.txt,application/pdf,application/vnd.openxmlformats-officedocument.wordprocessingml.document,text/plain", multiple: true, className: "hidden", onChange: (e) => e.target.files && upload(e.target.files) }), _jsxs("section", { "aria-label": "Upload documents", onDragOver: (e) => { e.preventDefault(); setDragging(true); }, onDragLeave: () => setDragging(false), onDrop: (e) => {
                            e.preventDefault();
                            setDragging(false);
                            upload(e.dataTransfer.files);
                        }, className: `border-3 border-dashed border-ink bg-paper p-10 md:p-16 text-center ${dragging ? 'bg-evidence' : ''}`, children: [_jsx("p", { className: "font-mono text-sm font-bold mb-3", children: dragging ? 'DROP TO UPLOAD' : 'DRAG FILES HERE' }), _jsx("p", { className: "text-muted mb-5", children: "PDF, DOCX or TXT \u00B7 up to 25 MB \u00B7 multiple files supported" }), _jsx("button", { onClick: () => inputRef.current?.click(), disabled: uploading, className: "bg-ink text-bone border-2 border-ink px-6 font-mono text-xs font-bold min-h-[44px] disabled:opacity-50", children: uploading ? 'UPLOADING…' : 'CHOOSE FILES' })] }), _jsx(ProgressBar, { label: "UPLOADING FILES", active: uploading }), error && _jsx("p", { className: "border-3 border-ink bg-evidence p-3 mt-5 font-mono text-xs font-bold", children: error }), _jsxs("section", { className: "mt-10", children: [_jsxs("div", { className: "flex items-center justify-between mb-3", children: [_jsxs("h2", { className: "font-mono text-xs uppercase tracking-widest", children: ["LIBRARY \u00B7 ", docs.length, " FILES"] }), _jsx("button", { onClick: onRefresh, className: "font-mono text-xs underline min-h-[44px]", children: "REFRESH" })] }), docs.length === 0 ? (_jsx("div", { className: "border-3 border-ink bg-surface p-6 font-mono text-sm text-muted", children: "NO DOCUMENTS YET" })) : (_jsx("div", { className: "space-y-3", children: docs.map((doc) => (_jsxs("div", { className: "border-3 border-ink bg-paper", children: [_jsxs("div", { className: "flex items-stretch", children: [_jsxs("button", { onClick: () => doc.status === 'ready' && onOpen(doc.id), disabled: doc.status !== 'ready', className: "flex-1 p-4 flex items-center justify-between gap-4 text-left min-h-[44px] enabled:hover:bg-evidence disabled:opacity-70", children: [_jsx("span", { className: "font-bold break-all", children: doc.name }), _jsxs("span", { className: "font-mono text-[11px] uppercase tracking-wider shrink-0", children: [doc.status, " \u00B7 ", doc.page_count ?? '—', " PP"] })] }), _jsx("button", { onClick: () => onOpen(doc.id), disabled: doc.status !== 'ready', "aria-label": `Open ${doc.name}`, className: "border-l-3 border-ink px-4 bg-action text-white font-mono text-[11px] font-bold min-h-[44px] hover:bg-ink disabled:opacity-50", children: "OPEN" }), !doc.is_demo && (_jsx("button", { onClick: () => setConfirmId(confirmId === doc.id ? null : doc.id), disabled: deleting, "aria-label": `Delete ${doc.name}`, className: "border-l-3 border-ink px-4 bg-surface font-mono text-[11px] font-bold min-h-[44px] hover:bg-evidence disabled:opacity-50", children: "DELETE" }))] }), confirmId === doc.id && (_jsxs("div", { className: "border-t-3 border-dashed border-ink p-3 flex flex-wrap items-center gap-3 font-mono text-[11px]", children: [_jsxs("span", { className: "font-bold", children: ["DELETE ", doc.name, "?"] }), _jsx("button", { onClick: () => remove(doc.id), disabled: deleting, className: "bg-action text-white border-2 border-ink px-3 min-h-[44px] font-bold disabled:opacity-50", children: deleting ? 'DELETING…' : 'CONFIRM DELETE' }), _jsx("button", { onClick: () => setConfirmId(null), className: "border-2 border-ink px-3 min-h-[44px] hover:bg-evidence", children: "CANCEL" })] }))] }, doc.id))) }))] })] })] }));
}
