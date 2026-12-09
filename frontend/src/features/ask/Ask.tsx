import { useState } from 'react';
import MarkdownAnswer from '../../components/MarkdownAnswer';
import ProgressBar from '../../components/ProgressBar';
import type { BBox } from '../viewer/Viewer';

export interface Citation {
  n: number;
  chunk_id?: string;
  document_id?: string;
  document_name?: string;
  page_start: number;
  page_end?: number;
  snippet: string;
  context_before?: string;
  context_after?: string;
  verified?: boolean;
  verification_status?: 'verified' | 'partial';
  bboxes?: BBox[];
  section?: string | null;
}

export type ComponentStatus =
  | 'supported'
  | 'partial'
  | 'unsupported'
  | 'not_answerable'
  | 'verification_failed'
  | 'failed';

export type AnswerStatus = ComponentStatus;

export interface QuestionComponentItem {
  id: string;
  question: string;
  kind?: string;
  evidence_required?: string;
  status: ComponentStatus;
  answered?: boolean;
  reason?: string;
  citations?: number[];
  pages?: number[];
  claims?: string[];
  contradiction_detected?: boolean;
}

export interface ContradictionNote {
  chunk_a_id?: string;
  doc_a: string;
  page_a: number;
  chunk_b_id?: string;
  doc_b: string;
  page_b: number;
  reason: string;
}

export interface ClaimItem {
  text: string;
  supported: boolean;
  status?: 'supported' | 'partial' | 'unsupported' | 'error' | 'not_answerable';
  markers: number[];
  reason?: string;
  verifier?: 'lexical' | 'entailment' | 'abstention' | 'none';
  component_ids?: string[];
}

export interface GroundingCounts {
  supported: number;
  total: number;
  partial?: number;
  unsupported?: number;
  error?: number;
}

interface ContextDoc {
  id: string;
  name: string;
}

interface Props {
  onSubmit: (q: string) => void;
  onStop?: () => void;
  onCite?: (c: Citation) => void;
  onInspectCitation?: (idx: number) => void;
  onExport?: (format: 'pdf' | 'md') => void;
  canExport?: boolean;
  contextDocs?: ContextDoc[];
  selectedDocIds?: string[];
  onToggleDoc?: (id: string) => void;
  currentPage?: number;
  currentDocId?: string | null;
  streaming: boolean;
  answer: string;
  headline: string;
  citations: Citation[];
  claims?: ClaimItem[];
  components?: QuestionComponentItem[];
  answerStatus?: AnswerStatus | null;
  fullyGrounded?: boolean | null;
  contradictions?: ContradictionNote[];
  grounding: GroundingCounts | null;
  usage: { tokens: number; cost_usd: number | null; latency_ms: number; source?: string; model?: string } | null;
  statusLine?: string;
  pinnedQuestion?: string;
  error?: string;
  history?: Array<{ role: string; content: string }>;
}

const STARTER_PROMPTS = [
  'Teach me this document step by step in detail.',
  'Summarize the key findings and conclusions.',
  'What important dates, figures, or metrics appear?',
  'List any issues, risks, or action items.',
];

const MULTI_STARTER_PROMPTS = [
  'What are all these files about?',
  'Compare key findings, dates, and figures across all selected files.',
  'Teach me these documents step by step in detail.',
  'List any discrepancies, risks, or action items across the files.',
];

const COMPONENT_BADGE: Record<ComponentStatus, { label: string; className: string }> = {
  supported: { label: 'SUPPORTED', className: 'bg-success-bg text-success-ink border-success-edge' },
  partial: { label: 'PARTIAL', className: 'bg-subtle text-ink border-edge' },
  unsupported: { label: 'UNSUPPORTED', className: 'bg-warn-bg text-warn-ink border-warn-edge' },
  not_answerable: { label: 'UNANSWERED', className: 'bg-subtle text-muted border-edge border-dashed' },
  verification_failed: { label: 'VERIFICATION FAILED', className: 'bg-warn-bg text-warn-ink border-warn-edge' },
  failed: { label: 'FAILED', className: 'bg-warn-bg text-warn-ink border-warn-edge' },
};

