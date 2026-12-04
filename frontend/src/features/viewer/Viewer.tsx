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

interface SlideParagraph {
  text: string;
  level: number;
  bold?: boolean;
  font_pt?: number | null;
  color?: string | null;
  align?: 'left' | 'center' | 'right';
}

interface SlideElement {
  kind: 'text' | 'image' | 'table';
  role?: 'title' | 'body';
  x: number;
  y: number;
  w: number;
  h: number;
  bg_color?: string | null;
  paragraphs?: SlideParagraph[];
  data_uri?: string;
  rows?: string[][];
}

interface SlideItem {
  slide_no: number;
  bg_color?: string;
  title: string;
  notes?: string;
  elements: SlideElement[];
}

interface SlideDeck {
  aspect_ratio: number;
  source: string;
  slides: SlideItem[];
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
  mimeType?: string | null;
  pages: Page[];
  current: number;
  onNavigate: (p: number) => void;
  highlight?: ViewerHighlight | null;
  bestMatchPage?: number | null;
}

const PPT_MIMES = new Set([
  'application/vnd.openxmlformats-officedocument.presentationml.presentation',
  'application/vnd.ms-powerpoint',
]);

type CachedPayload =
  | { kind: 'pdf'; bytes: Uint8Array }
  | { kind: 'slides'; deck: SlideDeck }
  | { kind: 'image'; blob: Blob }
  | { kind: 'text' };

const MAX_VIEWER_CACHE = 8;
const PAYLOAD_CACHE = new Map<string, CachedPayload>();
const IN_FLIGHT_LOADS = new Map<string, Promise<CachedPayload>>();

function cachePut(key: string, value: CachedPayload) {
  PAYLOAD_CACHE.delete(key);
  PAYLOAD_CACHE.set(key, value);
  if (PAYLOAD_CACHE.size > MAX_VIEWER_CACHE) {
    const oldest = PAYLOAD_CACHE.keys().next().value;
    if (oldest) PAYLOAD_CACHE.delete(oldest);
  }
}

async function fetchAuth(url: string) {
  const request = (token: string | null) => fetch(url, {
    headers: token ? { Authorization: `Bearer ${token}` } : {},
  });
  let res = await request(localStorage.getItem('dm_access'));
  if (res.status === 401) res = await request(await refreshGuestToken());
  return res;
}

async function fetchFile(documentId: string) {
  const res = await fetchAuth(`/api/v1/documents/${documentId}/file`);
  if (!res.ok) throw new Error(`API ${res.status}`);
  return res;
}

async function fetchPptPayload(documentId: string): Promise<CachedPayload> {
  try {
    const previewRes = await fetchAuth(`/api/v1/documents/${documentId}/preview`);
    const prevType = (previewRes.headers.get('content-type') || '').toLowerCase();
    if (previewRes.status === 200 && prevType.includes('application/pdf')) {
      return { kind: 'pdf', bytes: new Uint8Array(await previewRes.arrayBuffer()) };
    }
  } catch {
    // Fall through to structured visual slide deck
  }
  const slidesRes = await fetchAuth(`/api/v1/documents/${documentId}/slides`);
  if (slidesRes.ok) {
    return { kind: 'slides', deck: (await slidesRes.json()) as SlideDeck };
  }
  return { kind: 'text' };
}

