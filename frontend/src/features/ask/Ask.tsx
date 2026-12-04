import { useState } from 'react';
import ProgressBar from '../../components/ProgressBar';
import type { BBox } from '../viewer/Viewer';

export interface Citation {
  n: number;
  page_start: number;
  snippet: string;
  bboxes?: BBox[];
  section?: string | null;
}

interface ContextDoc {
  id: string;
  name: string;
}

interface Props {
  onSubmit: (q: string) => void;
  onStop?: () => void;
  onCite?: (c: Citation) => void;
  onExport?: (format: 'pdf' | 'md') => void;
  canExport?: boolean;
  contextDocs?: ContextDoc[];
  selectedDocIds?: string[];
  onToggleDoc?: (id: string) => void;
  currentPage?: number;
  streaming: boolean;
  answer: string;
  headline: string;
  citations: Citation[];
  grounding: { supported: number; total: number } | null;
  usage: { tokens: number; cost_usd: number | null; latency_ms: number; source?: string; model?: string } | null;
  statusLine?: string;
  pinnedQuestion?: string;
  error?: string;
  history?: Array<{ role: string; content: string }>;
}

const STARTER_PROMPTS = [
  'Summarize the key findings and conclusions.',
  'What important dates, figures, or metrics appear?',
  'List any issues, risks, or action items.',
];

