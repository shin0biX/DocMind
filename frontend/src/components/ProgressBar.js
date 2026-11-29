import { jsx as _jsx, jsxs as _jsxs } from "react/jsx-runtime";
export default function ProgressBar({ label, active }) {
    if (!active)
        return null;
    return (_jsxs("div", { className: "border-3 border-ink bg-paper p-3", role: "status", "aria-live": "polite", children: [_jsx("p", { className: "font-mono text-[11px] uppercase tracking-widest mb-2", children: label }), _jsx("div", { className: "h-3 border-2 border-ink bg-bone overflow-hidden", children: _jsx("div", { className: "dm-progress-fill h-full bg-action" }) })] }));
}