export default function Ask({
  onSubmit,
  onStop,
  onCite,
  onInspectCitation,
  onExport,
  canExport = false,
  contextDocs = [],
  selectedDocIds = [],
  onToggleDoc,
  currentPage,
  currentDocId,
  streaming,
  answer,
  headline,
  citations,
  claims = [],
  components = [],
  answerStatus = null,
  fullyGrounded = null,
  contradictions = [],
  grounding,
  usage,
  statusLine,
  pinnedQuestion,
  error,
  history = [],
}: Props) {
  const [question, setQuestion] = useState('');
  const [showDocs, setShowDocs] = useState(false);
  const [evidenceOpen, setEvidenceOpen] = useState(true);
  const proseAbstain = /^(not stated|not disclosed|not specified|not found|no mention|cannot be determined)/i.test(headline.trim());
  const isAbstain = answer.trim().toUpperCase() === 'NOT FOUND IN THIS DOCUMENT' || proseAbstain;
  const isPipelineFailed =
    answerStatus === 'failed' && components.length > 0 && components.every((c) => c.status === 'failed');
  const multiSelected = selectedDocIds.length > 1;
  const distinctCitedDocs = new Set(citations.map((c) => c.document_id).filter(Boolean)).size;
  const showDocOnChip = multiSelected || distinctCitedDocs > 1;
  const prompts = multiSelected ? MULTI_STARTER_PROMPTS : STARTER_PROMPTS;
  const hasIncompleteComponent = components.some((c) => c.status !== 'supported');
  const supportedComponents = components.filter((c) => c.status === 'supported').length;
  const isFullyGrounded =
    fullyGrounded ??
    (Boolean(grounding && grounding.total > 0 && grounding.supported === grounding.total) &&
      !hasIncompleteComponent);
  const showComponentBreakdown =
    components.length > 1 ||
    components.some(
      (c) =>
        c.status === 'failed' ||
        c.status === 'verification_failed' ||
        (c.status === 'not_answerable' && !isAbstain),
    );
  // Statements the evidence does not support stay visible: the reader is told what
  // was not verified rather than silently losing half an answer.
  const unverifiedClaims = claims.filter(
    (c) => c.status === 'unsupported' || c.status === 'error',
  );
  // Partly supported statements are a third state: the source backs some of the
  // sentence but not all of it, so they are surfaced separately from "no source".
  const partialClaims = claims.filter((c) => c.status === 'partial');
  const claimBadge = (claim: ClaimItem) =>
    claim.status === 'error' ? 'UNVERIFIED' : claim.markers.length > 0 ? 'NOT SUPPORTED' : 'NO SOURCE';
  // A claim is quoted verbatim, but its Markdown emphasis and list dash are
  // syntax, not evidence; leaving them in reads as a formatting bug.
  const claimLabel = (text: string) => text.replace(/\*\*/g, '').replace(/^[-*]\s+/, '').trim();

  return (
    <div className="flex flex-col h-full">
      <div className="flex-1 overflow-auto p-5 space-y-5">
        {(statusLine || canExport) && (
          <div className="flex flex-wrap items-center justify-between gap-2">
            <span className="font-mono text-[10px] uppercase tracking-wider text-muted">
              {statusLine || 'READY'}
            </span>
            {canExport && onExport && (
              <div className="flex gap-1.5">
                <button
                  type="button"
                  onClick={() => onExport('pdf')}
                  className="rounded-md border border-edge bg-subtle px-2.5 py-1.5 font-mono text-[10px] font-medium text-ink hover:border-action hover:text-action min-h-[34px]"
                >
                  EXPORT PDF
                </button>
                <button
                  type="button"
                  onClick={() => onExport('md')}
                  className="rounded-md border border-edge bg-surface px-2.5 py-1.5 font-mono text-[10px] font-medium text-muted hover:text-ink min-h-[34px]"
                >
                  EXPORT MD
                </button>
              </div>
            )}
          </div>
        )}

        {contextDocs.length > 0 && (
          <div className="flex flex-wrap items-center gap-1.5">
            {contextDocs
              .filter((d) => selectedDocIds.includes(d.id))
              .map((d) => (
                <span
                  key={d.id}
                  className="inline-flex items-center gap-1 rounded-md bg-subtle border border-edge px-2 py-0.5 font-mono text-[10px] text-muted"
                >
                  + {d.name}
                </span>
              ))}
          </div>
        )}

        {history.length > 0 && (
          <div className="space-y-3 border-b border-edge pb-4">
            {history.map((turn, i) => (
              <div
                key={i}
                className={
                  turn.role === 'user'
                    ? 'rounded-lg bg-subtle border border-edge px-3 py-2 text-xs font-medium text-ink'
                    : 'text-xs text-muted leading-relaxed pl-1'
                }
              >
                {turn.content}
              </div>
            ))}
          </div>
        )}

        {(question || pinnedQuestion) && (
          <p className="text-base font-semibold tracking-tight text-ink">
            {question || pinnedQuestion}
          </p>
        )}

        {isPipelineFailed ? (
          <div className="rounded-xl border border-warn-edge bg-warn-bg p-4 space-y-1.5">
            <p className="font-mono text-xs font-semibold text-warn-ink uppercase">
              RETRIEVAL OR DECOMPOSITION FAILED
            </p>
            {components[0]?.reason && (
              <p className="text-xs text-ink/90">{components[0].reason}</p>
            )}
          </div>
        ) : isAbstain ? (
          <div className="space-y-3">
            <div className="rounded-xl border border-dashed border-edge bg-subtle p-5 font-mono text-xs font-medium text-muted text-center">
              NOT FOUND IN THIS DOCUMENT
            </div>
            {components.length > 1 && (
              <div className="rounded-lg border border-edge bg-surface p-3 space-y-1.5">
                <p className="font-mono text-[10px] font-semibold uppercase tracking-wider text-muted">
                  UNANSWERED PARTS ({components.length})
                </p>
                <ul className="space-y-1">
                  {components.map((comp) => (
                    <li key={comp.id} className="text-xs text-ink/90 flex items-start gap-2">
                      <span className={`shrink-0 rounded border px-1.5 py-0.5 font-mono text-[9px] font-semibold uppercase ${COMPONENT_BADGE[comp.status].className}`}>
                        {COMPONENT_BADGE[comp.status].label}
                      </span>
                      <span>{comp.question}</span>
                    </li>
                  ))}
                </ul>
              </div>
            )}
          </div>
        ) : (
          answer && (
            <div className="space-y-4">
              {headline && (
                <h2 className="text-xl font-semibold tracking-tight text-ink border-b-2 border-evidence inline-block pb-1">
                  {headline}
                </h2>
              )}

              <MarkdownAnswer
                content={answer}
                citations={citations}
                currentPage={currentPage}
                onCite={onCite}
              />

              {contradictions.length > 0 && (
                <div className="rounded-lg border border-warn-edge bg-warn-bg px-3 py-2 text-xs text-ink/90">
                  <span className="mr-1.5 font-mono text-[10px] font-semibold uppercase text-warn-ink">
                    CONFLICTING SOURCES
                  </span>
                  {contradictions[0].doc_a} P.{contradictions[0].page_a} vs {contradictions[0].doc_b} P.{contradictions[0].page_b} — {contradictions[0].reason}
                </div>
              )}

              {showComponentBreakdown && (
                <div className="rounded-lg border border-edge bg-subtle/60 p-3 space-y-2">
                  <div className="flex items-center justify-between gap-2">
                    <span className="font-mono text-[10px] font-semibold uppercase tracking-wider text-muted">
                      QUESTION PARTS ({supportedComponents}/{components.length} SUPPORTED)
                    </span>
                  </div>
                  <ul className="space-y-1.5">
                    {components.map((comp) => {
                      const badge = COMPONENT_BADGE[comp.status] ?? COMPONENT_BADGE.not_answerable;
                      return (
                        <li key={comp.id} className="rounded-md border border-edge bg-surface px-2.5 py-2 space-y-1">
                          <div className="flex items-center justify-between gap-2">
                            <span className={`rounded border px-1.5 py-0.5 font-mono text-[9px] font-semibold uppercase ${badge.className}`}>
                              {badge.label}
                            </span>
                            {comp.citations && comp.citations.length > 0 && (
                              <span className="font-mono text-[10px] text-muted">
                                {comp.citations.map((n) => `[${n}]`).join(' ')}
                              </span>
                            )}
                          </div>
                          <p className="text-xs font-medium text-ink leading-snug">{comp.question}</p>
                          {comp.reason && comp.status !== 'supported' && (
                            <p className="font-mono text-[10px] text-muted">{comp.reason}</p>
                          )}
                        </li>
                      );
                    })}
                  </ul>
                </div>
              )}

              {unverifiedClaims.length > 0 && (
                <div className="rounded-lg border border-warn-edge bg-warn-bg p-3 space-y-1.5">
                  <p className="font-mono text-[10px] font-semibold uppercase tracking-wider text-warn-ink">
                    {unverifiedClaims.length} statement{unverifiedClaims.length === 1 ? '' : 's'} not verified against the cited sources
                  </p>
                  <ul className="space-y-1.5">
                    {unverifiedClaims.map((claim, idx) => (
                      <li key={idx} className="text-xs leading-relaxed text-ink/90">
                        <span className="mr-1.5 rounded bg-surface px-1.5 py-0.5 font-mono text-[9px] font-semibold uppercase text-warn-ink border border-warn-edge">
                          {claimBadge(claim)}
                        </span>
                        {claimLabel(claim.text)}
                        {claim.reason && (
                          <span className="block font-mono text-[10px] text-muted mt-0.5">{claim.reason}</span>
                        )}
                      </li>
                    ))}
                  </ul>
                  <p className="text-[11px] text-muted">
                    Kept visible instead of silently removed — check the source before relying on it.
                  </p>
                </div>
              )}

              {partialClaims.length > 0 && (
                <div className="rounded-lg border border-edge bg-subtle p-3 space-y-1.5">
                  <p className="font-mono text-[10px] font-semibold uppercase tracking-wider text-muted">
                    {partialClaims.length} statement{partialClaims.length === 1 ? '' : 's'} only partly supported by the cited sources
                  </p>
                  <ul className="space-y-1.5">
                    {partialClaims.map((claim, idx) => (
                      <li key={idx} className="text-xs leading-relaxed text-ink/90">
                        <span className="mr-1.5 rounded bg-surface px-1.5 py-0.5 font-mono text-[9px] font-semibold uppercase text-ink border border-edge">
                          PARTIAL
                        </span>
                        {claimLabel(claim.text)}
                        {claim.reason && (
                          <span className="block font-mono text-[10px] text-muted mt-0.5">{claim.reason}</span>
                        )}
                      </li>
                    ))}
                  </ul>
                </div>
              )}

              {citations.length > 0 && (
                <div className="flex flex-wrap gap-1.5 pt-1">
                  {citations.map((c) => {
                    const isActiveCite =
                      currentPage === c.page_start &&
                      (!c.document_id || !currentDocId || c.document_id === currentDocId);
                    const shortName =
                      showDocOnChip && c.document_name
                        ? ` · ${c.document_name.length > 18 ? `${c.document_name.slice(0, 15)}…` : c.document_name}`
                        : '';
                    return (
                      <button
                        key={c.n}
                        type="button"
                        onClick={() => onCite?.(c)}
                        className={`min-h-[36px] rounded-md border px-2.5 font-mono text-[11px] font-medium transition-colors ${
                          isActiveCite
                            ? 'bg-evidence text-evidence-ink border-amber-400/70 shadow-soft'
                            : 'bg-paper text-ink border-edge hover:border-action hover:text-action'
                        }`}
                      >
                        [{c.n}] P.{c.page_start}{shortName}
                      </button>
                    );
                  })}
                </div>
              )}

              {((grounding && grounding.total > 0) || components.length > 1 || (answerStatus && answerStatus !== 'supported')) && (
                <div className="flex flex-wrap items-center gap-1.5">
                  {components.length > 1 ? (
                    <p
                      className={`inline-flex items-center gap-1.5 rounded-full border px-2.5 py-0.5 font-mono text-[10px] font-semibold ${
                        isFullyGrounded
                          ? 'bg-success-bg border-success-edge text-success-ink'
                          : 'bg-warn-bg border-warn-edge text-warn-ink'
                      }`}
                    >
                      {isFullyGrounded
                        ? `FULLY ANSWERED · ${supportedComponents}/${components.length} PARTS`
                        : `PARTIAL ANSWER · ${supportedComponents}/${components.length} PARTS`}
                    </p>
                  ) : null}
                  {grounding && grounding.total > 0 && (
                    <p
                      className={`inline-flex items-center gap-1.5 rounded-full border px-2.5 py-0.5 font-mono text-[10px] font-semibold ${
                        isFullyGrounded
                          ? 'bg-success-bg border-success-edge text-success-ink'
                          : 'bg-warn-bg border-warn-edge text-warn-ink'
                      }`}
                    >
                      GROUNDED {grounding.supported}/{grounding.total} CLAIMS
                    </p>
                  )}
                  {(grounding?.error ?? 0) > 0 && (
                    <p className="inline-flex items-center gap-1.5 rounded-full bg-warn-bg border border-warn-edge px-2.5 py-0.5 font-mono text-[10px] font-semibold text-warn-ink">
                      {grounding?.error} UNVERIFIED
                    </p>
                  )}
                </div>
              )}
            </div>
          )
        )}

        {citations.length > 0 && (
          <div className="rounded-xl border border-edge bg-subtle/60 overflow-hidden">
            <button
              type="button"
              onClick={() => setEvidenceOpen((v) => !v)}
              className="w-full px-3.5 py-2.5 flex items-center justify-between text-left border-b border-edge/80 hover:bg-subtle"
            >
              <span className="font-mono text-[10px] font-semibold uppercase tracking-wider text-muted">
                EVIDENCE USED ({citations.length})
              </span>
              <span className="font-mono text-xs text-muted">{evidenceOpen ? '−' : '+'}</span>
            </button>
            {evidenceOpen && (
              <div className="p-2.5 space-y-2">
                {citations.map((c, idx) => (
                  <div
                    key={c.n}
                    className="rounded-lg border border-edge bg-surface p-3 hover:border-action transition-colors flex flex-col gap-2"
                  >
                    <div className="flex items-start gap-2.5">
                      <button
                        type="button"
                        onClick={() => onCite?.(c)}
                        className="flex-1 text-left flex gap-2.5 items-start"
                      >
                        <span className="shrink-0 rounded-md bg-evidence text-evidence-ink px-2 py-1 font-mono text-[10px] font-semibold">
                          P.{c.page_start}
                        </span>
                        <span className="min-w-0 flex-1">
                          {c.document_name && (
                            <span className="block font-mono text-[10px] text-muted mb-0.5 truncate">
                              {c.document_name}
                            </span>
                          )}
                          <span className="block font-serif text-xs leading-relaxed text-ink/90">{c.snippet}</span>
                        </span>
                      </button>
                      {onInspectCitation && (
                        <button
                          type="button"
                          onClick={() => onInspectCitation(idx)}
                          className="shrink-0 rounded-md border border-edge bg-subtle px-2 py-1 font-mono text-[10px] text-muted hover:text-action hover:border-action"
                        >
                          INSPECT
                        </button>
                      )}
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        )}

        {error && (
          <div className="rounded-lg border border-danger-edge bg-danger-bg p-3.5 font-mono text-xs text-danger-ink">
            {error}
          </div>
        )}

        {!answer && !streaming && !error && (
          <div className="space-y-4">
            <div className="rounded-xl border border-dashed border-edge bg-subtle/60 p-7 text-center">
              <p className="text-sm font-medium text-ink mb-1">
                {multiSelected
                  ? `Ask anything across all ${selectedDocIds.length} selected files`
                  : 'Ask anything about this document'}
              </p>
              <p className="text-xs text-muted">
                Grounded citations jump straight to highlighted source passages.
              </p>
            </div>
            <div className="space-y-2">
              <p className="font-mono text-[10px] uppercase tracking-wider text-muted">SUGGESTED PROMPTS</p>
              <div className="flex flex-wrap gap-2">
                {prompts.map((prompt) => (
                  <button
                    key={prompt}
                    type="button"
                    onClick={() => onSubmit(prompt)}
                    className="rounded-lg border border-edge bg-surface px-3 py-2 text-left text-xs text-ink hover:border-action hover:text-action min-h-[40px] transition-colors shadow-soft"
                  >
                    {prompt}
                  </button>
                ))}
              </div>
            </div>
          </div>
        )}

        {streaming && <ProgressBar label="GENERATING ANSWER" active={streaming} />}
      </div>

      <form
        onSubmit={(e) => {
          e.preventDefault();
          if (question.trim()) {
            onSubmit(question);
            setQuestion('');
          }
        }}
        className="border-t border-edge bg-surface p-3.5 shrink-0"
      >
        {contextDocs.length > 1 && onToggleDoc && (
          <div className="flex items-center justify-between mb-2">
            <button
              type="button"
              onClick={() => setShowDocs((v) => !v)}
              className="rounded-md border border-edge bg-subtle px-2 py-1 font-mono text-[10px] text-muted hover:text-ink"
            >
              {multiSelected ? `ASKING ALL ${selectedDocIds.length} FILES · EDIT` : `DOCS · ${selectedDocIds.length}`}
            </button>
          </div>
        )}
        {showDocs && contextDocs.length > 1 && onToggleDoc && (
          <div className="mb-2.5 rounded-lg border border-edge bg-subtle p-2 flex flex-wrap gap-1.5 max-h-24 overflow-auto">
            {contextDocs.map((d) => {
              const checked = selectedDocIds.includes(d.id);
              return (
                <button
                  key={d.id}
                  type="button"
                  onClick={() => onToggleDoc(d.id)}
                  className={`rounded-md px-2 py-1 font-mono text-[10px] border ${
                    checked
                      ? 'bg-action text-white border-action font-medium'
                      : 'bg-surface text-muted border-edge hover:text-ink'
                  }`}
                >
                  {checked ? '✓ ' : '+ '}
                  {d.name}
                </button>
              );
            })}
          </div>
        )}

        <div className="rounded-xl border border-edge bg-subtle p-1.5 flex items-center gap-2 focus-within:border-action focus-within:ring-2 focus-within:ring-action/15">
          <input
            id="ask"
            aria-label="ASK THIS DOCUMENT"
            value={question}
            onChange={(e) => setQuestion(e.target.value)}
            onKeyDown={(e) => {
              if (e.key === 'Escape' && streaming) {
                e.preventDefault();
                onStop?.();
              }
            }}
            placeholder="Ask this document…"
            className="flex-1 bg-transparent text-ink placeholder:text-muted px-2.5 py-2 text-sm outline-none min-h-[40px]"
          />
          {streaming ? (
            <button
              type="button"
              onClick={onStop}
              className="rounded-lg border border-edge bg-surface text-ink px-3.5 font-mono text-xs font-semibold min-h-[38px] hover:bg-canvas"
            >
              STOP
            </button>
          ) : (
            <button
              type="submit"
              aria-label="RUN"
              className="rounded-lg bg-action text-white px-4 font-mono text-xs font-semibold min-h-[38px] hover:opacity-95"
            >
              RUN
            </button>
          )}
        </div>

        <p className="font-mono text-[10px] text-muted mt-2 flex items-center justify-between gap-2">
          <span>
            {usage
              ? `${usage.tokens} tokens · ${usage.cost_usd == null ? '—' : `$${usage.cost_usd.toFixed(4)}`}`
              : 'Ready'}
          </span>
          <span>⌘K for commands</span>
        </p>
      </form>
    </div>
  );
}