export default function Ask({
  onSubmit,
  onStop,
  onCite,
  onExport,
  canExport = false,
  contextDocs = [],
  selectedDocIds = [],
  onToggleDoc,
  currentPage,
  streaming,
  answer,
  headline,
  citations,
  grounding,
  usage,
  statusLine,
  pinnedQuestion,
  error,
  history = [],
}: Props) {
  const [question, setQuestion] = useState('');
  const [showDocs, setShowDocs] = useState(false);
  const isAbstain = answer.trim().toUpperCase() === 'NOT FOUND IN THIS DOCUMENT';

  return (
    <div className="flex flex-col h-full">
      <div className="flex-1 overflow-auto p-6">
        {(statusLine || canExport) && (
          <div className="flex flex-wrap items-center justify-between gap-2 mb-3">
            <p className="font-mono text-[11px] uppercase tracking-widest text-muted">
              {statusLine || 'CONVERSATION READY'}
            </p>
            {canExport && onExport && (
              <div className="flex gap-2">
                <button
                  type="button"
                  onClick={() => onExport('pdf')}
                  className="border-2 border-ink bg-evidence px-2.5 font-mono text-[10px] font-bold min-h-[36px] hover:bg-action hover:text-white"
                >
                  EXPORT PDF
                </button>
                <button
                  type="button"
                  onClick={() => onExport('md')}
                  className="border-2 border-ink bg-paper px-2.5 font-mono text-[10px] font-bold min-h-[36px] hover:bg-evidence"
                >
                  EXPORT MD
                </button>
              </div>
            )}
          </div>
        )}
        {history.length > 0 && (
          <div className="space-y-3 mb-6">
            {history.map((turn, i) => (
              <p key={i} className={`text-sm ${turn.role === 'user' ? 'font-bold' : 'text-muted'}`}>
                {turn.role === 'user' && <span className="text-action">&gt; </span>}
                {turn.content}
              </p>
            ))}
          </div>
        )}
        {(question || pinnedQuestion) && (
          <p className="text-2xl font-bold mb-6">
            <span className="text-action">&gt;</span> {question || pinnedQuestion}
          </p>
        )}
        {isAbstain ? (
          <div className="border-3 border-ink dm-hatched bg-surface p-5 font-mono text-sm font-bold mb-6">
            NOT FOUND IN THIS DOCUMENT
          </div>
        ) : answer && (
          <div className="mb-6">
            {headline && (
              <h2 className="text-[60px] leading-none font-bold tracking-tight mb-4 border-b-4 border-evidence inline-block">
                {headline}
              </h2>
            )}
            <p className="text-base leading-relaxed whitespace-pre-wrap">{answer}</p>
            {citations.length > 0 && (
              <div className="flex flex-wrap gap-2 mt-4">
                {citations.map((c) => (
                  <button
                    key={c.n}
                    type="button"
                    onClick={() => onCite?.(c)}
                    className={`min-h-[44px] px-3 border-2 border-ink hard-shadow font-mono text-xs font-bold ${
                      currentPage === c.page_start ? 'bg-evidence' : 'bg-paper hover:bg-evidence'
                    }`}
                  >
                    [{c.n}] P.{c.page_start}
                  </button>
                ))}
              </div>
            )}
            {grounding && grounding.total > 0 && (
              <p className="font-mono text-xs mt-3">GROUNDED {grounding.supported}/{grounding.total} CLAIMS</p>
            )}
          </div>
        )}
        {citations.length > 0 && (
          <div className="space-y-3 mt-6">
            <p className="font-mono text-xs uppercase tracking-widest text-muted">EVIDENCE USED</p>
            {citations.map((c) => (
              <button
                key={c.n}
                type="button"
                onClick={() => onCite?.(c)}
                className="w-full text-left border-3 border-ink bg-paper p-3 hover:bg-surface min-h-[44px] flex gap-3 items-start"
              >
                <span className="shrink-0 w-16 h-11 flex items-center justify-center bg-evidence border-2 border-ink font-mono text-xs font-bold">
                  P.{c.page_start}
                </span>
                <p className="font-serif text-sm">{c.snippet}</p>
              </button>
            ))}
          </div>
        )}
        {error && <div className="border-3 border-dashed border-ink bg-evidence p-4 font-mono text-xs font-bold mb-4">{error}</div>}
        {!answer && !streaming && !error && (
          <div className="space-y-4">
            <div className="border-3 border-dashed border-ink dm-hatched p-8 text-center font-mono text-sm text-muted">
              NO QUERY YET
            </div>
            <div className="space-y-2">
              <p className="font-mono text-[10px] uppercase tracking-widest text-muted">QUICK PROMPTS</p>
              <div className="flex flex-wrap gap-2">
                {STARTER_PROMPTS.map((prompt) => (
                  <button
                    key={prompt}
                    type="button"
                    onClick={() => onSubmit(prompt)}
                    className="border-2 border-ink bg-paper px-3 py-2 text-left font-mono text-[11px] min-h-[44px] hover:bg-evidence"
                  >
                    {prompt}
                  </button>
                ))}
              </div>
            </div>
          </div>
        )}
        {streaming && (
          <>
            <ProgressBar label="GENERATING ANSWER" active={streaming} />
            <span className="inline-block w-3 h-5 bg-ink animate-pulse mt-3" />
          </>
        )}
      </div>

      <form
        onSubmit={(e) => {
          e.preventDefault();
          if (question.trim()) {
            onSubmit(question);
            setQuestion('');
          }
        }}
        className="border-t-3 border-ink bg-ink p-4"
      >
        <div className="flex items-center justify-between gap-2 mb-1">
          <label htmlFor="ask" className="block font-mono text-xs uppercase tracking-widest text-bone">
            ASK THIS DOCUMENT — OR ANYTHING
          </label>
          {contextDocs.length > 1 && onToggleDoc && (
            <button
              type="button"
              onClick={() => setShowDocs((v) => !v)}
              className="font-mono text-[10px] uppercase tracking-wider border border-bone/50 text-bone px-2 py-1 hover:bg-bone hover:text-ink"
            >
              DOCS · {selectedDocIds.length}
            </button>
          )}
        </div>
        {showDocs && contextDocs.length > 1 && onToggleDoc && (
          <div className="mb-2 border border-bone/40 p-2 flex flex-wrap gap-2 max-h-24 overflow-auto">
            {contextDocs.map((d) => {
              const checked = selectedDocIds.includes(d.id);
              return (
                <button
                  key={d.id}
                  type="button"
                  onClick={() => onToggleDoc(d.id)}
                  className={`font-mono text-[10px] px-2 py-1 border ${checked ? 'bg-evidence text-ink border-evidence font-bold' : 'text-bone border-bone/50'}`}
                >
                  {checked ? '✓ ' : '+ '}{d.name}
                </button>
              );
            })}
          </div>
        )}
        <p className="font-mono text-[10px] text-bone/60 mb-2">
          DOCUMENT QUESTIONS RETURN CITATIONS · GENERAL QUESTIONS ARE ANSWERED DIRECTLY
        </p>
        <div className="flex">
          <input
            id="ask"
            value={question}
            onChange={(e) => setQuestion(e.target.value)}
            onKeyDown={(e) => {
              if (e.key === 'Escape' && streaming) {
                e.preventDefault();
                onStop?.();
              }
            }}
            className="flex-1 bg-ink text-bone border-2 border-bone px-3 py-2 font-mono outline-none min-h-[44px]"
          />
          <button type="submit" className="bg-action text-white px-5 font-mono font-bold min-h-[44px]">RUN</button>
        </div>
        <p className="font-mono text-[10px] text-bone/70 mt-2">
          {usage
            ? `${usage.model ? `${usage.model} · ` : ''}${usage.tokens} TOKENS · $${usage.cost_usd ?? '—'} · ${usage.latency_ms}MS`
            : 'ENTER TO RUN · ESC TO STOP'}
        </p>
      </form>
    </div>
  );
}
