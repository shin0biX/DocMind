import '../../lib/polyfills';
import { useEffect, useRef, useState } from 'react';
import { getDocument, GlobalWorkerOptions, type PDFDocumentProxy } from 'pdfjs-dist';
import PdfWorker from '../../lib/pdf-worker?worker';
import { refreshGuestToken } from '../../lib/api';

// Use a worker that installs the ECMAScript shims pdf.js needs before booting.
GlobalWorkerOptions.workerPort = new PdfWorker();

export interface BBox {
  page: number;
  x0: number;
  y0: number;
  x1: number;
  y1: number;
}

export interface ViewerHighlight {
  page: number;
  bboxes?: BBox[];
  snippet?: string;
}

interface Page {
  page_no: number;
  text: string;
  width: number | null;
  height: number | null;
  is_scanned?: boolean;
  ocr_failed?: boolean;
}

interface Props {
  documentId: string | null;
  pages: Page[];
  current: number;
  onNavigate: (p: number) => void;
  highlight?: ViewerHighlight | null;
  bestMatchPage?: number | null;
}

async function fetchFile(documentId: string) {
  const request = (token: string | null) => fetch(`/api/v1/documents/${documentId}/file`, {
    headers: token ? { Authorization: `Bearer ${token}` } : {},
  });
  let res = await request(localStorage.getItem('dm_access'));
  if (res.status === 401) res = await request(await refreshGuestToken());
  if (!res.ok) throw new Error(`API ${res.status}`);
  return res;
}

function renderHighlightedText(text: string, snippet?: string) {
  if (!snippet || snippet.trim().length < 3) return text;
  const target = snippet.trim().slice(0, 80);
  const idx = text.toLowerCase().indexOf(target.toLowerCase());
  if (idx === -1) return text;
  return (
    <>
      {text.slice(0, idx)}
      <mark className="bg-evidence text-evidence-ink px-1 rounded-sm">{text.slice(idx, idx + target.length)}</mark>
      {text.slice(idx + target.length)}
    </>
  );
}

