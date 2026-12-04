import { useEffect, useRef, useState } from 'react';
import { api } from '../../lib/api';
import { useAppStore } from '../../app/store';
import { resolveTheme } from '../../lib/theme';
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
  onOpenSettings?: () => void;
  onOpenModels?: () => void;
  activeModel?: string;
  maxUploadMb?: number;
  accountMaxUploadMb?: number;
  isGuest?: boolean;
}

function ThemeIcon({ isDark }: { isDark: boolean }) {
  return isDark ? (
    <svg viewBox="0 0 20 20" fill="none" className="w-4 h-4" stroke="currentColor" strokeWidth="1.6">
      <circle cx="10" cy="10" r="3.5" />
      <path d="M10 2.5v2M10 15.5v2M2.5 10h2M15.5 10h2M4.7 4.7l1.4 1.4M13.9 13.9l1.4 1.4M15.3 4.7l-1.4 1.4M6.1 13.9l-1.4 1.4" strokeLinecap="round" />
    </svg>
  ) : (
    <svg viewBox="0 0 20 20" fill="none" className="w-4 h-4" stroke="currentColor" strokeWidth="1.6">
      <path d="M16.5 11.8A6.8 6.8 0 0 1 8.2 3.5a6.8 6.8 0 1 0 8.3 8.3Z" strokeLinejoin="round" />
    </svg>
  );
}

