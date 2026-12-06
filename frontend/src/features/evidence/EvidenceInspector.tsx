import { useEffect, useState } from 'react';
import type { Citation, ClaimItem } from '../ask/Ask';

function claimBadge(claim: ClaimItem): { label: string; className: string } {
  const status = claim.status ?? (claim.supported ? 'supported' : 'unsupported');
  if (status === 'supported') {
    return { label: 'SUPPORTED', className: 'bg-success-bg text-success-ink border-success-edge' };
  }
  if (status === 'partial') {
    return { label: 'PARTIAL', className: 'bg-subtle text-ink border-edge' };
  }
  if (status === 'error') {
    return { label: 'UNVERIFIED', className: 'bg-warn-bg text-warn-ink border-warn-edge' };
  }
  // A claim that cites a source the evidence does not back is not the same as a
  // claim with no citation at all.
  if (claim.markers.length > 0) {
    return { label: 'NOT SUPPORTED', className: 'bg-warn-bg text-warn-ink border-warn-edge' };
  }
  return { label: 'NO SOURCE', className: 'bg-warn-bg text-warn-ink border-warn-edge' };
}

interface Props {
  citations: Citation[];
  claims: ClaimItem[];
  grounding: { supported: number; total: number; partial?: number; unsupported?: number; error?: number } | null;
  selectedIndex: number | null;
  onSelectIndex: (idx: number) => void;
  onJumpToCitation: (c: Citation) => void;
}