export default function Viewer({ documentId, pages, current, onNavigate, highlight, bestMatchPage }: Props) {
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const [pdf, setPdf] = useState<PDFDocumentProxy | null>(null);
  const [isPdf, setIsPdf] = useState(false);
  const [imageUrl, setImageUrl] = useState<string | null>(null);
  const [zoom, setZoom] = useState(1);
  const [error, setError] = useState('');
  const pageCount = pdf?.numPages ?? pages.length;

  useEffect(() => {
    let cancelled = false;
    let loadingTask: ReturnType<typeof getDocument> | null = null;
    let objectUrl: string | null = null;
    setPdf(null);
    setIsPdf(false);
    setImageUrl(null);
    setZoom(1);
    setError('');

    if (!documentId) return;
    (async () => {
      try {
        const res = await fetchFile(documentId);
        const contentType = res.headers.get('content-type') || '';
        if (contentType.startsWith('image/')) {
          const blob = await res.blob();
          if (cancelled) return;
          objectUrl = URL.createObjectURL(blob);
          setImageUrl(objectUrl);
          return;
        }
        if (!contentType.includes('application/pdf')) return;
        const data = await res.arrayBuffer();
        loadingTask = getDocument({ data });
        const loaded = await loadingTask.promise;
        if (cancelled) return;
        setPdf(loaded);
        setIsPdf(true);
      } catch (err) {
        const detail = err as { name?: string; message?: string; details?: string; stack?: string };
        console.error('pdf load failed', JSON.stringify({
          name: detail?.name, message: detail?.message, details: detail?.details,
          stack: detail?.stack?.slice(0, 500),
        }));
        if (!cancelled) setError('PDF UNAVAILABLE');
      }
    })();

    return () => {
      cancelled = true;
      void loadingTask?.destroy();
      if (objectUrl) URL.revokeObjectURL(objectUrl);
    };
  }, [documentId]);

  useEffect(() => {
    if (!pdf) return;
    let cancelled = false;
    let renderTask: { promise: Promise<unknown>; cancel: () => void } | null = null;

    (async () => {
      try {
        const page = await pdf.getPage(current);
        if (cancelled || !canvasRef.current) return;
        const viewport = page.getViewport({ scale: 1.5 * zoom });
        const canvas = canvasRef.current;
        const context = canvas.getContext('2d');
        if (!context) return;
        canvas.width = Math.floor(viewport.width);
        canvas.height = Math.floor(viewport.height);
        const task = page.render({ canvas, canvasContext: context, viewport });
        renderTask = task;
        await task.promise;
      } catch (err) {
        const detail = err as { name?: string; message?: string; details?: string };
        console.error('pdf render failed', String(err), detail?.name, JSON.stringify(Object.keys(detail ?? {})));
        if (!cancelled) setError('PAGE UNAVAILABLE');
      }
    })();

    return () => {
      cancelled = true;
      renderTask?.cancel();
    };
  }, [pdf, current, zoom]);

  const page = pages.find((p) => p.page_no === current);
  const activeBoxes = (highlight?.page === current ? highlight.bboxes : [])?.filter(
    (b) => b.page === current
  ) ?? [];

  return (
    <section className="h-full flex flex-col overflow-hidden" aria-label="Document viewer">
      <div className="px-4 py-2.5 border-b border-edge bg-surface flex flex-wrap items-center justify-between gap-2 shrink-0">
        <div className="inline-flex items-center gap-1 rounded-lg border border-edge bg-subtle p-1">
          <button
            type="button"
            onClick={() => onNavigate(Math.max(1, current - 1))}
            className="w-9 h-9 rounded-md hover:bg-surface text-ink flex items-center justify-center transition-colors"
            aria-label="Previous page"
          >
            ←
          </button>
          <span className="px-2.5 font-mono text-xs text-ink">
            Page {current} <span className="text-muted">/ {pageCount}</span>
          </span>
          <button
            type="button"
            onClick={() => onNavigate(Math.min(pageCount, current + 1))}
            className="w-9 h-9 rounded-md hover:bg-surface text-ink flex items-center justify-center transition-colors"
            aria-label="Next page"
          >
            →
          </button>
        </div>

        <div className="flex items-center gap-2">
          {bestMatchPage === current && (
            <span className="rounded-full bg-action/10 text-action border border-action/25 px-2.5 py-1 font-mono text-[10px] font-semibold uppercase tracking-wider">
              Best Match
            </span>
          )}
          {isPdf && (
            <div className="inline-flex items-center gap-1 rounded-lg border border-edge bg-subtle p-1">
              <button
                type="button"
                onClick={() => setZoom((z) => Math.max(0.7, Number((z - 0.15).toFixed(2))))}
                aria-label="Zoom out"
                className="w-8 h-8 rounded-md hover:bg-surface font-mono text-xs text-ink"
              >
                -
              </button>
              <span className="px-1.5 font-mono text-[11px] text-muted">{Math.round(zoom * 100)}%</span>
              <button
                type="button"
                onClick={() => setZoom((z) => Math.min(2.0, Number((z + 0.15).toFixed(2))))}
                aria-label="Zoom in"
                className="w-8 h-8 rounded-md hover:bg-surface font-mono text-xs text-ink"
              >
                +
              </button>
            </div>
          )}
        </div>
      </div>

      <div className="flex-1 overflow-auto bg-stage dm-subtle-grid p-4 md:p-6">
        {page?.ocr_failed && !error && (
          <p className="rounded-lg border border-amber-500/40 bg-amber-500/10 text-amber-800 dark:text-amber-200 px-3.5 py-2.5 mb-4 font-mono text-[11px] font-medium">
            OCR FAILED ON THIS PAGE · TEXT MAY BE INCOMPLETE — TRY REPROCESSING
          </p>
        )}
        {page?.is_scanned && !page?.ocr_failed && (page.text ?? '').trim().length < 20 && !error && (
          <p className="rounded-lg border border-amber-500/40 bg-amber-500/10 text-amber-800 dark:text-amber-200 px-3.5 py-2.5 mb-4 font-mono text-[11px] font-medium">
            SCANNED PAGE · NO TEXT LAYER · OCR MAY IMPROVE THIS PAGE
          </p>
        )}
        {error ? (
          <div className="rounded-xl border border-dashed border-edge bg-surface p-8 font-mono text-sm text-muted text-center">
            {error}
          </div>
        ) : isPdf ? (
          <div className="relative w-fit mx-auto">
            <canvas
              ref={canvasRef}
              aria-label={`PDF page ${current}`}
              className="block bg-white rounded-md border border-edge shadow-sheet max-w-full h-auto"
            />
            {activeBoxes.map((box, i) => (
              <div
                key={i}
                aria-label="Evidence highlight"
                className="absolute bg-evidence/55 mix-blend-multiply border border-amber-500/70 rounded-[2px] pointer-events-none"
                style={{
                  left: `${box.x0 * 100}%`,
                  top: `${box.y0 * 100}%`,
                  width: `${Math.max((box.x1 - box.x0) * 100, 2)}%`,
                  height: `${Math.max((box.y1 - box.y0) * 100, 1.5)}%`,
                }}
              />
            ))}
          </div>
        ) : imageUrl ? (
          <div className="max-w-3xl mx-auto space-y-4">
            <img
              src={imageUrl}
              alt={`Document image ${current}`}
              className="block bg-white rounded-md border border-edge shadow-sheet mx-auto max-w-full h-auto"
            />
            {page?.text && (
              <div className="bg-surface rounded-xl border border-edge shadow-soft p-6">
                <p className="font-mono text-[10px] uppercase tracking-wider text-muted mb-2">TRANSCRIBED TEXT</p>
                <p className="font-serif text-sm leading-relaxed whitespace-pre-wrap text-ink">
                  {renderHighlightedText(page.text, highlight?.page === current ? highlight.snippet : undefined)}
                </p>
              </div>
            )}
          </div>
        ) : (
          <div className="max-w-3xl mx-auto bg-white text-slate-900 dark:bg-surface dark:text-ink rounded-xl border border-edge shadow-sheet p-8 min-h-[540px]">
            <p className="font-serif text-base leading-relaxed whitespace-pre-wrap">
              {page?.text
                ? renderHighlightedText(page.text, highlight?.page === current ? highlight.snippet : undefined)
                : 'No page selected'}
            </p>
          </div>
        )}
      </div>
    </section>
  );
}
