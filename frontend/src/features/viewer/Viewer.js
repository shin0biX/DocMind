import { jsx as _jsx, jsxs as _jsxs } from "react/jsx-runtime";
import { useEffect, useRef, useState } from 'react';
import { getDocument, GlobalWorkerOptions } from 'pdfjs-dist';
import workerSrc from 'pdfjs-dist/build/pdf.worker.min.mjs?url';
import { refreshGuestToken } from '../../lib/api';
GlobalWorkerOptions.workerSrc = workerSrc;
async function fetchFile(documentId) {
    const request = (token) => fetch(`/api/v1/documents/${documentId}/file`, {
        headers: token ? { Authorization: `Bearer ${token}` } : {},
    });
    let res = await request(localStorage.getItem('dm_access'));
    if (res.status === 401)
        res = await request(await refreshGuestToken());
    if (!res.ok)
        throw new Error(`API ${res.status}`);
    return res;
}
export default function Viewer({ documentId, pages, current, onNavigate }) {
    const canvasRef = useRef(null);
    const [pdf, setPdf] = useState(null);
    const [isPdf, setIsPdf] = useState(false);
    const [error, setError] = useState('');
    const pageCount = pdf?.numPages ?? pages.length;
    useEffect(() => {
        let cancelled = false;
        let loadingTask = null;
        setPdf(null);
        setIsPdf(false);
        setError('');
        if (!documentId)
            return;
        (async () => {
            try {
                const res = await fetchFile(documentId);
                const contentType = res.headers.get('content-type') || '';
                if (!contentType.includes('application/pdf'))
                    return;
                const data = await res.arrayBuffer();
                loadingTask = getDocument({ data });
                const loaded = await loadingTask.promise;
                if (cancelled)
                    return;
                setPdf(loaded);
                setIsPdf(true);
            }
            catch {
                if (!cancelled)
                    setError('PDF UNAVAILABLE');
            }
        })();
        return () => {
            cancelled = true;
            void loadingTask?.destroy();
        };
    }, [documentId]);
    useEffect(() => {
        if (!pdf)
            return;
        let cancelled = false;
        let renderTask = null;
        (async () => {
            try {
                const page = await pdf.getPage(current);
                if (cancelled || !canvasRef.current)
                    return;
                const viewport = page.getViewport({ scale: 1.5 });
                const canvas = canvasRef.current;
                const context = canvas.getContext('2d');
                if (!context)
                    return;
                canvas.width = Math.floor(viewport.width);
                canvas.height = Math.floor(viewport.height);
                const task = page.render({ canvas, canvasContext: context, viewport });
                renderTask = task;
                await task.promise;
            }
            catch {
                if (!cancelled)
                    setError('PAGE UNAVAILABLE');
            }
        })();
        return () => {
            cancelled = true;
            renderTask?.cancel();
        };
    }, [pdf, current]);
    const page = pages.find((p) => p.page_no === current);
    return (_jsxs("section", { className: "h-full flex flex-col", "aria-label": "Document viewer", children: [_jsxs("div", { className: "flex items-center gap-2 border-b-3 border-ink pb-3 mb-4", children: [_jsx("button", { onClick: () => onNavigate(Math.max(1, current - 1)), className: "w-11 h-11 border-2 border-ink bg-paper", "aria-label": "Previous page", children: "\u2190" }), _jsxs("span", { className: "bg-ink text-bone px-3 py-2 font-mono text-xs", children: ["P.", current, " / ", pageCount] }), _jsx("button", { onClick: () => onNavigate(Math.min(pageCount, current + 1)), className: "w-11 h-11 border-2 border-ink bg-paper", "aria-label": "Next page", children: "\u2192" })] }), _jsxs("div", { className: "flex-1 overflow-auto bg-[#E3DED0]", style: {
                    backgroundImage: 'linear-gradient(#D2CCBB 1px, transparent 1px), linear-gradient(90deg, #D2CCBB 1px, transparent 1px)',
                    backgroundSize: '32px 32px',
                }, children: [page?.is_scanned && !error && (_jsx("p", { className: "border-3 border-dashed border-ink bg-[#FBF2A0] p-3 m-4 mb-0 font-mono text-[11px] font-bold", children: "SCANNED PAGE \u00B7 NO TEXT LAYER \u00B7 OCR MAY IMPROVE THIS PAGE" })), error ? (_jsx("div", { className: "border-3 border-dashed border-ink bg-surface p-8 m-4 font-mono text-sm", children: error })) : isPdf ? (_jsx("canvas", { ref: canvasRef, "aria-label": `PDF page ${current}`, className: "bg-paper border-3 border-ink shadow-[8px_8px_0_#111] mx-auto m-4 max-w-full h-auto" })) : (_jsx("div", { className: "bg-paper border-3 border-ink shadow-[8px_8px_0_#111] p-8 m-4 min-h-[600px]", children: _jsx("p", { className: "font-serif text-base leading-loose whitespace-pre-wrap", children: page?.text ?? 'No page selected' }) }))] })] }));
}