async function loadViewerPayload(documentId: string, mimeType?: string | null): Promise<CachedPayload> {
  const normalizedMime = (mimeType || '').split(';')[0].trim().toLowerCase();
  const key = `${documentId}::${normalizedMime}`;
  const cached = PAYLOAD_CACHE.get(key);
  if (cached) {
    // Refresh LRU order
    PAYLOAD_CACHE.delete(key);
    PAYLOAD_CACHE.set(key, cached);
    return cached;
  }
  const pending = IN_FLIGHT_LOADS.get(key);
  if (pending) return pending;

  const task = (async (): Promise<CachedPayload> => {
    if (normalizedMime) {
      if (PPT_MIMES.has(normalizedMime)) {
        const res = await fetchPptPayload(documentId);
        cachePut(key, res);
        return res;
      }
      if (!normalizedMime.includes('pdf') && !normalizedMime.startsWith('image/')) {
        const res: CachedPayload = { kind: 'text' };
        cachePut(key, res);
        return res;
      }
    }

    const res = await fetchFile(documentId);
    const contentType = (res.headers.get('content-type') || '').split(';')[0].trim().toLowerCase();
    if (contentType.startsWith('image/')) {
      const payload: CachedPayload = { kind: 'image', blob: await res.blob() };
      cachePut(key, payload);
      return payload;
    }
    if (PPT_MIMES.has(contentType)) {
      const payload = await fetchPptPayload(documentId);
      cachePut(key, payload);
      return payload;
    }
    if (!contentType.includes('application/pdf')) {
      const payload: CachedPayload = { kind: 'text' };
      cachePut(key, payload);
      return payload;
    }
    const payload: CachedPayload = { kind: 'pdf', bytes: new Uint8Array(await res.arrayBuffer()) };
    cachePut(key, payload);
    return payload;
  })();

  IN_FLIGHT_LOADS.set(key, task);
  try {
    return await task;
  } finally {
    IN_FLIGHT_LOADS.delete(key);
  }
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

export default function Viewer({ documentId, mimeType, pages, current, onNavigate, highlight, bestMatchPage }: Props) {
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const [pdf, setPdf] = useState<PDFDocumentProxy | null>(null);
  const [isPdf, setIsPdf] = useState(false);
  const [imageUrl, setImageUrl] = useState<string | null>(null);
  const [slideDeck, setSlideDeck] = useState<SlideDeck | null>(null);
  const [loadingSlides, setLoadingSlides] = useState(false);
  const [showRawText, setShowRawText] = useState(false);
  const [zoom, setZoom] = useState(1);
  const [error, setError] = useState('');
  const pageCount = pdf?.numPages ?? slideDeck?.slides.length ?? pages.length;

  useEffect(() => {
    let cancelled = false;
    let loadingTask: ReturnType<typeof getDocument> | null = null;
    let objectUrl: string | null = null;
    setPdf(null);
    setIsPdf(false);
    setImageUrl(null);
    setSlideDeck(null);
    setLoadingSlides(false);
    setShowRawText(false);
    setZoom(1);
    setError('');

    if (!documentId) return;
    const normalizedMime = (mimeType || '').split(';')[0].trim().toLowerCase();
    const isLikelyPpt = PPT_MIMES.has(normalizedMime);
    (async () => {
      try {
        if (isLikelyPpt) setLoadingSlides(true);
        const payload = await loadViewerPayload(documentId, mimeType);
        if (cancelled) return;
        if (payload.kind === 'image') {
          objectUrl = URL.createObjectURL(payload.blob);
          setImageUrl(objectUrl);
          return;
        }
        if (payload.kind === 'slides') {
          setSlideDeck(payload.deck);
          return;
        }
        if (payload.kind === 'text') return;
        // Clone buffer because pdf.js Worker transfers ownership of the ArrayBuffer.
        loadingTask = getDocument({ data: payload.bytes.slice(0) });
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
      } finally {
        if (!cancelled) setLoadingSlides(false);
      }
    })();

    return () => {
      cancelled = true;
      void loadingTask?.destroy();
      if (objectUrl) URL.revokeObjectURL(objectUrl);
    };
  }, [documentId, mimeType]);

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
  const activeSlide = slideDeck?.slides.find((s) => s.slide_no === current) ?? slideDeck?.slides[current - 1] ?? null;
  const activeBoxes = (highlight?.page === current ? highlight.bboxes : [])?.filter(
    (b) => b.page === current
  ) ?? [];
  const snippetForPage = highlight?.page === current ? highlight.snippet : undefined;

  return (
    <section className="h-full flex flex-col overflow-hidden" aria-label="Document viewer">
      <div className="px-4 py-2.5 max-[640px]:px-2 max-[640px]:py-2 border-b border-edge bg-surface flex flex-wrap items-center justify-between gap-2 shrink-0">
        <div className="inline-flex items-center gap-1 rounded-lg border border-edge bg-subtle p-1">
          <button
            type="button"
            onClick={() => onNavigate(Math.max(1, current - 1))}
            className="w-9 h-9 max-[640px]:w-8 max-[640px]:h-8 rounded-md hover:bg-surface text-ink flex items-center justify-center transition-colors"
            aria-label="Previous page"
          >
            ←
          </button>
          <span className="px-2.5 max-[640px]:px-1.5 font-mono text-xs text-ink whitespace-nowrap">
            {slideDeck ? 'Slide' : 'Page'} {current} <span className="text-muted">/ {pageCount}</span>
          </span>
          <button
            type="button"
            onClick={() => onNavigate(Math.min(pageCount, current + 1))}
            className="w-9 h-9 max-[640px]:w-8 max-[640px]:h-8 rounded-md hover:bg-surface text-ink flex items-center justify-center transition-colors"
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
          {slideDeck && (
            <div className="inline-flex items-center rounded-lg border border-edge bg-subtle p-0.5">
              <button
                type="button"
                onClick={() => setShowRawText(false)}
                className={`px-2.5 py-1 rounded-md font-mono text-[10px] font-semibold ${
                  !showRawText ? 'bg-surface text-ink shadow-soft' : 'text-muted hover:text-ink'
                }`}
              >
                SLIDE VIEW
              </button>
              <button
                type="button"
                onClick={() => setShowRawText(true)}
                className={`px-2.5 py-1 rounded-md font-mono text-[10px] font-semibold ${
                  showRawText ? 'bg-surface text-ink shadow-soft' : 'text-muted hover:text-ink'
                }`}
              >
                RAW TEXT
              </button>
            </div>
          )}
          {(isPdf || (slideDeck && !showRawText)) && (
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
          <p className="rounded-lg border border-warn-edge bg-warn-bg text-warn-ink px-3.5 py-2.5 mb-4 font-mono text-[11px] font-medium">
            OCR FAILED ON THIS PAGE · TEXT MAY BE INCOMPLETE — TRY REPROCESSING
          </p>
        )}
        {page?.is_scanned && !page?.ocr_failed && (page.text ?? '').trim().length < 20 && !error && (
          <p className="rounded-lg border border-warn-edge bg-warn-bg text-warn-ink px-3.5 py-2.5 mb-4 font-mono text-[11px] font-medium">
            SCANNED PAGE · NO TEXT LAYER · OCR MAY IMPROVE THIS PAGE
          </p>
        )}
        {error ? (
          <div className="rounded-xl border border-dashed border-edge bg-surface p-8 font-mono text-sm text-muted text-center">
            {error}
          </div>
        ) : loadingSlides ? (
          <div className="rounded-xl border border-edge bg-surface p-10 font-mono text-xs text-muted text-center max-w-2xl mx-auto">
            RENDERING ORIGINAL SLIDES VIA LIBREOFFICE…
          </div>
        ) : isPdf ? (
          <div className="relative w-fit max-w-full mx-auto">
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
        ) : activeSlide && !showRawText ? (
          <div className="mx-auto space-y-4" style={{ maxWidth: `${Math.round(880 * zoom)}px` }}>
            <div
              aria-label={`Slide ${activeSlide.slide_no}`}
              className="relative w-full rounded-xl border border-edge shadow-sheet overflow-y-auto text-slate-900"
              style={{
                minHeight: '360px',
                aspectRatio: String(slideDeck?.aspect_ratio || 1.7778),
                backgroundColor: activeSlide.bg_color || '#FFFFFF',
              }}
            >
              {activeSlide.elements.map((el, idx) => {
                const posStyle: React.CSSProperties = {
                  left: `${el.x * 100}%`,
                  top: `${el.y * 100}%`,
                  width: `${el.w * 100}%`,
                  height: `${el.h * 100}%`,
                };
                if (el.kind === 'image' && el.data_uri) {
                  return (
                    <div key={idx} className="absolute overflow-hidden flex items-center justify-center" style={posStyle}>
                      <img src={el.data_uri} alt={`Slide ${activeSlide.slide_no} visual ${idx + 1}`} className="w-full h-full object-contain" />
                    </div>
                  );
                }
                if (el.kind === 'table' && el.rows) {
                  return (
                    <div key={idx} className="absolute overflow-auto bg-white/95 rounded border border-slate-200 p-1" style={posStyle}>
                      <table className="w-full border-collapse text-[11px] text-slate-900">
                        <tbody>
                          {el.rows.map((row, ri) => (
                            <tr key={ri} className={ri === 0 ? 'bg-slate-100 font-semibold' : 'border-t border-slate-200'}>
                              {row.map((cell, ci) => (
                                <td key={ci} className="px-2 py-1 border-r last:border-r-0 border-slate-200 align-top">
                                  {renderHighlightedText(cell, snippetForPage)}
                                </td>
                              ))}
                            </tr>
                          ))}
                        </tbody>
                      </table>
                    </div>
                  );
                }
                return (
                  <div
                    key={idx}
                    className="absolute overflow-y-auto px-2 py-1"
                    style={{
                      ...posStyle,
                      ...(el.bg_color ? { backgroundColor: el.bg_color, borderRadius: '6px' } : {}),
                    }}
                  >
                    <div className="space-y-1">
                      {(el.paragraphs ?? []).map((p, pi) => {
                        const basePt = p.font_pt
                          ? Math.max(11, Math.min(34, Math.round(p.font_pt * zoom)))
                          : el.role === 'title'
                            ? 24
                            : 14;
                        return (
                          <p
                            key={pi}
                            style={{
                              fontSize: `${basePt}px`,
                              lineHeight: 1.32,
                              color: p.color || (el.role === 'title' ? '#0F172A' : '#1E293B'),
                              fontWeight: p.bold ? 700 : 400,
                              textAlign: p.align ?? 'left',
                              paddingLeft: `${(p.level || 0) * 16}px`,
                            }}
                          >
                            {p.level > 0 && <span className="mr-1.5 text-indigo-600">•</span>}
                            {renderHighlightedText(p.text, snippetForPage)}
                          </p>
                        );
                      })}
                    </div>
                  </div>
                );
              })}
              {activeSlide.elements.length === 0 && (
                <div className="absolute inset-0 flex items-center justify-center font-mono text-xs text-slate-400">
                  EMPTY SLIDE
                </div>
              )}
            </div>
            {activeSlide.notes && (
              <div className="rounded-xl border border-edge bg-surface p-4 shadow-soft">
                <p className="font-mono text-[10px] uppercase tracking-wider text-muted mb-1">
                  SPEAKER NOTES · SLIDE {activeSlide.slide_no}
                </p>
                <p className="text-xs leading-relaxed text-ink whitespace-pre-wrap">
                  {renderHighlightedText(activeSlide.notes, snippetForPage)}
                </p>
              </div>
            )}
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
                  {renderHighlightedText(page.text, snippetForPage)}
                </p>
              </div>
            )}
          </div>
        ) : (
          <div className="max-w-3xl mx-auto bg-white text-slate-900 dark:bg-surface dark:text-ink rounded-xl border border-edge shadow-sheet p-8 min-h-[540px]">
            <p className="font-serif text-base leading-relaxed whitespace-pre-wrap">
              {page?.text
                ? renderHighlightedText(page.text, snippetForPage)
                : 'No page selected'}
            </p>
          </div>
        )}
      </div>
    </section>
  );
}
