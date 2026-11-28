import { jsx as _jsx, jsxs as _jsxs } from "react/jsx-runtime";
import { useState, useEffect, useRef } from 'react';
import { useQuery } from '@tanstack/react-query';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { api } from './lib/api';
import { useAppStore } from './app/store';
import PageMap from './features/pagemap/PageMap';
import Viewer from './features/viewer/Viewer';
import Ask from './features/ask/Ask';
import Summary from './features/summary/Summary';
import Extract from './features/extract/Extract';
import ApiDrawer from './features/api-drawer/ApiDrawer';
function fetchSSE(body, handlers, signal) {
    const token = localStorage.getItem('dm_access');
    return fetch('/api/v1/chat', {
        method: 'POST', signal,
        headers: { 'Content-Type': 'application/json', ...(token ? { Authorization: `Bearer ${token}` } : {}) },
        body: JSON.stringify(body),
    }).then(async (res) => {
        const reader = res.body?.getReader();
        if (!reader)
            return;
        const dec = new TextDecoder();
        let buf = '';
        while (true) {
            const { done, value } = await reader.read();
            if (done)
                break;
            buf += dec.decode(value, { stream: true });
            const parts = buf.split('\n\n');
            buf = parts.pop() ?? '';
            for (const part of parts) {
                const event = part.match(/event: (\w+)/)?.[1];
                const dataLine = part.match(/data: (.+)/)?.[1];
                if (event && dataLine && handlers[event])
                    handlers[event](JSON.parse(dataLine));
            }
        }
    });
}
function Workbench() {
    const activeId = useAppStore((s) => s.activeDocumentId);
    const [tab, setTab] = useState('ask');
    const [apiOpen, setApiOpen] = useState(false);
    const [page, setPage] = useState(1);
    const [heat, setHeat] = useState({});
    const [streaming, setStreaming] = useState(false);
    const [answer, setAnswer] = useState('');
    const [headline, setHeadline] = useState('');
    const [citations, setCitations] = useState([]);
    const [grounding, setGrounding] = useState(null);
    const [usage, setUsage] = useState(null);
    const ctrl = useRef(null);
    const { data: docs = [] } = useQuery({ queryKey: ['docs'], queryFn: () => api('/documents') });
    const doc = docs.find((d) => d.id === activeId);
    const { data: pages = [] } = useQuery({
        queryKey: ['pages', activeId], queryFn: () => api(`/documents/${activeId}/pages`), enabled: !!activeId,
    });
    useEffect(() => { if (!activeId && docs.length)
        useAppStore.getState().setActiveDocument(docs[0].id); }, [docs, activeId]);
    const ask = (question) => {
        if (!activeId)
            return;
        setAnswer('');
        setHeadline('');
        setCitations([]);
        setGrounding(null);
        setUsage(null);
        setHeat({});
        setStreaming(true);
        ctrl.current = new AbortController();
        fetchSSE({ document_ids: [activeId], question }, {
            status: () => { },
            heat: (d) => setHeat(d.page_heat),
            token: (d) => setAnswer((a) => a + d.text),
            citations: (d) => { setCitations(d.citations); setGrounding(d.grounding); },
            usage: (d) => { setUsage(d); setHeadline(d.headline ?? ''); },
            done: () => setStreaming(false),
        }, ctrl.current.signal).finally(() => setStreaming(false));
    };
    return (_jsxs("div", { className: "min-h-screen bg-bone text-ink font-sans flex flex-col", children: [_jsxs("header", { className: "bg-ink text-bone h-14 flex items-center px-6 justify-between shrink-0", children: [_jsxs("div", { className: "flex items-center gap-3", children: [_jsx("div", { className: "w-5 h-5 bg-evidence" }), _jsx("span", { className: "font-bold tracking-tight", children: "DOCMIND" }), _jsxs("span", { className: "font-mono text-xs text-bone/70 ml-4", children: [doc?.name ?? 'NO DOCUMENT', " \u00B7 ", doc?.page_count ?? 0, " PP"] })] }), _jsxs("div", { className: "flex items-center gap-4 font-mono text-xs uppercase tracking-widest", children: [_jsx("button", { onClick: () => useAppStore.getState().setActiveDocument(null), children: "LIBRARY" }), _jsx("button", { onClick: () => setApiOpen(true), children: "API" }), _jsxs("span", { children: ["$", usage?.cost_usd ?? '—'] }), _jsx("span", { children: "\u2318K" })] })] }), _jsxs("main", { className: "flex-1 grid grid-cols-[1fr_480px] max-[1280px]:grid-cols-[1fr_400px] max-[1024px]:grid-cols-1 overflow-hidden", children: [_jsxs("div", { className: "p-6 overflow-auto border-r-3 border-ink", children: [_jsx(PageMap, { pageCount: doc?.page_count ?? 0, heat: heat, currentPage: page, onSelect: setPage }), _jsx(Viewer, { pages: pages, current: page, onNavigate: setPage })] }), _jsxs("div", { className: "bg-surface overflow-hidden flex flex-col", children: [_jsx("div", { className: "flex border-b-3 border-ink shrink-0", children: ['ask', 'summary', 'extract'].map((t) => (_jsx("button", { onClick: () => setTab(t), className: `flex-1 px-4 py-3 font-mono text-xs uppercase tracking-widest min-h-[44px] ${tab === t ? 'bg-ink text-bone' : 'bg-surface'}`, children: t }, t))) }), _jsxs("div", { className: "flex-1 overflow-hidden", children: [tab === 'ask' && _jsx(Ask, { onSubmit: ask, streaming: streaming, answer: answer, headline: headline, citations: citations, grounding: grounding, usage: usage }), tab === 'summary' && _jsx(Summary, { documentId: activeId }), tab === 'extract' && _jsx(Extract, { documentId: activeId })] })] })] }), _jsx(ApiDrawer, { open: apiOpen, onClose: () => setApiOpen(false) })] }));
}
const queryClient = new QueryClient();
export default function App() {
    return _jsx(QueryClientProvider, { client: queryClient, children: _jsx(Workbench, {}) });
}