export default function Library({
  docs,
  onOpen,
  onRefresh,
  onOpenAuth,
  onOpenApi,
  onOpenSettings,
  onOpenModels,
  activeModel,
  maxUploadMb = 100,
  accountMaxUploadMb = 100,
  isGuest = false,
}: Props) {
  const inputRef = useRef<HTMLInputElement>(null);
  const theme = useAppStore((s) => s.theme);
  const setTheme = useAppStore((s) => s.setTheme);
  const isDark = resolveTheme(theme) === 'dark';

  const [dragging, setDragging] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [deleting, setDeleting] = useState(false);
  const [confirmId, setConfirmId] = useState<string | null>(null);
  const [error, setError] = useState('');

  const openSettings = onOpenSettings ?? onOpenModels;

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
    <div className="min-h-screen bg-canvas text-ink font-sans flex flex-col">
      <header className="bg-surface border-b border-edge h-14 flex items-center justify-between px-5 md:px-6 shrink-0">
        <div className="flex items-center gap-2.5">
          <div className="w-6 h-6 rounded-md bg-action text-white flex items-center justify-center font-mono text-xs font-bold">
            D
          </div>
          <span className="font-semibold tracking-tight">DOCMIND</span>
          <span className="text-edge">/</span>
          <span className="font-mono text-xs text-muted uppercase tracking-wider">LIBRARY</span>
        </div>
        <div className="flex items-center gap-2 font-mono text-xs">
          <button
            type="button"
            onClick={() => setTheme(isDark ? 'light' : 'dark')}
            aria-label="Toggle dark mode"
            title={isDark ? 'Switch to light mode' : 'Switch to dark mode'}
            className="w-9 h-9 rounded-lg border border-edge bg-subtle hover:bg-canvas flex items-center justify-center text-muted hover:text-ink"
          >
            <ThemeIcon isDark={isDark} />
          </button>
          {openSettings && (
            <button
              type="button"
              onClick={openSettings}
              className="min-h-[38px] px-3 rounded-lg border border-edge bg-subtle hover:border-action text-ink uppercase tracking-wider flex items-center gap-1.5"
            >
              <span className="w-1.5 h-1.5 rounded-full bg-emerald-500" />
              <span>{activeModel ? `SETTINGS · ${activeModel}` : 'SETTINGS'}</span>
            </button>
          )}
          {onOpenApi && (
            <button
              type="button"
              onClick={onOpenApi}
              className="min-h-[38px] px-3 rounded-lg hover:bg-subtle text-muted hover:text-ink uppercase tracking-wider"
            >
              API
            </button>
          )}
          {onOpenAuth && (
            <button
              type="button"
              onClick={onOpenAuth}
              className="min-h-[38px] px-3 rounded-lg hover:bg-subtle text-muted hover:text-ink uppercase tracking-wider"
            >
              ACCOUNT
            </button>
          )}
        </div>
      </header>

      <main className="flex-1 max-w-4xl w-full mx-auto p-6 md:p-10">
        <div className="flex flex-wrap items-end justify-between gap-4 mb-8">
          <div>
            <p className="font-mono text-[11px] uppercase tracking-wider text-muted mb-1.5">
              Document Intelligence Workspace
            </p>
            <h1 className="text-3xl md:text-4xl font-bold tracking-tight text-ink">Your files</h1>
          </div>
          <button
            type="button"
            onClick={() => inputRef.current?.click()}
            className="rounded-lg bg-action text-white px-4 font-mono text-xs font-semibold min-h-[42px] shadow-soft hover:opacity-95"
          >
            UPLOAD FILE
          </button>
        </div>

        <input
          ref={inputRef}
          type="file"
          aria-label="Choose files to upload"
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
          className={`rounded-xl border-2 border-dashed p-10 md:p-14 text-center transition-colors ${
            dragging
              ? 'border-action bg-action/10'
              : 'border-edge bg-surface hover:border-muted/60 shadow-soft'
          }`}
        >
          <p className="font-mono text-xs font-semibold uppercase tracking-wider text-ink mb-2">
            {dragging ? 'DROP TO UPLOAD' : 'DRAG FILES HERE'}
          </p>
          <p className="text-sm text-muted mb-5">
            PDF, DOC/DOCX, PPT/PPTX, XLSX, MD, CSV, HTML, JSON, RTF, TXT &amp; Images · up to {maxUploadMb} MB
            {isGuest && accountMaxUploadMb > maxUploadMb ? ` (${accountMaxUploadMb} MB signed in)` : ''}
          </p>
          <button
            type="button"
            onClick={() => inputRef.current?.click()}
            disabled={uploading}
            className="rounded-lg border border-edge bg-subtle hover:bg-canvas text-ink px-5 font-mono text-xs font-medium min-h-[42px] disabled:opacity-50"
          >
            {uploading ? 'UPLOADING…' : 'CHOOSE FILES'}
          </button>
        </section>

        <div className="mt-5">
          <ProgressBar label={stageMessage} active={uploading || Boolean(processingDoc)} />
        </div>
        {error && (
          <p className="rounded-lg border border-danger-edge bg-danger-bg text-danger-ink p-3.5 mt-4 font-mono text-xs font-medium">
            {error}
          </p>
        )}

        <section className="mt-8">
          <div className="flex items-center justify-between mb-3">
            <h2 className="font-mono text-xs uppercase tracking-wider text-muted">
              LIBRARY · {docs.length} FILES
            </h2>
            <button
              type="button"
              onClick={onRefresh}
              className="font-mono text-xs text-muted hover:text-ink underline underline-offset-2 min-h-[36px]"
            >
              REFRESH
            </button>
          </div>
          {docs.length === 0 ? (
            <div className="rounded-xl border border-dashed border-edge bg-surface p-8 font-mono text-xs text-muted text-center">
              NO DOCUMENTS YET
            </div>
          ) : (
            <div className="space-y-2.5">
              {docs.map((doc) => (
                <div key={doc.id} className="rounded-xl border border-edge bg-surface shadow-soft overflow-hidden transition-colors hover:border-muted/50">
                  <div className="flex items-center gap-2 pr-3">
                    <button
                      type="button"
                      onClick={() => doc.status === 'ready' && onOpen(doc.id)}
                      disabled={doc.status !== 'ready'}
                      className="flex-1 px-4 py-3.5 flex items-center justify-between gap-4 text-left min-h-[52px] enabled:hover:bg-subtle/60 disabled:opacity-70 transition-colors rounded-l-xl"
                    >
                      <span className="font-medium text-sm text-ink break-all">{doc.name}</span>
                      <span
                        className={`font-mono text-[11px] font-medium uppercase tracking-wider shrink-0 px-2.5 py-0.5 rounded-full border ${
                          doc.status === 'ready'
                            ? 'bg-success-bg text-success-ink border-success-edge'
                            : doc.status === 'failed'
                              ? 'bg-danger-bg text-danger-ink border-danger-edge'
                              : 'bg-warn-bg text-warn-ink border-warn-edge'
                        }`}
                      >
                        {doc.status} · {doc.page_count ?? '—'} PP
                      </span>
                    </button>
                    <div className="flex items-center gap-1.5 shrink-0">
                      <button
                        type="button"
                        onClick={() => onOpen(doc.id)}
                        disabled={doc.status !== 'ready'}
                        aria-label={`Open ${doc.name}`}
                        className="rounded-lg px-3.5 bg-action text-white font-mono text-[11px] font-semibold min-h-[36px] hover:opacity-95 disabled:opacity-35 transition-opacity shadow-soft"
                      >
                        OPEN
                      </button>
                      {doc.status === 'failed' && !doc.is_demo && (
                        <button
                          type="button"
                          onClick={() => void reprocess(doc.id)}
                          aria-label={`Retry ${doc.name}`}
                          className="rounded-lg border border-warn-edge px-3 bg-warn-bg text-warn-ink font-mono text-[11px] font-semibold min-h-[36px] hover:opacity-90"
                        >
                          RETRY
                        </button>
                      )}
                      {!doc.is_demo && (
                        <button
                          type="button"
                          onClick={() => setConfirmId(confirmId === doc.id ? null : doc.id)}
                          disabled={deleting}
                          aria-label={`Delete ${doc.name}`}
                          className="rounded-lg border border-edge px-3 bg-subtle text-muted font-mono text-[11px] min-h-[36px] hover:text-danger-ink hover:bg-danger-bg hover:border-danger-edge disabled:opacity-50 transition-colors"
                        >
                          DELETE
                        </button>
                      )}
                    </div>
                  </div>
                  {doc.status === 'failed' && doc.error && (
                    <div className="border-t border-danger-edge bg-danger-bg px-4 py-2 font-mono text-[11px] text-danger-ink break-words">
                      ERROR · {doc.error}
                    </div>
                  )}
                  {confirmId === doc.id && (
                    <div className="border-t border-edge bg-subtle px-4 py-2.5 flex flex-wrap items-center gap-2.5 font-mono text-[11px]">
                      <span className="font-semibold text-ink">DELETE {doc.name}?</span>
                      <button
                        type="button"
                        onClick={() => remove(doc.id)}
                        disabled={deleting}
                        className="rounded-md bg-red-600 text-white px-3 min-h-[34px] font-semibold hover:bg-red-700 disabled:opacity-50"
                      >
                        {deleting ? 'DELETING…' : 'CONFIRM DELETE'}
                      </button>
                      <button
                        type="button"
                        onClick={() => setConfirmId(null)}
                        className="rounded-md border border-edge bg-surface px-3 min-h-[34px] text-muted hover:text-ink"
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
