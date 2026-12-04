import { useState } from 'react';
import { api } from '../../lib/api';
import type { ViewerHighlight } from '../viewer/Viewer';

interface Page {
  page_no: number;
  text: string;
  is_scanned?: boolean;
  ocr_failed?: boolean;
}

interface LabeledPage extends Page {
  docId: string;
  docName: string;
}

interface SectionEntry {
  title: string;
  page: number;
  level: number;
  docId: string;
  docName: string;
}

interface FactEntry {
  kind: string;
  value: string;
  page: number;
  docId: string;
  docName: string;
}

interface WorkspaceDoc {
  id: string;
  name: string;
  status: string;
  page_count: number | null;
  chunk_count?: number | null;
}

interface Props {
  documentName?: string;
  pageCount: number;
  chunkCount: number;
  pages: Page[];
  workspaceDocs?: WorkspaceDoc[];
  activeDocId?: string | null;
  projectTitle?: string | null;
  onSelectDoc?: (docId: string) => void;
  onJumpToDocPage?: (docId: string, page: number) => void;
  onJumpPage: (page: number) => void;
  onHighlightSnippet: (highlight: ViewerHighlight) => void;
  onAskPrompt: (prompt: string) => void;
}

function extractSections(pages: LabeledPage[]): SectionEntry[] {
  const sections: SectionEntry[] = [];
  const seen = new Set<string>();
  for (const page of pages) {
    for (const rawLine of page.text.split('\n')) {
      const line = rawLine.trim();
      const match = line.match(/^(#{1,3})\s+(.+)$/);
      if (!match) continue;
      const title = match[2].trim();
      if (!title || title.length > 100) continue;
      const key = `${page.docId}:${page.page_no}:${title.toLowerCase()}`;
      if (seen.has(key)) continue;
      seen.add(key);
      sections.push({
        title,
        page: page.page_no,
        level: match[1].length,
        docId: page.docId,
        docName: page.docName,
      });
      if (sections.length >= 120) return sections;
    }
  }
  return sections;
}

function extractFacts(pages: LabeledPage[]): FactEntry[] {
  const facts: FactEntry[] = [];
  const seen = new Set<string>();
  const patterns: Array<{ kind: string; re: RegExp }> = [
    { kind: 'DATE', re: /\b(?:\d{4}-\d{2}-\d{2}|(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\s+\d{1,2},?\s+\d{4})\b/gi },
    { kind: 'AMOUNT', re: /(?:[$€£₹]\s?\d[\d,]*(?:\.\d+)?|\b\d+(?:\.\d+)?%)/g },
    { kind: 'HASH / ID', re: /\b(?:[a-f0-9]{16,64}|[A-Z]{2,}-\d{2,})\b/g },
    { kind: 'FILE / EMAIL', re: /\b[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}\b|\b[\w-]+\.(?:txt|pdf|csv|json|py|md|log|conf|yaml|yml)\b/gi },
  ];

  for (const page of pages) {
    for (const { kind, re } of patterns) {
      re.lastIndex = 0;
      let m: RegExpExecArray | null;
      while ((m = re.exec(page.text)) !== null) {
        const val = m[0].trim();
        const key = `${kind}:${page.docId}:${val}`;
        if (seen.has(key)) continue;
        seen.add(key);
        facts.push({
          kind,
          value: val,
          page: page.page_no,
          docId: page.docId,
          docName: page.docName,
        });
        if (facts.length >= 48) return facts;
      }
    }
  }
  return facts;
}

export default function Outline({
  documentName,
  pageCount,
  chunkCount,
  pages,
  workspaceDocs = [],
  activeDocId,
  projectTitle,
  onSelectDoc,
  onJumpToDocPage,
  onJumpPage,
  onHighlightSnippet,
  onAskPrompt,
}: Props) {
  const [scope, setScope] = useState<'file' | 'all'>('file');
  const [projectPages, setProjectPages] = useState<Record<string, Page[]>>({});
  const [loadingAll, setLoadingAll] = useState(false);
  const [allError, setAllError] = useState('');

  const readyDocs = workspaceDocs.filter((d) => d.status === 'ready');
  const multiWorkspace = workspaceDocs.length > 1;
  const canAggregate = multiWorkspace && Boolean(onJumpToDocPage);
  const aggregated = scope === 'all' && canAggregate;

  const labeled: LabeledPage[] = aggregated
    ? readyDocs.flatMap((d) =>
        (projectPages[d.id] ?? []).map((p) => ({ ...p, docId: d.id, docName: d.name }))
      )
    : pages.map((p) => ({
        ...p,
        docId: activeDocId ?? '',
        docName: documentName ?? '',
      }));

  const loadProjectPages = async () => {
    setScope('all');
    if (!canAggregate) return;
    const missing = readyDocs.filter((d) => !projectPages[d.id]);
    if (missing.length === 0) return;
    setLoadingAll(true);
    setAllError('');
    try {
      const loaded = await Promise.all(
        missing.map(async (d) => [d.id, await api<Page[]>(`/documents/${d.id}/pages`)] as const)
      );
      setProjectPages((prev) => ({ ...prev, ...Object.fromEntries(loaded) }));
    } catch (e: any) {
      setAllError(e?.message ?? 'COULD NOT LOAD PROJECT PAGES');
    } finally {
      setLoadingAll(false);
    }
  };

  const totalWords = labeled.reduce(
    (sum, p) => sum + (p.text.trim() ? p.text.trim().split(/\s+/).length : 0),
    0
  );
  const scannedPages = pages.filter((p) => p.is_scanned).map((p) => p.page_no);
  const failedPages = pages.filter((p) => p.ocr_failed).map((p) => p.page_no);
  const sections = extractSections(labeled);
  const facts = extractFacts(labeled);
  const totalWorkspacePages = workspaceDocs.reduce((sum, d) => sum + (d.page_count ?? 0), 0);
  const totalWorkspaceChunks = workspaceDocs.reduce((sum, d) => sum + (d.chunk_count ?? 0), 0);
  const statsPages = aggregated ? totalWorkspacePages : pageCount || pages.length;
  const statsChunks = aggregated ? totalWorkspaceChunks : chunkCount;

  const jumpTo = (docId: string, page: number) => {
    if (aggregated && docId && onJumpToDocPage) {
      onJumpToDocPage(docId, page);
      return;
    }
    onJumpPage(page);
  };

  return (
    <div className="p-5 overflow-auto h-full space-y-5">
      <div className="flex flex-wrap items-start justify-between gap-2">
        <div>
          <p className="font-mono text-[11px] uppercase tracking-wider text-muted mb-1">
            {multiWorkspace
              ? `${projectTitle ? `PROJECT · ${projectTitle}` : 'WORKSPACE FILES'} · ${workspaceDocs.length} FILES · ${totalWorkspacePages} PP TOTAL`
              : 'DOCUMENT OUTLINE & SIGNALS'}
          </p>
          {documentName && <p className="font-semibold text-sm text-ink break-all">{documentName}</p>}
        </div>
        {canAggregate && (
          <div className="inline-flex rounded-md border border-edge bg-subtle p-0.5">
            <button
              type="button"
              onClick={() => setScope('file')}
              className={`rounded px-2 py-1 font-mono text-[10px] font-medium min-h-[30px] ${
                scope === 'file' ? 'bg-action text-white' : 'text-muted hover:text-ink'
              }`}
            >
              THIS FILE
            </button>
            <button
              type="button"
              onClick={() => void loadProjectPages()}
              className={`rounded px-2 py-1 font-mono text-[10px] font-medium min-h-[30px] ${
                scope === 'all' ? 'bg-action text-white' : 'text-muted hover:text-ink'
              }`}
            >
              ALL {readyDocs.length} FILES
            </button>
          </div>
        )}
      </div>

      {multiWorkspace && onSelectDoc && (
        <div className="flex flex-wrap gap-1.5">
          {workspaceDocs.map((d) => {
            const active = d.id === activeDocId;
            const ready = d.status === 'ready';
            return (
              <button
                key={d.id}
                type="button"
                disabled={!ready}
                onClick={() => {
                  setScope('file');
                  if (ready) onSelectDoc(d.id);
                }}
                className={`rounded-md border px-2 py-1 font-mono text-[10px] min-h-[30px] max-w-full truncate disabled:opacity-50 ${
                  active
                    ? 'border-action bg-action text-white font-semibold'
                    : 'border-edge bg-subtle text-ink hover:border-action'
                }`}
              >
                {d.name} ({d.page_count ?? 0}p)
              </button>
            );
          })}
        </div>
      )}

      {aggregated && loadingAll && (
        <div className="rounded-xl border border-dashed border-edge bg-subtle/60 p-5 font-mono text-xs text-muted text-center">
          LOADING ALL PROJECT PAGES…
        </div>
      )}
      {aggregated && allError && (
        <p className="rounded-lg border border-danger-edge bg-danger-bg text-danger-ink p-3 font-mono text-xs">
          {allError}
        </p>
      )}

      <div className="grid grid-cols-3 gap-2">
        <div className="rounded-lg border border-edge bg-subtle p-3">
          <p className="font-mono text-[10px] uppercase text-muted">PAGES</p>
          <p className="text-lg font-semibold text-ink">{statsPages}</p>
        </div>
        <div className="rounded-lg border border-edge bg-subtle p-3">
          <p className="font-mono text-[10px] uppercase text-muted">CHUNKS</p>
          <p className="text-lg font-semibold text-ink">{statsChunks}</p>
        </div>
        <div className="rounded-lg border border-edge bg-subtle p-3">
          <p className="font-mono text-[10px] uppercase text-muted">
            {aggregated ? 'WORDS LOADED' : 'WORDS'}
          </p>
          <p className="text-lg font-semibold text-ink">{totalWords.toLocaleString()}</p>
        </div>
      </div>

      {!aggregated && (scannedPages.length > 0 || failedPages.length > 0) && (
        <div className="rounded-xl border border-edge bg-subtle p-3.5 space-y-2">
          <p className="font-mono text-[10px] uppercase tracking-wider font-semibold text-muted">
            OCR TELEMETRY · {scannedPages.length} SCANNED{failedPages.length > 0 ? ` · ${failedPages.length} FAILED` : ''}
          </p>
          <div className="flex flex-wrap gap-1.5">
            {scannedPages.map((p) => (
              <button
                key={p}
                type="button"
                onClick={() => onJumpPage(p)}
                className={`rounded-md border px-2 py-1 font-mono text-[10px] min-h-[32px] ${
                  failedPages.includes(p)
                    ? 'border-danger-edge bg-danger-bg text-danger-ink font-semibold'
                    : 'border-edge bg-surface text-ink hover:border-action'
                }`}
              >
                P.{p}{failedPages.includes(p) ? ' FAILED' : ' OCR'}
              </button>
            ))}
          </div>
        </div>
      )}

      <section>
        <h3 className="font-mono text-[11px] uppercase tracking-wider text-muted border-b border-edge pb-2 mb-3">
          SECTIONS ({sections.length}){aggregated ? ' · ALL FILES' : ''}
        </h3>
        {sections.length === 0 ? (
          <div className="rounded-xl border border-dashed border-edge bg-subtle/60 p-5 font-mono text-xs text-muted text-center">
            NO HEADINGS DETECTED IN DOCUMENT
          </div>
        ) : (
          <div className="space-y-2">
            {sections.map((sec, idx) => (
              <div key={`${sec.docId}-${sec.page}-${idx}`} className="rounded-lg border border-edge bg-surface flex items-stretch overflow-hidden">
                <button
                  type="button"
                  onClick={() => jumpTo(sec.docId, sec.page)}
                  className="flex-1 text-left px-3 py-2 hover:bg-subtle min-h-[42px] flex items-center gap-2.5"
                >
                  <span className="rounded bg-evidence text-evidence-ink px-1.5 py-0.5 font-mono text-[10px] font-semibold shrink-0">
                    P.{sec.page}
                  </span>
                  <span className="min-w-0">
                    {aggregated && (
                      <span className="block font-mono text-[9px] uppercase tracking-wider text-muted truncate">
                        {sec.docName}
                      </span>
                    )}
                    <span className={`text-xs text-ink ${sec.level === 1 ? 'font-semibold' : 'font-medium'} break-words`}>
                      {sec.title}
                    </span>
                  </span>
                </button>
                <button
                  type="button"
                  onClick={() =>
                    onAskPrompt(
                      multiWorkspace && sec.docName
                        ? `Explain what the "${sec.title}" section in ${sec.docName} says.`
                        : `Explain what the "${sec.title}" section says.`
                    )
                  }
                  aria-label={`Ask about ${sec.title}`}
                  className="border-l border-edge px-3 bg-subtle font-mono text-[10px] font-semibold text-muted hover:bg-action hover:text-white transition-colors min-h-[42px]"
                >
                  ASK
                </button>
              </div>
            ))}
          </div>
        )}
      </section>

      <section>
        <h3 className="font-mono text-[11px] uppercase tracking-wider text-muted border-b border-edge pb-2 mb-3">
          DETECTED FIGURES, DATES &amp; IDENTIFIERS ({facts.length}){aggregated ? ' · ALL FILES' : ''}
        </h3>
        {facts.length === 0 ? (
          <div className="rounded-xl border border-dashed border-edge bg-subtle/60 p-5 font-mono text-xs text-muted text-center">
            NO KEY FIGURES DETECTED
          </div>
        ) : (
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-2">
            {facts.map((fact, idx) => (
              <button
                key={`${fact.kind}-${fact.docId}-${idx}`}
                type="button"
                onClick={() => {
                  jumpTo(fact.docId, fact.page);
                  onHighlightSnippet({ page: fact.page, snippet: fact.value });
                }}
                className="text-left rounded-lg border border-edge bg-surface p-3 min-h-[44px] hover:border-action transition-colors"
              >
                <div className="flex items-center justify-between gap-2 mb-1">
                  <span className="font-mono text-[10px] uppercase text-muted">{fact.kind}</span>
                  <span className="font-mono text-[10px] font-medium bg-subtle border border-edge rounded px-1.5 text-muted">
                    P.{fact.page}
                  </span>
                </div>
                <p className="font-mono text-xs font-medium text-ink break-all">{fact.value}</p>
                {aggregated && (
                  <p className="font-mono text-[9px] uppercase tracking-wider text-muted truncate mt-1">
                    {fact.docName}
                  </p>
                )}
              </button>
            ))}
          </div>
        )}
      </section>
    </div>
  );
}