export default function EvidenceInspector({
  citations,
  claims,
  grounding,
  selectedIndex,
  onSelectIndex,
  onJumpToCitation,
}: Props) {
  const [fallbackIdx, setFallbackIdx] = useState(0);

  useEffect(() => {
    setFallbackIdx(0);
  }, [citations.length]);

  const activeIdx =
    selectedIndex !== null && selectedIndex >= 0 && selectedIndex < citations.length
      ? selectedIndex
      : fallbackIdx;
  const active = citations[activeIdx] ?? null;

  return (
    <div className="p-5 overflow-auto h-full space-y-5">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div>
          <p className="font-mono text-[11px] uppercase tracking-wider text-muted">
            EVIDENCE INSPECTOR
          </p>
          <p className="text-xs text-muted mt-0.5">
            Inspect verified source spans, surrounding document context, and claim support.
          </p>
        </div>
        {grounding && grounding.total > 0 && (
          <div className="flex flex-wrap items-center gap-1.5">
            <span className="inline-flex items-center rounded-full bg-success-bg border border-success-edge px-2.5 py-0.5 font-mono text-[10px] font-semibold text-success-ink">
              {grounding.supported}/{grounding.total} VERIFIED
            </span>
            {(grounding.error ?? 0) > 0 && (
              <span className="inline-flex items-center rounded-full bg-warn-bg border border-warn-edge px-2.5 py-0.5 font-mono text-[10px] font-semibold text-warn-ink">
                {grounding.error} UNVERIFIED
              </span>
            )}
            {(grounding.partial ?? 0) > 0 && (
              <span className="inline-flex items-center rounded-full bg-subtle border border-edge px-2.5 py-0.5 font-mono text-[10px] font-semibold text-ink">
                {grounding.partial} PARTIAL
              </span>
            )}
          </div>
        )}
      </div>

      {citations.length === 0 ? (
        <div className="rounded-xl border border-dashed border-edge bg-subtle/60 p-7 text-center">
          <p className="text-sm font-medium text-ink mb-1">No citations to inspect yet</p>
          <p className="text-xs text-muted">
            Ask a document question or click Inspect on any citation badge to examine surrounding text.
          </p>
        </div>
      ) : (
        <>
          <div className="flex flex-wrap gap-1.5" role="tablist" aria-label="Cited sources">
            {citations.map((c, idx) => {
              const selected = idx === activeIdx;
              return (
                <button
                  key={`${c.n}-${idx}`}
                  type="button"
                  onClick={() => {
                    setFallbackIdx(idx);
                    onSelectIndex(idx);
                  }}
                  className={`rounded-lg border px-2.5 py-1.5 font-mono text-[11px] font-medium transition-colors min-h-[36px] ${
                    selected
                      ? 'bg-action text-white border-action shadow-soft'
                      : 'bg-surface text-ink border-edge hover:border-action'
                  }`}
                >
                  [{c.n}] P.{c.page_start}
                </button>
              );
            })}
          </div>

          {active && (
            <div className="rounded-xl border border-edge bg-surface shadow-soft overflow-hidden">
              <div className="px-4 py-3 border-b border-edge bg-subtle/70 flex flex-wrap items-center justify-between gap-2">
                <div className="min-w-0 flex-1">
                  <div className="flex flex-wrap items-center gap-1.5">
                    <span className="rounded bg-evidence text-evidence-ink px-2 py-0.5 font-mono text-[10px] font-semibold">
                      P.{active.page_start}
                      {active.page_end && active.page_end > active.page_start ? `–${active.page_end}` : ''}
                    </span>
                    {active.document_name && (
                      <span className="font-mono text-[11px] font-medium text-ink truncate">
                        {active.document_name}
                      </span>
                    )}
                  </div>
                  {active.section && (
                    <p className="font-mono text-[10px] text-muted mt-1 truncate">
                      Section: {active.section}
                    </p>
                  )}
                </div>

                <span
                  className={`rounded-full border px-2.5 py-0.5 font-mono text-[10px] font-semibold uppercase ${
                    active.verified === false
                      ? 'bg-warn-bg text-warn-ink border-warn-edge'
                      : 'bg-success-bg text-success-ink border-success-edge'
                  }`}
                >
                  {active.verified === false ? 'PARTIAL MATCH' : 'VERIFIED SOURCE'}
                </span>
              </div>

              <div className="p-4 space-y-3">
                {active.context_before && (
                  <div>
                    <p className="font-mono text-[9px] uppercase tracking-wider text-muted mb-1">
                      PRECEDING CONTEXT
                    </p>
                    <p className="font-serif text-xs leading-relaxed text-muted bg-subtle/40 rounded-lg p-2.5 border border-edge/60">
                      …{active.context_before}
                    </p>
                  </div>
                )}

                <div>
                  <p className="font-mono text-[9px] uppercase tracking-wider text-action font-semibold mb-1">
                    CITED EXCERPT
                  </p>
                  <blockquote className="font-serif text-sm leading-relaxed text-ink bg-evidence/25 border-l-4 border-action rounded-r-lg p-3">
                    {active.snippet}
                  </blockquote>
                </div>

                {active.context_after && (
                  <div>
                    <p className="font-mono text-[9px] uppercase tracking-wider text-muted mb-1">
                      FOLLOWING CONTEXT
                    </p>
                    <p className="font-serif text-xs leading-relaxed text-muted bg-subtle/40 rounded-lg p-2.5 border border-edge/60">
                      {active.context_after}…
                    </p>
                  </div>
                )}

                <button
                  type="button"
                  onClick={() => onJumpToCitation(active)}
                  className="w-full rounded-lg bg-action text-white px-4 py-2 font-mono text-xs font-semibold min-h-[40px] hover:opacity-95 shadow-soft"
                >
                  JUMP &amp; HIGHLIGHT IN VIEWER (P.{active.page_start})
                </button>
              </div>
            </div>
          )}
        </>
      )}

      {claims.length > 0 && (
        <section className="space-y-2.5">
          <h3 className="font-mono text-[11px] uppercase tracking-wider text-muted border-b border-edge pb-2">
            SENTENCE VERIFICATION ({claims.filter((c) => (c.status ? c.status === 'supported' : c.supported)).length}/{claims.length})
          </h3>
          <div className="space-y-2">
            {claims.map((claim, idx) => {
              const badge = claimBadge(claim);
              return (
              <div
                key={idx}
                className="rounded-lg border border-edge bg-surface p-3 space-y-1.5"
              >
                <div className="flex items-center justify-between gap-2">
                  <span
                    className={`rounded-full border px-2 py-0.5 font-mono text-[9px] font-semibold uppercase ${badge.className}`}
                  >
                    {badge.label}
                  </span>
                  {claim.markers.length > 0 && (
                    <div className="flex gap-1">
                      {claim.markers.map((marker) => {
                        const citIdx = citations.findIndex((c) => c.n === marker);
                        return (
                          <button
                            key={marker}
                            type="button"
                            disabled={citIdx === -1}
                            onClick={() => {
                              if (citIdx !== -1) {
                                setFallbackIdx(citIdx);
                                onSelectIndex(citIdx);
                                onJumpToCitation(citations[citIdx]);
                              }
                            }}
                            className="rounded bg-subtle border border-edge px-1.5 py-0.5 font-mono text-[10px] text-action hover:border-action disabled:opacity-50"
                          >
                            [{marker}]
                          </button>
                        );
                      })}
                    </div>
                  )}
                </div>
                <p className="text-xs leading-relaxed text-ink">
                  {claim.text.replace(/\*\*/g, '').replace(/^[-*]\s+/, '').trim()}
                </p>
                {claim.reason && (
                  <p className="font-mono text-[10px] text-muted">
                    {claim.verifier === 'entailment' ? 'VERIFIER' : 'CHECK'}: {claim.reason}
                  </p>
                )}
              </div>
              );
            })}
          </div>
        </section>
      )}
    </div>
  );
}
