import { useEffect, useState } from 'react';
import type {
  AnswerStatus,
  Citation,
  ClaimItem,
  ComponentStatus,
  QuestionComponentItem,
} from '../ask/Ask';

const COMP_STATUS_BADGE: Record<ComponentStatus, { label: string; className: string }> = {
  supported: { label: 'SUPPORTED', className: 'bg-success-bg text-success-ink border-success-edge' },
  partial: { label: 'PARTIAL', className: 'bg-subtle text-ink border-edge' },
  unsupported: { label: 'UNSUPPORTED', className: 'bg-warn-bg text-warn-ink border-warn-edge' },
  not_answerable: { label: 'UNANSWERED', className: 'bg-subtle text-muted border-edge border-dashed' },
  verification_failed: { label: 'VERIFICATION FAILED', className: 'bg-warn-bg text-warn-ink border-warn-edge' },
  failed: { label: 'FAILED', className: 'bg-warn-bg text-warn-ink border-warn-edge' },
};

function claimBadge(claim: ClaimItem): { label: string; className: string } {
  const status = claim.status ?? (claim.supported ? 'supported' : 'unsupported');
  if (status === 'supported') {
    return { label: 'SUPPORTED', className: 'bg-success-bg text-success-ink border-success-edge' };
  }
  if (status === 'partial') {
    return { label: 'PARTIAL', className: 'bg-subtle text-ink border-edge' };
  }
  if (status === 'not_answerable') {
    return { label: 'UNANSWERED PART', className: 'bg-subtle text-muted border-edge border-dashed' };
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
  components?: QuestionComponentItem[];
  answerStatus?: AnswerStatus | null;
  fullyGrounded?: boolean | null;
  grounding: { supported: number; total: number; partial?: number; unsupported?: number; error?: number } | null;
  selectedIndex: number | null;
  onSelectIndex: (idx: number) => void;
  onJumpToCitation: (c: Citation) => void;
}

export default function EvidenceInspector({
  citations,
  claims,
  components = [],
  answerStatus = null,
  fullyGrounded = null,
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
  const supportedParts = components.filter((c) => c.status === 'supported').length;
  const isFullyGrounded =
    fullyGrounded ??
    (Boolean(grounding && grounding.total > 0 && grounding.supported === grounding.total) &&
      !components.some((c) => c.status !== 'supported'));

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
        {((grounding && grounding.total > 0) || components.length > 0) && (
          <div className="flex flex-wrap items-center gap-1.5">
            {components.length > 1 && (
              <span
                className={`inline-flex items-center rounded-full border px-2.5 py-0.5 font-mono text-[10px] font-semibold ${
                  isFullyGrounded
                    ? 'bg-success-bg border-success-edge text-success-ink'
                    : 'bg-warn-bg border-warn-edge text-warn-ink'
                }`}
              >
                {supportedParts}/{components.length} PARTS SUPPORTED
              </span>
            )}
            {grounding && grounding.total > 0 && (
              <span
                className={`inline-flex items-center rounded-full border px-2.5 py-0.5 font-mono text-[10px] font-semibold ${
                  isFullyGrounded
                    ? 'bg-success-bg border-success-edge text-success-ink'
                    : 'bg-warn-bg border-warn-edge text-warn-ink'
                }`}
              >
                {grounding.supported}/{grounding.total} VERIFIED
              </span>
            )}
            {(grounding?.error ?? 0) > 0 && (
              <span className="inline-flex items-center rounded-full bg-warn-bg border border-warn-edge px-2.5 py-0.5 font-mono text-[10px] font-semibold text-warn-ink">
                {grounding?.error} UNVERIFIED
              </span>
            )}
            {(grounding?.partial ?? 0) > 0 && (
              <span className="inline-flex items-center rounded-full bg-subtle border border-edge px-2.5 py-0.5 font-mono text-[10px] font-semibold text-ink">
                {grounding?.partial} PARTIAL
              </span>
            )}
            {answerStatus === 'failed' && (
              <span className="inline-flex items-center rounded-full bg-warn-bg border border-warn-edge px-2.5 py-0.5 font-mono text-[10px] font-semibold text-warn-ink">
                FAILED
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

      {(components.length > 1 || components.some((c) => c.status !== 'supported')) && (
        <section className="space-y-2.5">
          <h3 className="font-mono text-[11px] uppercase tracking-wider text-muted border-b border-edge pb-2">
            QUESTION COMPONENTS ({supportedParts}/{components.length} SUPPORTED)
          </h3>
          <div className="space-y-2">
            {components.map((comp) => {
              const badge = COMP_STATUS_BADGE[comp.status] ?? COMP_STATUS_BADGE.not_answerable;
              return (
                <div key={comp.id} className="rounded-lg border border-edge bg-surface p-3 space-y-1.5">
                  <div className="flex items-center justify-between gap-2">
                    <span className={`rounded-full border px-2 py-0.5 font-mono text-[9px] font-semibold uppercase ${badge.className}`}>
                      {badge.label}
                    </span>
                    {comp.pages && comp.pages.length > 0 && (
                      <span className="font-mono text-[10px] text-muted">
                        {comp.pages.map((p) => `P.${p}`).join(', ')}
                      </span>
                    )}
                  </div>
                  <p className="text-xs font-medium text-ink leading-relaxed">{comp.question}</p>
                  {comp.evidence_required && (
                    <p className="text-[11px] text-muted leading-snug">
                      Required: {comp.evidence_required}
                    </p>
                  )}
                  {comp.reason && (
                    <p className="font-mono text-[10px] text-muted">STATUS: {comp.reason}</p>
                  )}
                </div>
              );
            })}
          </div>
        </section>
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
