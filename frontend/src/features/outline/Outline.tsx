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

interface Props {
  documentName?: string;
  pageCount: number;
  chunkCount: number;
  pages: Page[];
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

  return (
    <div className="p-6 overflow-auto h-full space-y-6">
      <div>
        <p className="font-mono text-xs uppercase tracking-widest text-muted mb-2">
          DOCUMENT OUTLINE &amp; SIGNALS
        </p>
        {documentName && <p className="font-bold text-base break-all">{documentName}</p>}
      </div>

      <div className="grid grid-cols-3 gap-2">
        <div className="border-2 border-ink bg-paper p-3">
          <p className="font-mono text-[10px] uppercase text-muted">PAGES</p>
          <p className="text-xl font-bold">{pageCount || pages.length}</p>
        </div>
        <div className="border-2 border-ink bg-paper p-3">
          <p className="font-mono text-[10px] uppercase text-muted">CHUNKS</p>
          <p className="text-xl font-bold">{chunkCount}</p>
        </div>
        <div className="border-2 border-ink bg-paper p-3">
          <p className="font-mono text-[10px] uppercase text-muted">WORDS</p>
          <p className="text-xl font-bold">{totalWords.toLocaleString()}</p>
        </div>
      </div>

      {(scannedPages.length > 0 || failedPages.length > 0) && (
        <div className="border-3 border-ink bg-paper p-3 space-y-2">
          <p className="font-mono text-[11px] uppercase tracking-wider font-bold">
            OCR TELEMETRY · {scannedPages.length} SCANNED{failedPages.length > 0 ? ` · ${failedPages.length} FAILED` : ''}
          </p>
          <div className="flex flex-wrap gap-2">
            {scannedPages.map((p) => (
              <button
                key={p}
                type="button"
                onClick={() => onJumpPage(p)}
                className={`border-2 border-ink px-2 font-mono text-[11px] min-h-[36px] ${failedPages.includes(p) ? 'bg-evidence dm-hatched font-bold' : 'bg-surface hover:bg-evidence'}`}
              >
                P.{p}{failedPages.includes(p) ? ' FAILED' : ' OCR'}
              </button>
            ))}
          </div>
        </div>
      )}

      <section>
        <h3 className="font-mono text-xs uppercase tracking-widest border-b-2 border-ink pb-2 mb-3">
          SECTIONS ({sections.length})
        </h3>
        {sections.length === 0 ? (
          <div className="border-3 border-dashed border-ink dm-hatched p-5 font-mono text-xs text-muted text-center">
            NO HEADINGS DETECTED IN DOCUMENT
          </div>
        ) : (
          <div className="space-y-2">
            {sections.map((sec, idx) => (
              <div key={`${sec.page}-${idx}`} className="border-2 border-ink bg-paper flex items-stretch">
                <button
                  type="button"
                  onClick={() => onJumpPage(sec.page)}
                  className="flex-1 text-left px-3 py-2 hover:bg-surface min-h-[44px] flex items-center gap-2"
                >
                  <span className="bg-evidence border-2 border-ink px-2 font-mono text-[10px] font-bold shrink-0">
                    P.{sec.page}
                  </span>
                  <span className={`text-sm ${sec.level === 1 ? 'font-bold' : 'font-medium'} break-words`}>
                    {sec.title}
                  </span>
                </button>
                <button
                  type="button"
                  onClick={() => onAskPrompt(`Explain what the "${sec.title}" section says.`)}
                  aria-label={`Ask about ${sec.title}`}
                  className="border-l-2 border-ink px-3 bg-surface font-mono text-[10px] font-bold min-h-[44px] hover:bg-action hover:text-white"
                >
                  ASK
                </button>
              </div>
            ))}
          </div>
        )}
      </section>

      <section>
        <h3 className="font-mono text-xs uppercase tracking-widest border-b-2 border-ink pb-2 mb-3">
          DETECTED FIGURES, DATES &amp; IDENTIFIERS ({facts.length})
        </h3>
        {facts.length === 0 ? (
          <div className="border-3 border-dashed border-ink dm-hatched p-5 font-mono text-xs text-muted text-center">
            NO KEY FIGURES DETECTED
          </div>
        ) : (
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-2">
            {facts.map((fact, idx) => (
              <button
                key={`${fact.kind}-${idx}`}
                type="button"
                onClick={() => onHighlightSnippet({ page: fact.page, snippet: fact.value })}
                className="text-left border-2 border-ink bg-paper p-3 min-h-[44px] hover:bg-evidence"
              >
                <div className="flex items-center justify-between gap-2 mb-1">
                  <span className="font-mono text-[10px] uppercase text-muted">{fact.kind}</span>
                  <span className="font-mono text-[10px] font-bold bg-surface border border-ink px-1.5">
                    P.{fact.page}
                  </span>
                </div>
                <p className="font-mono text-xs font-bold break-all">{fact.value}</p>
              </button>
            ))}
          </div>
        )}
      </section>
    </div>
  );
}
