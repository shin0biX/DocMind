import { useEffect, useRef, useState } from 'react';
import { api } from '../../lib/api';
import ProgressBar from '../../components/ProgressBar';

interface Doc {
  id: string;
  name: string;
  status: string;
  page_count: number | null;
  chunk_count: number;
  is_demo?: boolean;
  error?: string | null;
}

interface Props {
  docs: Doc[];
  onOpen: (id: string) => void;
  onRefresh: () => void;
  onOpenAuth?: () => void;
  onOpenApi?: () => void;
  onOpenModels?: () => void;
  activeModel?: string;
  maxUploadMb?: number;
  accountMaxUploadMb?: number;
  isGuest?: boolean;
}

export default function Library({
  docs,
  onOpen,
  onRefresh,
  onOpenAuth,
  onOpenApi,
  onOpenModels,
  activeModel,
  maxUploadMb = 100,
  accountMaxUploadMb = 100,
  isGuest = false,
}: Props) {
  const inputRef = useRef<HTMLInputElement>(null);
  const [dragging, setDragging] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [deleting, setDeleting] = useState(false);
  const [confirmId, setConfirmId] = useState<string | null>(null);
  const [error, setError] = useState('');

  useEffect(() => {
    if (!docs.some((d) => !['ready', 'failed'].includes(d.status))) return;
    const timer = window.setInterval(onRefresh, 1000);
    return () => window.clearInterval(timer);
  }, [docs, onRefresh]);

  async function upload(files: FileList | File[]) {
    const list = Array.from(files);
    if (!list.length) return;
    const maxBytes = maxUploadMb * 1024 * 1024;
    const oversized = list.find((file) => file.size > maxBytes);
    if (oversized) {
      const sizeMb = (oversized.size / (1024 * 1024)).toFixed(1);
      const hint = isGuest && accountMaxUploadMb > maxUploadMb
        ? ` Sign in via ACCOUNT for up to ${accountMaxUploadMb} MB.`
        : '';
      setError(`UPLOAD FAILED · ${oversized.name} (${sizeMb} MB) exceeds the ${maxUploadMb} MB limit.${hint}`);
      if (inputRef.current) inputRef.current.value = '';
      return;
    }
    setError('');
    setUploading(true);
    try {
      const form = new FormData();
      for (const file of list) form.append('files', file);
      await api('/documents', { method: 'POST', body: form });
      onRefresh();
    } catch (err) {
      setError(`UPLOAD FAILED · ${err instanceof Error ? err.message : 'UNKNOWN ERROR'}`);
    } finally {
      setUploading(false);
      if (inputRef.current) inputRef.current.value = '';
    }
  }

  async function remove(id: string) {
    setError('');
    setDeleting(true);
    try {
      await api(`/documents/${id}`, { method: 'DELETE' });
      setConfirmId(null);
      onRefresh();
    } catch (err) {
      setError(`DELETE FAILED · ${err instanceof Error ? err.message : 'UNKNOWN ERROR'}`);
    } finally {
      setDeleting(false);
    }
  }

  async function reprocess(id: string) {
    setError('');
    try {
      await api(`/documents/${id}/reprocess`, { method: 'POST' });
      onRefresh();
    } catch (err) {
      setError(`RETRY FAILED · ${err instanceof Error ? err.message : 'UNKNOWN ERROR'}`);
    }
  }

  const processingDoc = docs.find((d) => !['ready', 'failed'].includes(d.status));
  const stageMessage = processingDoc?.status === 'ocr'
    ? `OCR IN PROGRESS · TRANSCRIBING SCANNED PAGES (${processingDoc.name})`
    : processingDoc
      ? `${processingDoc.status.toUpperCase()} · ${processingDoc.name}`
      : 'UPLOADING FILES';

  return (
    <div className="min-h-screen bg-bone text-ink font-sans flex flex-col">
      <header className="bg-ink text-bone h-14 flex items-center justify-between px-6 shrink-0">
        <div className="flex items-center">
          <div className="w-5 h-5 bg-evidence mr-3" />
          <span className="font-bold tracking-tight">DOCMIND</span>
          <span className="font-mono text-xs text-bone/70 ml-4">LIBRARY</span>
        </div>
        {(onOpenModels || onOpenApi || onOpenAuth) && (
          <div className="flex items-center gap-3 font-mono text-xs uppercase tracking-widest">
            {onOpenModels && (
              <button type="button" onClick={onOpenModels} className="min-h-[44px] px-2 hover:text-evidence">
                {activeModel ? `MODELS · ${activeModel}` : 'MODELS'}
              </button>
            )}
            {onOpenApi && (
              <button type="button" onClick={onOpenApi} className="min-h-[44px] px-2 hover:text-evidence">
                API
              </button>
            )}
            {onOpenAuth && (
              <button type="button" onClick={onOpenAuth} className="min-h-[44px] px-2 hover:text-evidence">
                ACCOUNT
              </button>
            )}
          </div>
        )}
      </header>

      <main className="flex-1 max-w-5xl w-full mx-auto p-6 md:p-10">
        <div className="flex items-end justify-between gap-4 mb-8">
          <div>
            <p className="font-mono text-xs uppercase tracking-widest text-muted mb-2">DOCUMENT WORKBENCH</p>
            <h1 className="text-4xl md:text-5xl font-bold tracking-tight">Your files</h1>
          </div>
          <button
            onClick={() => inputRef.current?.click()}
            className="bg-action text-white border-2 border-ink px-5 font-mono text-xs font-bold min-h-[44px] shadow-[3px_3px_0_#111]"
          >
            UPLOAD FILE
          </button>
        </div>

        <input
          ref={inputRef}
          type="file"
          accept=".pdf,.docx,.doc,.pptx,.ppt,.xlsx,.rtf,.md,.markdown,.txt,.log,.csv,.tsv,.json,.jsonl,.html,.htm,.xml,.yaml,.yml,.png,.jpg,.jpeg,.webp,application/pdf,application/msword,application/vnd.openxmlformats-officedocument.wordprocessingml.document,application/vnd.ms-powerpoint,application/vnd.openxmlformats-officedocument.presentationml.presentation,application/vnd.openxmlformats-officedocument.spreadsheetml.sheet,application/rtf,text/markdown,text/plain,text/csv,text/tab-separated-values,application/json,text/html,image/png,image/jpeg,image/webp"
          multiple
          className="hidden"
          onChange={(e) => e.target.files && upload(e.target.files)}
        />

        <section
          aria-label="Upload documents"
          onDragOver={(e) => { e.preventDefault(); setDragging(true); }}
          onDragLeave={() => setDragging(false)}
          onDrop={(e) => {
            e.preventDefault();
            setDragging(false);
            upload(e.dataTransfer.files);
          }}
          className={`border-3 border-dashed border-ink bg-paper p-10 md:p-16 text-center ${dragging ? 'bg-evidence' : ''}`}
        >
          <p className="font-mono text-sm font-bold mb-3">{dragging ? 'DROP TO UPLOAD' : 'DRAG FILES HERE'}</p>
          <p className="text-muted mb-5">
            PDF, DOC/DOCX, PPT/PPTX, XLSX, MD, CSV, HTML, JSON, RTF, TXT &amp; Images · up to {maxUploadMb} MB
            {isGuest && accountMaxUploadMb > maxUploadMb ? ` (${accountMaxUploadMb} MB signed in)` : ''}
          </p>
          <button
            onClick={() => inputRef.current?.click()}
            disabled={uploading}
            className="bg-ink text-bone border-2 border-ink px-6 font-mono text-xs font-bold min-h-[44px] disabled:opacity-50"
          >
            {uploading ? 'UPLOADING…' : 'CHOOSE FILES'}
          </button>
        </section>

        <ProgressBar label={stageMessage} active={uploading || Boolean(processingDoc)} />
        {error && <p className="border-3 border-ink bg-evidence p-3 mt-5 font-mono text-xs font-bold">{error}</p>}

        <section className="mt-10">
          <div className="flex items-center justify-between mb-3">
            <h2 className="font-mono text-xs uppercase tracking-widest">LIBRARY · {docs.length} FILES</h2>
            <button onClick={onRefresh} className="font-mono text-xs underline min-h-[44px]">REFRESH</button>
          </div>
          {docs.length === 0 ? (
            <div className="border-3 border-ink bg-surface p-6 font-mono text-sm text-muted">NO DOCUMENTS YET</div>
          ) : (
            <div className="space-y-3">
              {docs.map((doc) => (
                <div key={doc.id} className="border-3 border-ink bg-paper">
                  <div className="flex items-stretch">
                    <button
                      onClick={() => doc.status === 'ready' && onOpen(doc.id)}
                      disabled={doc.status !== 'ready'}
                      className="flex-1 p-4 flex items-center justify-between gap-4 text-left min-h-[44px] enabled:hover:bg-evidence disabled:opacity-70"
                    >
                      <span className="font-bold break-all">{doc.name}</span>
                      <span className="font-mono text-[11px] uppercase tracking-wider shrink-0">
                        {doc.status} · {doc.page_count ?? '—'} PP
                      </span>
                    </button>
                    <button
                      onClick={() => onOpen(doc.id)}
                      disabled={doc.status !== 'ready'}
                      aria-label={`Open ${doc.name}`}
                      className="border-l-3 border-ink px-4 bg-action text-white font-mono text-[11px] font-bold min-h-[44px] hover:bg-ink disabled:opacity-50"
                    >
                      OPEN
                    </button>
                    {doc.status === 'failed' && !doc.is_demo && (
                      <button
                        onClick={() => void reprocess(doc.id)}
                        aria-label={`Retry ${doc.name}`}
                        className="border-l-3 border-ink px-4 bg-evidence font-mono text-[11px] font-bold min-h-[44px] hover:bg-action hover:text-white"
                      >
                        RETRY
                      </button>
                    )}
                    {!doc.is_demo && (
                      <button
                        onClick={() => setConfirmId(confirmId === doc.id ? null : doc.id)}
                        disabled={deleting}
                        aria-label={`Delete ${doc.name}`}
                        className="border-l-3 border-ink px-4 bg-surface font-mono text-[11px] font-bold min-h-[44px] hover:bg-evidence disabled:opacity-50"
                      >
                        DELETE
                      </button>
                    )}
                  </div>
                  {doc.status === 'failed' && doc.error && (
                    <div className="border-t-2 border-dashed border-ink bg-surface px-4 py-2 font-mono text-[11px] text-muted break-words">
                      ERROR · {doc.error}
                    </div>
                  )}
                  {confirmId === doc.id && (
                    <div className="border-t-3 border-dashed border-ink p-3 flex flex-wrap items-center gap-3 font-mono text-[11px]">
                      <span className="font-bold">DELETE {doc.name}?</span>
                      <button
                        onClick={() => remove(doc.id)}
                        disabled={deleting}
                        className="bg-action text-white border-2 border-ink px-3 min-h-[44px] font-bold disabled:opacity-50"
                      >
                        {deleting ? 'DELETING…' : 'CONFIRM DELETE'}
                      </button>
                      <button
                        onClick={() => setConfirmId(null)}
                        className="border-2 border-ink px-3 min-h-[44px] hover:bg-evidence"
                      >
                        CANCEL
                      </button>
                    </div>
                  )}
                </div>
              ))}
            </div>
          )}
        </section>
      </main>
    </div>
  );
}
