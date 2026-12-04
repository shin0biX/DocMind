import type { ViewerHighlight } from '../viewer/Viewer';

interface Page {
  page_no: number;
  text: string;
  is_scanned?: boolean;
  ocr_failed?: boolean;
}

interface SectionEntry {
  title: string;
  page: number;
  level: number;
}

interface FactEntry {
  kind: string;
  value: string;
  page: number;
}

interface WorkspaceDoc {
  id: string;
  name: string;
  status: string;
  page_count: number | null;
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
  onJumpPage: (page: number) => void;
  onHighlightSnippet: (highlight: ViewerHighlight) => void;
  onAskPrompt: (prompt: string) => void;
}

function extractSections(pages: Page[]): SectionEntry[] {
  const sections: SectionEntry[] = [];
  const seen = new Set<string>();
  for (const page of pages) {
    for (const rawLine of page.text.split('\n')) {
      const line = rawLine.trim();
      const match = line.match(/^(#{1,3})\s+(.+)$/);
      if (!match) continue;
      const title = match[2].trim();
      if (!title || title.length > 100) continue;
      const key = `${page.page_no}:${title.toLowerCase()}`;
      if (seen.has(key)) continue;
      seen.add(key);
      sections.push({ title, page: page.page_no, level: match[1].length });
      if (sections.length >= 60) return sections;
    }
  }
  return sections;
}

function extractFacts(pages: Page[]): FactEntry[] {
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
        const key = `${kind}:${val}`;
        if (seen.has(key)) continue;
        seen.add(key);
        facts.push({ kind, value: val, page: page.page_no });
        if (facts.length >= 24) return facts;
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
  onJumpPage,
  onHighlightSnippet,
  onAskPrompt,
}: Props) {
  const totalWords = pages.reduce(
    (sum, p) => sum + (p.text.trim() ? p.text.trim().split(/\s+/).length : 0),
    0
  );
  const scannedPages = pages.filter((p) => p.is_scanned).map((p) => p.page_no);
  const failedPages = pages.filter((p) => p.ocr_failed).map((p) => p.page_no);
  const sections = extractSections(pages);
  const facts = extractFacts(pages);
  const multiWorkspace = workspaceDocs.length > 1;
  const totalWorkspacePages = workspaceDocs.reduce((sum, d) => sum + (d.page_count ?? 0), 0);

  return (
    <div className="p-5 overflow-auto h-full space-y-5">
      <div>
        <p className="font-mono text-[11px] uppercase tracking-wider text-muted mb-1">
          {multiWorkspace
            ? `${projectTitle ? `PROJECT · ${projectTitle}` : 'WORKSPACE FILES'} · ${workspaceDocs.length} FILES · ${totalWorkspacePages} PP TOTAL`
            : 'DOCUMENT OUTLINE & SIGNALS'}
        </p>
        {documentName && <p className="font-semibold text-sm text-ink break-all">{documentName}</p>}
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
                onClick={() => ready && onSelectDoc(d.id)}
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

      <div className="grid grid-cols-3 gap-2">
        <div className="rounded-lg border border-edge bg-subtle p-3">
          <p className="font-mono text-[10px] uppercase text-muted">PAGES</p>
          <p className="text-lg font-semibold text-ink">{pageCount || pages.length}</p>
        </div>
        <div className="rounded-lg border border-edge bg-subtle p-3">
          <p className="font-mono text-[10px] uppercase text-muted">CHUNKS</p>
          <p className="text-lg font-semibold text-ink">{chunkCount}</p>
        </div>
        <div className="rounded-lg border border-edge bg-subtle p-3">
          <p className="font-mono text-[10px] uppercase text-muted">WORDS</p>
          <p className="text-lg font-semibold text-ink">{totalWords.toLocaleString()}</p>
        </div>
      </div>

      {(scannedPages.length > 0 || failedPages.length > 0) && (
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
          SECTIONS ({sections.length})
        </h3>
        {sections.length === 0 ? (
          <div className="rounded-xl border border-dashed border-edge bg-subtle/60 p-5 font-mono text-xs text-muted text-center">
            NO HEADINGS DETECTED IN DOCUMENT
          </div>
        ) : (
          <div className="space-y-2">
            {sections.map((sec, idx) => (
              <div key={`${sec.page}-${idx}`} className="rounded-lg border border-edge bg-surface flex items-stretch overflow-hidden">
                <button
                  type="button"
                  onClick={() => onJumpPage(sec.page)}
                  className="flex-1 text-left px-3 py-2 hover:bg-subtle min-h-[42px] flex items-center gap-2.5"
                >
                  <span className="rounded bg-evidence text-evidence-ink px-1.5 py-0.5 font-mono text-[10px] font-semibold shrink-0">
                    P.{sec.page}
                  </span>
                  <span className={`text-xs text-ink ${sec.level === 1 ? 'font-semibold' : 'font-medium'} break-words`}>
                    {sec.title}
                  </span>
                </button>
                <button
                  type="button"
                  onClick={() =>
                    onAskPrompt(
                      multiWorkspace && documentName
                        ? `Explain what the "${sec.title}" section in ${documentName} says.`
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
          DETECTED FIGURES, DATES &amp; IDENTIFIERS ({facts.length})
        </h3>
        {facts.length === 0 ? (
          <div className="rounded-xl border border-dashed border-edge bg-subtle/60 p-5 font-mono text-xs text-muted text-center">
            NO KEY FIGURES DETECTED
          </div>
        ) : (
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-2">
            {facts.map((fact, idx) => (
              <button
                key={`${fact.kind}-${idx}`}
                type="button"
                onClick={() => onHighlightSnippet({ page: fact.page, snippet: fact.value })}
                className="text-left rounded-lg border border-edge bg-surface p-3 min-h-[44px] hover:border-action transition-colors"
              >
                <div className="flex items-center justify-between gap-2 mb-1">
                  <span className="font-mono text-[10px] uppercase text-muted">{fact.kind}</span>
                  <span className="font-mono text-[10px] font-medium bg-subtle border border-edge rounded px-1.5 text-muted">
                    P.{fact.page}
                  </span>
                </div>
                <p className="font-mono text-xs font-medium text-ink break-all">{fact.value}</p>
              </button>
            ))}
          </div>
        )}
      </section>
    </div>
  );
}
