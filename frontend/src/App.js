import { jsx as _jsx, jsxs as _jsxs } from "react/jsx-runtime";
import { useState } from 'react';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { api } from './lib/api';
import { useAppStore } from './app/store';
const STATUS_LABEL = {
    uploaded: 'UPLOADED', parsing: 'PARSING', ocr: 'OCR', chunking: 'CHUNKING',
    embedding: 'EMBEDDING', ready: 'READY', failed: 'FAILED',
};
function Library() {
    const qc = useQueryClient();
    const setActive = useAppStore((s) => s.setActiveDocument);
    const active = useAppStore((s) => s.activeDocumentId);
    const [drag, setDrag] = useState(false);
    const { data: docs = [] } = useQuery({ queryKey: ['docs'], queryFn: () => api('/documents') });
    const upload = useMutation({
        mutationFn: async (files) => {
            const form = new FormData();
            Array.from(files).forEach((f) => form.append('files', f));
            const token = localStorage.getItem('dm_access');
            const res = await fetch('/api/v1/documents', {
                method: 'POST',
                body: form,
                headers: token ? { Authorization: `Bearer ${token}` } : {},
            });
            if (!res.ok)
                throw new Error('Upload failed');
            return res.json();
        },
        onSuccess: () => qc.invalidateQueries({ queryKey: ['docs'] }),
    });
    return (_jsxs("div", { className: "min-h-screen bg-bone text-ink font-sans", onDragOver: (e) => { e.preventDefault(); setDrag(true); }, onDragLeave: () => setDrag(false), onDrop: (e) => { e.preventDefault(); setDrag(false); upload.mutate(e.dataTransfer.files); }, children: [_jsxs("header", { className: "bg-ink text-bone h-14 flex items-center px-6 justify-between", children: [_jsxs("div", { className: "flex items-center gap-3", children: [_jsx("div", { className: "w-5 h-5 bg-evidence" }), _jsx("span", { className: "font-bold tracking-tight", children: "DOCMIND" })] }), _jsx("div", { className: "font-mono text-xs uppercase tracking-widest", children: "CASE FILE WORKBENCH" })] }), drag && _jsx("div", { className: "fixed inset-0 z-50 border-4 border-dashed border-action bg-bone/90 flex items-center justify-center", children: _jsx("p", { className: "font-mono text-2xl tracking-widest", children: "DROP TO UPLOAD" }) }), _jsxs("main", { className: "p-8 max-w-5xl mx-auto", children: [_jsx("h1", { className: "text-5xl font-bold tracking-tight mb-2", children: "Library" }), _jsx("p", { className: "font-mono text-xs uppercase tracking-widest text-muted mb-8", children: "upload documents \u00B7 ask questions \u00B7 cite evidence" }), _jsxs("label", { className: "block border-3 border-ink bg-paper p-8 mb-8 cursor-pointer hard-shadow", children: [_jsx("input", { type: "file", multiple: true, className: "hidden", onChange: (e) => e.target.files && upload.mutate(e.target.files) }), _jsx("span", { className: "font-mono text-sm uppercase tracking-widest", children: "+ DROP FILES OR CLICK TO BROWSE" })] }), _jsxs("div", { className: "space-y-3", children: [docs.map((doc) => (_jsxs("button", { onClick: () => setActive(doc.id), className: `w-full flex items-center justify-between border-3 border-ink bg-paper p-4 text-left ${active === doc.id ? 'hard-shadow' : ''}`, children: [_jsxs("div", { children: [_jsx("p", { className: "font-semibold", children: doc.name }), _jsxs("p", { className: "font-mono text-xs text-muted uppercase", children: [doc.page_count ?? '—', " PP \u00B7 ", doc.chunk_count, " CHUNKS"] })] }), _jsx("span", { className: `font-mono text-xs px-2 py-1 border-2 border-ink ${doc.status === 'ready' ? 'bg-evidence' : 'bg-bone'}`, children: STATUS_LABEL[doc.status] ?? doc.status.toUpperCase() })] }, doc.id))), docs.length === 0 && _jsx("div", { className: "border-3 border-dashed border-ink p-8 text-center font-mono text-sm text-muted", children: "NO DOCUMENTS \u2014 UPLOAD ONE ABOVE" })] })] })] }));
}
const queryClient = new QueryClient();
export default function App() {
    return _jsx(QueryClientProvider, { client: queryClient, children: _jsx(Library, {}) });
}
