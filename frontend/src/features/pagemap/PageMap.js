import { jsxs as _jsxs, jsx as _jsx } from "react/jsx-runtime";
import { useEffect, useRef } from 'react';
export default function PageMap({ pageCount, heat, currentPage, onSelect, processing }) {
    const ref = useRef(null);
    useEffect(() => {
        const el = ref.current?.querySelector(`[data-page="${currentPage}"]`);
        el?.focus();
    }, [currentPage]);
    const onKeyDown = (e) => {
        if (!['ArrowRight', 'ArrowLeft'].includes(e.key))
            return;
        e.preventDefault();
        const next = Math.min(pageCount, Math.max(1, currentPage + (e.key === 'ArrowRight' ? 1 : -1)));
        onSelect(next);
    };
    return (_jsxs("section", { "aria-label": "Page map", className: "mb-6", children: [_jsxs("div", { className: "flex items-center justify-between mb-3", children: [_jsxs("h2", { className: "font-mono text-xs uppercase tracking-widest", children: ["PAGE MAP \u00B7 ", pageCount, " PP"] }), _jsxs("div", { className: "flex gap-4 font-mono text-[11px] uppercase tracking-wider", children: [_jsxs("span", { children: [_jsx("i", { className: "inline-block w-3 h-3 bg-evidence border-2 border-ink mr-1" }), "ANSWER LIVES HERE"] }), _jsxs("span", { children: [_jsx("i", { className: "inline-block w-3 h-3 bg-[#FBF2A0] border-2 border-ink mr-1" }), "NOT RELEVANT"] }), _jsxs("span", { children: [_jsx("i", { className: "inline-block w-3 h-3 border-4 border-action mr-1" }), "VIEWING"] })] })] }), _jsx("div", { ref: ref, onKeyDown: onKeyDown, className: "grid gap-2 grid-cols-16 max-[1024px]:grid-cols-8 max-[640px]:flex max-[640px]:overflow-x-auto", children: Array.from({ length: pageCount }, (_, i) => i + 1).map((page) => {
                    const state = heat[String(page)] === 2 ? 'hit' : heat[String(page)] === 1 ? 'warm' : 'idle';
                    const cls = state === 'hit' ? 'bg-evidence hard-shadow' : state === 'warm' ? 'bg-[#FBF2A0]' : 'bg-paper';
                    return (_jsxs("button", { "data-page": page, onClick: () => onSelect(page), "aria-label": `Page ${page}`, "aria-current": currentPage === page ? 'true' : undefined, className: `aspect-[3/4] border-2 border-ink p-1 flex flex-col justify-between ${cls} ${currentPage === page ? 'outline outline-4 outline-action' : ''} ${processing ? 'animate-pulse' : ''}`, children: [_jsxs("span", { className: "block space-y-0.5", children: [_jsx("i", { className: "block h-0.5 bg-ink/30" }), _jsx("i", { className: "block h-0.5 bg-ink/30" }), _jsx("i", { className: "block h-0.5 bg-ink/30" })] }), _jsxs("span", { className: "font-mono text-[10px] text-ink", children: ["P.", page] })] }, page));
                }) })] }));
}
