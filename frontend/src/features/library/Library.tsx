import { useEffect, useMemo, useRef, useState } from 'react';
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

export interface CollectionItem {
  id: string;
  name: string;
  description: string | null;
  document_ids: string[];
  document_count: number;
  created_at: string;
}

interface Props {
  docs: Doc[];
  collections?: CollectionItem[];
  onOpen: (id: string, contextDocIds?: string[], projectId?: string) => void;
  onRefresh: () => void;
  onRefreshCollections?: () => void;
  onOpenAuth?: () => void;
  onOpenApi?: () => void;
  onOpenSettings?: () => void;
  onOpenModels?: () => void;
  activeModel?: string;
  maxUploadMb?: number;
  accountMaxUploadMb?: number;
  isGuest?: boolean;
}

function FolderIcon({ open = false, className = 'w-4 h-4' }: { open?: boolean; className?: string }) {
  return (
    <svg viewBox="0 0 20 20" fill="none" className={className} stroke="currentColor" strokeWidth="1.6">
      {open ? (
        <path
          d="M2.5 5.5A1.5 1.5 0 0 1 4 4h4l1.7 2H16a1.5 1.5 0 0 1 1.5 1.5v.5H4.3a1.5 1.5 0 0 0-1.45 1.13L2 14.5V5.5Zm.2 9.5 1.15-4.6A1.5 1.5 0 0 1 5.3 9.25H17a1 1 0 0 1 .97 1.24l-1.1 4.4A1.5 1.5 0 0 1 15.4 16H3.7a1 1 0 0 1-1-1Z"
          strokeLinejoin="round"
        />
      ) : (
        <path
          d="M2.5 5.5A1.5 1.5 0 0 1 4 4h4l1.7 2H16a1.5 1.5 0 0 1 1.5 1.5v7A1.5 1.5 0 0 1 16 16H4a1.5 1.5 0 0 1-1.5-1.5v-9Z"
          strokeLinejoin="round"
        />
      )}
    </svg>
  );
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
  collections = [],
  onOpen,
  onRefresh,
  onRefreshCollections,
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
  const [activeCollectionId, setActiveCollectionId] = useState<string | null>(null);
  const [creatingCollection, setCreatingCollection] = useState(false);
  const [collectionName, setCollectionName] = useState('');
  const [collectionDescription, setCollectionDescription] = useState('');
  const [collectionDocIds, setCollectionDocIds] = useState<string[]>([]);
  const [savingCollection, setSavingCollection] = useState(false);
  const [editingProject, setEditingProject] = useState(false);
  const [editName, setEditName] = useState('');
  const [editDescription, setEditDescription] = useState('');
  const [savingEdit, setSavingEdit] = useState(false);
  const [addingExisting, setAddingExisting] = useState(false);
  const [confirmDeleteProject, setConfirmDeleteProject] = useState(false);

  const openSettings = onOpenSettings ?? onOpenModels;
  const activeCollection = collections.find((c) => c.id === activeCollectionId) ?? null;
  const filedDocIds = useMemo(
    () => new Set(collections.flatMap((c) => c.document_ids)),
    [collections],
  );
  const unfiledDocs = useMemo(
    () => docs.filter((d) => !filedDocIds.has(d.id)),
    [docs, filedDocIds],
  );
  const visibleDocs = activeCollection
    ? docs.filter((d) => activeCollection.document_ids.includes(d.id))
    : unfiledDocs;

  function selectProject(id: string | null) {
    setActiveCollectionId(id);
    setEditingProject(false);
    setAddingExisting(false);
    setConfirmDeleteProject(false);
  }

  async function createCollection(e: React.FormEvent) {
    e.preventDefault();
    if (!collectionName.trim()) return;
    setSavingCollection(true);
    setError('');
    try {
      const created = await api<CollectionItem>('/collections', {
        method: 'POST',
        body: JSON.stringify({
          name: collectionName.trim(),
          description: collectionDescription.trim() || null,
          document_ids: collectionDocIds,
        }),
      });
      setCollectionName('');
      setCollectionDescription('');
      setCollectionDocIds([]);
      setCreatingCollection(false);
      selectProject(created.id);
      onRefreshCollections?.();
    } catch (err) {
      setError(`PROJECT CREATE FAILED · ${err instanceof Error ? err.message : 'UNKNOWN ERROR'}`);
    } finally {
      setSavingCollection(false);
    }
  }

  async function saveProjectEdit(e: React.FormEvent) {
    e.preventDefault();
    if (!activeCollection || !editName.trim()) return;
    setSavingEdit(true);
    setError('');
    try {
      await api(`/collections/${activeCollection.id}`, {
        method: 'PATCH',
        body: JSON.stringify({
          name: editName.trim(),
          description: editDescription.trim(),
        }),
      });
      setEditingProject(false);
      onRefreshCollections?.();
    } catch (err) {
      setError(`PROJECT UPDATE FAILED · ${err instanceof Error ? err.message : 'UNKNOWN ERROR'}`);
    } finally {
      setSavingEdit(false);
    }
  }

  async function deleteCollection(id: string) {
    setError('');
    try {
      await api(`/collections/${id}`, { method: 'DELETE' });
      if (activeCollectionId === id) selectProject(null);
      onRefreshCollections?.();
    } catch (err) {
      setError(`PROJECT DELETE FAILED · ${err instanceof Error ? err.message : 'UNKNOWN ERROR'}`);
    }
  }

  async function toggleDocInCollection(col: CollectionItem, docId: string) {
    setError('');
    try {
      const inCol = col.document_ids.includes(docId);
      if (inCol) {
        await api(`/collections/${col.id}/documents/${docId}`, { method: 'DELETE' });
      } else {
        await api(`/collections/${col.id}/documents`, {
          method: 'POST',
          body: JSON.stringify({ document_id: docId }),
        });
      }
      onRefreshCollections?.();
    } catch (err) {
      setError(`PROJECT UPDATE FAILED · ${err instanceof Error ? err.message : 'UNKNOWN ERROR'}`);
    }
  }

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
      const uploaded = await api<Array<{ id?: string }>>('/documents', { method: 'POST', body: form });
      onRefresh();
      if (activeCollection && Array.isArray(uploaded)) {
        for (const item of uploaded) {
          if (item?.id && !activeCollection.document_ids.includes(item.id)) {
            await api(`/collections/${activeCollection.id}/documents`, {
              method: 'POST',
              body: JSON.stringify({ document_id: item.id }),
            });
          }
        }
        onRefreshCollections?.();
      }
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
      <header className="bg-surface border-b border-edge h-14 flex items-center justify-between gap-2 px-3 sm:px-5 md:px-6 shrink-0">
        <div className="flex items-center gap-2.5 min-w-0">
          <div className="w-6 h-6 rounded-md bg-action text-white flex items-center justify-center font-mono text-xs font-bold">
            D
          </div>
          <span className="font-semibold tracking-tight">DOCMIND</span>
          <span className="text-edge">/</span>
          <span className="font-mono text-xs text-muted uppercase tracking-wider">LIBRARY</span>
        </div>
        <div className="flex items-center gap-1.5 sm:gap-2 font-mono text-xs shrink-0">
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
              className="min-h-[38px] px-2.5 sm:px-3 rounded-lg border border-edge bg-subtle hover:border-action text-ink uppercase tracking-wider flex items-center gap-1.5"
            >
              <span className="w-1.5 h-1.5 rounded-full bg-emerald-500 shrink-0" />
              <span className="max-[1024px]:max-w-[76px] max-[1024px]:truncate">
                {activeModel ? `SETTINGS · ${activeModel}` : 'SETTINGS'}
              </span>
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
            {activeCollection ? (
              <>
                <div className="flex items-center gap-1.5 font-mono text-[11px] uppercase tracking-wider text-muted mb-1.5">
                  <button
                    type="button"
                    onClick={() => selectProject(null)}
                    className="hover:text-ink underline underline-offset-2"
                  >
                    ALL FOLDERS ({collections.length})
                  </button>
                  <span>/</span>
                  <span className="text-ink font-semibold">{activeCollection.name}</span>
                </div>
                <h1 className="text-3xl md:text-4xl font-bold tracking-tight text-ink flex items-center gap-3">
                  <FolderIcon open className="w-8 h-8 text-action shrink-0" />
                  <span>{activeCollection.name}</span>
                </h1>
                {activeCollection.description && (
                  <p className="text-sm text-muted mt-1">{activeCollection.description}</p>
                )}
              </>
            ) : (
              <>
                <p className="font-mono text-[11px] uppercase tracking-wider text-muted mb-1.5">
                  Document Intelligence Workspace
                </p>
                <h1 className="text-3xl md:text-4xl font-bold tracking-tight text-ink">Your files</h1>
              </>
            )}
          </div>
          <button
            type="button"
            onClick={() => inputRef.current?.click()}
            className="rounded-lg bg-action text-white px-4 font-mono text-xs font-semibold min-h-[42px] shadow-soft hover:opacity-95"
          >
            {activeCollection ? 'UPLOAD TO PROJECT' : 'UPLOAD FILE'}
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
            {dragging
              ? 'DROP TO UPLOAD'
              : activeCollection
                ? `DRAG FILES TO FILE INTO "${activeCollection.name.toUpperCase()}"`
                : 'DRAG FILES HERE'}
          </p>
          <p className="text-sm text-muted mb-5">
            {activeCollection && (
              <span className="block font-mono text-[11px] text-action mb-1">
                Uploaded files are saved to Library and automatically placed in {activeCollection.name}.
              </span>
            )}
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

        <section aria-label="Projects and folders" className="mt-8 space-y-5">
          {/* Projects / Folders Section */}
          <div className="space-y-3">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <div className="flex flex-wrap items-center gap-2">
                <h2 className="font-mono text-xs uppercase tracking-wider text-muted">
                  PROJECTS · {collections.length} {collections.length === 1 ? 'FOLDER' : 'FOLDERS'}
                </h2>
                {activeCollection && (
                  <button
                    type="button"
                    onClick={() => selectProject(null)}
                    className="rounded-lg border border-edge bg-surface px-2.5 py-1 font-mono text-[10px] font-medium text-ink hover:border-action min-h-[30px]"
                  >
                    ← BACK TO LIBRARY
                  </button>
                )}
              </div>
              <button
                type="button"
                onClick={() => setCreatingCollection((v) => !v)}
                className="rounded-lg border border-edge bg-subtle px-3 py-1.5 font-mono text-[11px] font-medium text-ink hover:border-action min-h-[34px] flex items-center gap-1.5"
              >
                <FolderIcon className="w-3.5 h-3.5 text-action" />
                <span>{creatingCollection ? 'CANCEL' : '+ NEW PROJECT'}</span>
              </button>
            </div>

            {creatingCollection && (
              <form
                onSubmit={(e) => void createCollection(e)}
                className="rounded-xl border border-edge bg-surface p-4 space-y-3 shadow-soft"
              >
                <div className="grid grid-cols-1 md:grid-cols-2 gap-2">
                  <input
                    aria-label="Project name"
                    value={collectionName}
                    onChange={(e) => setCollectionName(e.target.value)}
                    placeholder="Project name (e.g. Semester 4 · Human Biology)"
                    required
                    className="rounded-lg border border-edge bg-subtle text-ink px-3 py-2 text-xs min-h-[38px]"
                  />
                  <input
                    aria-label="Project description"
                    value={collectionDescription}
                    onChange={(e) => setCollectionDescription(e.target.value)}
                    placeholder="Folder description or notes (optional)"
                    className="rounded-lg border border-edge bg-subtle text-ink px-3 py-2 text-xs min-h-[38px]"
                  />
                </div>
                {unfiledDocs.length > 0 && (
                  <div className="space-y-1.5">
                    <p className="font-mono text-[10px] uppercase tracking-wider text-muted">
                      Include unfiled files (optional):
                    </p>
                    <div className="flex flex-wrap gap-1.5">
                      {unfiledDocs.map((d) => {
                        const checked = collectionDocIds.includes(d.id);
                        return (
                          <button
                            key={d.id}
                            type="button"
                            onClick={() =>
                              setCollectionDocIds((prev) =>
                                prev.includes(d.id) ? prev.filter((id) => id !== d.id) : [...prev, d.id]
                              )
                            }
                            className={`rounded-md border px-2 py-1 font-mono text-[10px] ${
                              checked
                                ? 'bg-action text-white border-action'
                                : 'bg-subtle text-muted border-edge hover:text-ink'
                            }`}
                          >
                            {checked ? '✓ ' : '+ '}
                            {d.name}
                          </button>
                        );
                      })}
                    </div>
                  </div>
                )}
                <div className="flex justify-end gap-2">
                  <button
                    type="button"
                    onClick={() => setCreatingCollection(false)}
                    className="rounded-lg border border-edge bg-subtle px-3 font-mono text-[11px] text-muted hover:text-ink min-h-[36px]"
                  >
                    CANCEL
                  </button>
                  <button
                    type="submit"
                    disabled={savingCollection}
                    className="rounded-lg bg-action text-white px-4 font-mono text-[11px] font-semibold min-h-[36px] hover:opacity-95 disabled:opacity-50"
                  >
                    {savingCollection ? 'SAVING…' : 'CREATE PROJECT'}
                  </button>
                </div>
              </form>
            )}

            {!activeCollection && collections.length === 0 && !creatingCollection && (
              <div className="rounded-xl border border-dashed border-edge bg-surface/60 px-4 py-3 flex flex-wrap items-center justify-between gap-3">
                <p className="font-mono text-[11px] text-muted">
                  No project folders yet. Group related PDFs, slides, and notes into one project folder.
                </p>
                <button
                  type="button"
                  onClick={() => setCreatingCollection(true)}
                  className="font-mono text-[11px] font-semibold text-action hover:underline"
                >
                  CREATE FIRST PROJECT
                </button>
              </div>
            )}

            {!activeCollection && collections.length > 0 && (
              <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-2.5">
                {collections.map((col) => (
                  <button
                    key={col.id}
                    type="button"
                    aria-label={`${col.name} (${col.document_count})`}
                    onClick={() => selectProject(col.id)}
                    className="group rounded-xl border border-edge bg-surface p-3.5 text-left hover:border-action shadow-soft transition-colors flex flex-col justify-between gap-2 min-h-[86px]"
                  >
                    <div className="flex items-start justify-between gap-2 w-full">
                      <div className="flex items-center gap-2 min-w-0">
                        <FolderIcon className="w-4 h-4 text-indigo-600 dark:text-indigo-400 shrink-0" />
                        <span className="font-semibold text-sm text-ink truncate group-hover:underline">
                          {col.name}
                        </span>
                      </div>
                      <span className="font-mono text-[10px] px-2 py-0.5 rounded-full border border-edge bg-subtle text-ink/85 shrink-0">
                        {col.document_count} {col.document_count === 1 ? 'FILE' : 'FILES'}
                      </span>
                    </div>
                    {col.description ? (
                      <p className="text-xs text-muted line-clamp-2">{col.description}</p>
                    ) : (
                      <p className="font-mono text-[10px] text-muted/80 uppercase tracking-wider">
                        OPEN FOLDER →
                      </p>
                    )}
                  </button>
                ))}
              </div>
            )}

            {activeCollection && (
              <div className="rounded-xl border border-action/35 bg-subtle/70 p-4 space-y-3">
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <div className="flex items-center gap-2 font-mono text-[11px] text-ink">
                    <FolderIcon open className="w-4 h-4 text-action shrink-0" />
                    <span>
                      PROJECT · <strong className="font-semibold">{activeCollection.name}</strong> ({visibleDocs.length}{' '}
                      {visibleDocs.length === 1 ? 'file' : 'files'})
                    </span>
                  </div>
                  <div className="flex flex-wrap items-center gap-1.5">
                    {(() => {
                      const readyIds = visibleDocs.filter((d) => d.status === 'ready').map((d) => d.id);
                      return readyIds.length > 0 ? (
                        <button
                          type="button"
                          onClick={() => onOpen(readyIds[0], readyIds, activeCollection.id)}
                          className="rounded-lg bg-action text-white px-3 py-1.5 font-mono text-[10px] font-semibold min-h-[32px] hover:opacity-95"
                        >
                          OPEN PROJECT WORKSPACE
                        </button>
                      ) : null;
                    })()}
                    <button
                      type="button"
                      onClick={() => setAddingExisting((v) => !v)}
                      className="rounded-lg border border-edge bg-surface px-3 py-1.5 font-mono text-[10px] text-ink hover:border-action min-h-[32px]"
                    >
                      {addingExisting ? 'DONE ADDING' : '+ ADD EXISTING FILES'}
                    </button>
                    <button
                      type="button"
                      onClick={() => {
                        setEditName(activeCollection.name);
                        setEditDescription(activeCollection.description ?? '');
                        setEditingProject((v) => !v);
                      }}
                      className="rounded-lg border border-edge bg-surface px-3 py-1.5 font-mono text-[10px] text-ink hover:border-action min-h-[32px]"
                    >
                      EDIT PROJECT
                    </button>
                    <button
                      type="button"
                      onClick={() => setConfirmDeleteProject((v) => !v)}
                      className="rounded-lg border border-edge bg-surface px-3 py-1.5 font-mono text-[10px] text-ink/80 hover:text-danger-ink hover:border-danger-edge min-h-[32px]"
                    >
                      DELETE PROJECT
                    </button>
                  </div>
                </div>

                {confirmDeleteProject && (
                  <div className="rounded-lg border border-danger-edge bg-danger-bg px-3 py-2 flex flex-wrap items-center justify-between gap-2 font-mono text-[11px]">
                    <span className="text-danger-ink">
                      Delete project folder &quot;{activeCollection.name}&quot;? Files inside it will move back to Library.
                    </span>
                    <div className="flex items-center gap-2">
                      <button
                        type="button"
                        onClick={() => void deleteCollection(activeCollection.id)}
                        className="rounded-md bg-red-600 text-white px-3 py-1 font-semibold hover:bg-red-700 min-h-[30px]"
                      >
                        CONFIRM DELETE PROJECT
                      </button>
                      <button
                        type="button"
                        onClick={() => setConfirmDeleteProject(false)}
                        className="rounded-md border border-edge bg-surface text-muted px-3 py-1 min-h-[30px] hover:text-ink"
                      >
                        CANCEL
                      </button>
                    </div>
                  </div>
                )}

                {editingProject && (
                  <form
                    onSubmit={(e) => void saveProjectEdit(e)}
                    className="rounded-lg border border-edge bg-surface p-3 space-y-2"
                  >
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-2">
                      <input
                        aria-label="Edit project name"
                        value={editName}
                        onChange={(e) => setEditName(e.target.value)}
                        required
                        className="rounded-lg border border-edge bg-subtle text-ink px-3 py-1.5 text-xs min-h-[34px]"
                      />
                      <input
                        aria-label="Edit project description"
                        value={editDescription}
                        onChange={(e) => setEditDescription(e.target.value)}
                        placeholder="Folder description (optional)"
                        className="rounded-lg border border-edge bg-subtle text-ink px-3 py-1.5 text-xs min-h-[34px]"
                      />
                    </div>
                    <div className="flex justify-end gap-2">
                      <button
                        type="button"
                        onClick={() => setEditingProject(false)}
                        className="rounded-md border border-edge bg-subtle px-3 font-mono text-[10px] text-muted min-h-[30px]"
                      >
                        CANCEL
                      </button>
                      <button
                        type="submit"
                        disabled={savingEdit}
                        className="rounded-md bg-action text-white px-3 font-mono text-[10px] font-semibold min-h-[30px]"
                      >
                        {savingEdit ? 'SAVING…' : 'SAVE PROJECT'}
                      </button>
                    </div>
                  </form>
                )}

                {addingExisting && (
                  <div className="rounded-lg border border-edge bg-surface p-3 space-y-2">
                    <p className="font-mono text-[10px] uppercase tracking-wider text-muted">
                      Click any library file to add it to {activeCollection.name}:
                    </p>
                    {(() => {
                      const available = unfiledDocs.filter((d) => !activeCollection.document_ids.includes(d.id));
                      return available.length === 0 ? (
                        <p className="font-mono text-[11px] text-muted">
                          No unfiled files left in Library.
                        </p>
                      ) : (
                        <div className="flex flex-wrap gap-1.5">
                          {available.map((d) => (
                            <button
                              key={d.id}
                              type="button"
                              onClick={() => void toggleDocInCollection(activeCollection, d.id)}
                              className="rounded-md border border-edge bg-subtle hover:border-action px-2.5 py-1 font-mono text-[10px] text-ink"
                            >
                              + {d.name}
                            </button>
                          ))}
                        </div>
                      );
                    })()}
                  </div>
                )}
              </div>
            )}
          </div>

          <div className="flex items-center justify-between mb-3">
            <h2 className="font-mono text-xs uppercase tracking-wider text-muted">
              {activeCollection
                ? `${activeCollection.name.toUpperCase()} · ${visibleDocs.length} ${visibleDocs.length === 1 ? 'FILE' : 'FILES'}`
                : collections.length > 0 && docs.length > 0
                  ? `UNFILED FILES · ${visibleDocs.length} ${visibleDocs.length === 1 ? 'FILE' : 'FILES'}`
                  : `LIBRARY · ${visibleDocs.length} FILES`}
            </h2>
            <button
              type="button"
              onClick={onRefresh}
              className="font-mono text-xs text-muted hover:text-ink underline underline-offset-2 min-h-[36px]"
            >
              REFRESH
            </button>
          </div>
          {visibleDocs.length === 0 ? (
            <div className="rounded-xl border border-dashed border-edge bg-surface p-8 font-mono text-xs text-muted text-center">
              {activeCollection
                ? 'NO FILES IN THIS PROJECT FOLDER YET · DRAG FILES ABOVE OR CLICK + ADD EXISTING FILES'
                : docs.length > 0
                  ? 'ALL FILES ARE INSIDE PROJECT FOLDERS · OPEN A FOLDER ABOVE OR UPLOAD HERE TO ADD AN UNFILED FILE'
                  : 'NO DOCUMENTS YET'}
            </div>
          ) : (
            <div className="space-y-2.5">
              {visibleDocs.map((doc) => (
                <div key={doc.id} className="rounded-xl border border-edge bg-surface shadow-soft overflow-hidden transition-colors hover:border-muted/50">
                  <div className="flex items-center gap-2 pr-3">
                    <button
                      type="button"
                      onClick={() =>
                        doc.status === 'ready' &&
                        onOpen(
                          doc.id,
                          activeCollection
                            ? visibleDocs.filter((d) => d.status === 'ready').map((d) => d.id)
                            : undefined,
                          activeCollection?.id
                        )
                      }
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
                        onClick={() =>
                          onOpen(
                            doc.id,
                            activeCollection
                              ? visibleDocs.filter((d) => d.status === 'ready').map((d) => d.id)
                              : undefined,
                            activeCollection?.id
                          )
                        }
                        disabled={doc.status !== 'ready'}
                        aria-label={`Open ${doc.name}`}
                        className="rounded-lg px-3.5 bg-action text-white font-mono text-[11px] font-semibold min-h-[36px] hover:opacity-95 disabled:opacity-35 transition-opacity shadow-soft"
                      >
                        OPEN
                      </button>
                      {activeCollection && (
                        <button
                          type="button"
                          onClick={() => void toggleDocInCollection(activeCollection, doc.id)}
                          aria-label={`Remove ${doc.name} from project`}
                          className="rounded-lg border border-edge px-2.5 bg-subtle text-ink/80 font-mono text-[10px] min-h-[36px] hover:text-danger-ink hover:border-danger-edge transition-colors"
                        >
                          REMOVE
                        </button>
                      )}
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
                  {collections.length > 0 && (
                    <div className="border-t border-edge/60 px-4 py-1.5 flex flex-wrap items-center gap-1.5 bg-subtle/40">
                      <span className="font-mono text-[9px] uppercase tracking-wider text-muted mr-1">
                        PROJECTS:
                      </span>
                      {collections.map((col) => {
                        const member = col.document_ids.includes(doc.id);
                        return (
                          <button
                            key={col.id}
                            type="button"
                            onClick={() => void toggleDocInCollection(col, doc.id)}
                            className={`rounded px-2 py-0.5 font-mono text-[10px] border transition-colors ${
                              member
                                ? 'bg-action/15 text-action border-action/30 font-medium'
                                : 'bg-surface text-muted border-edge hover:text-ink'
                            }`}
                          >
                            {member ? '✓ ' : '+ '}
                            {col.name}
                          </button>
                        );
                      })}
                    </div>
                  )}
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
