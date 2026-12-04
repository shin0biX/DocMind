import { useState, useEffect, useRef } from 'react';
import { useQuery, QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { api, apiBlob, apiText, refreshGuestToken } from './lib/api';
import { useAppStore } from './app/store';
import { resolveTheme } from './lib/theme';
import PageMap from './features/pagemap/PageMap';
import Viewer, { type ViewerHighlight } from './features/viewer/Viewer';
import Ask, { type Citation } from './features/ask/Ask';
import Summary from './features/summary/Summary';
import Outline from './features/outline/Outline';
import Library from './features/library/Library';
import ApiDrawer from './features/api-drawer/ApiDrawer';
import HistoryDrawer from './features/history/HistoryDrawer';
import AuthModal from './features/auth/AuthModal';
import ModelsModal from './features/models/ModelsModal';
import Palette from './features/palette/Palette';
import { DEMO_FLAG, DEMO_QUESTION, replay } from './features/demo/replay';

interface Doc { id: string; name: string; status: string; page_count: number | null; chunk_count: number; is_demo: boolean }
interface Page { page_no: number; text: string; width: number | null; height: number | null; is_scanned?: boolean; ocr_failed?: boolean }

async function fetchSSE(body: unknown, handlers: Record<string, (d: any) => void>, signal?: AbortSignal) {
  const payload = JSON.stringify(body);
  const request = (token: string | null) => fetch('/api/v1/chat', {
    method: 'POST', signal,
    headers: { 'Content-Type': 'application/json', ...(token ? { Authorization: `Bearer ${token}` } : {}) },
    body: payload,
  });

  let res = await request(localStorage.getItem('dm_access'));
  if (res.status === 401) {
    res = await request(await refreshGuestToken());
  }
  if (!res.ok) throw new Error(`API ${res.status}`);

  const reader = res.body?.getReader();
  if (!reader) return;
  const dec = new TextDecoder();
  let buf = '';
  while (true) {
    const { done, value } = await reader.read();
    if (done) break;
    buf += dec.decode(value, { stream: true });
    const parts = buf.split('\n\n');
    buf = parts.pop() ?? '';
    for (const part of parts) {
      const event = part.match(/event: (\w+)/)?.[1];
      const dataLine = part.match(/data: (.+)/)?.[1];
      if (event && dataLine && handlers[event]) handlers[event](JSON.parse(dataLine));
    }
  }
}

function ThemeToggleIcon({ isDark }: { isDark: boolean }) {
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

function useIsDesktop() {
  const [desktop, setDesktop] = useState(() => {
    if (typeof window === 'undefined' || typeof window.matchMedia !== 'function') return true;
    return window.matchMedia('(min-width: 1024px)').matches;
  });

  useEffect(() => {
    if (typeof window === 'undefined' || typeof window.matchMedia !== 'function') return;
    const mq = window.matchMedia('(min-width: 1024px)');
    setDesktop(mq.matches);
    const onChange = (e: MediaQueryListEvent) => setDesktop(e.matches);
    mq.addEventListener('change', onChange);
    return () => mq.removeEventListener('change', onChange);
  }, []);

  return desktop;
}

function Workbench() {
  const isDesktop = useIsDesktop();
  const activeId = useAppStore((s) => s.activeDocumentId);
  const theme = useAppStore((s) => s.theme);
  const setTheme = useAppStore((s) => s.setTheme);
  const isDark = resolveTheme(theme) === 'dark';

  const [authReady, setAuthReady] = useState(false);
  const [tab, setTab] = useState<'ask' | 'summary' | 'outline'>('ask');
  const [railTab, setRailTab] = useState<'pages' | 'sources'>('pages');
  const [sidebarOpen, setSidebarOpen] = useState(true);
  const [panelWidth, setPanelWidth] = useState(440);
  const [apiOpen, setApiOpen] = useState(false);
  const [historyOpen, setHistoryOpen] = useState(false);
  const [authOpen, setAuthOpen] = useState(false);
  const [modelsOpen, setModelsOpen] = useState(false);
  const [activeModel, setActiveModel] = useState('');
  const [uploadLimits, setUploadLimits] = useState({ maxUploadMb: 100, accountMaxUploadMb: 100, isGuest: false });
  const [paletteOpen, setPaletteOpen] = useState(false);
  const [selectedDocIds, setSelectedDocIds] = useState<string[]>([]);
  const [page, setPage] = useState(1);
  const [highlight, setHighlight] = useState<ViewerHighlight | null>(null);
  const [heat, setHeat] = useState<Record<string, number>>({});
  const [streaming, setStreaming] = useState(false);
  const [statusLine, setStatusLine] = useState('');
  const [answer, setAnswer] = useState('');
  const [headline, setHeadline] = useState('');
  const [citations, setCitations] = useState<Citation[]>([]);
  const [grounding, setGrounding] = useState<any>(null);
  const [usage, setUsage] = useState<any>(null);
  const [pinnedQuestion, setPinnedQuestion] = useState('');
  const [askError, setAskError] = useState('');
  const [conversationId, setConversationId] = useState<string | null>(null);
  const [history, setHistory] = useState<Array<{ role: string; content: string }>>([]);
  const ctrl = useRef<AbortController | null>(null);
  const askTimer = useRef<number | null>(null);
  const prevActiveId = useRef<string | null>(null);

  useEffect(() => {
    if (localStorage.getItem('dm_access')) {
      setAuthReady(true);
      return;
    }
    fetch('/api/v1/auth/guest', { method: 'POST' })
      .then(async (res) => {
        if (!res.ok) throw new Error('Guest session failed');
        const data = await res.json();
        localStorage.setItem('dm_access', data.access_token);
      })
      .finally(() => setAuthReady(true));
  }, []);

  const refreshSessionMeta = () => {
    const token = localStorage.getItem('dm_access');
    if (!token) return;
    fetch('/api/v1/models/settings', { headers: { Authorization: `Bearer ${token}` } })
      .then(async (res) => {
        if (!res.ok) return;
        const data = await res.json() as { chat_model?: string };
        if (data.chat_model) setActiveModel(data.chat_model);
      })
      .catch(() => {});
    fetch('/api/v1/usage', { headers: { Authorization: `Bearer ${token}` } })
      .then(async (res) => {
        if (!res.ok) return;
        const data = await res.json() as { max_upload_mb?: number; account_max_upload_mb?: number; is_guest?: boolean };
        if (typeof data.max_upload_mb === 'number') {
          setUploadLimits({
            maxUploadMb: data.max_upload_mb,
            accountMaxUploadMb: data.account_max_upload_mb ?? data.max_upload_mb,
            isGuest: Boolean(data.is_guest),
          });
        }
      })
      .catch(() => {});
  };

  useEffect(() => {
    if (!authReady) return;
    refreshSessionMeta();
  }, [authReady]);

  const { data: docs = [], refetch: refetchDocs } = useQuery<Doc[]>({
    queryKey: ['docs'],
    queryFn: () => api('/documents'),
    enabled: authReady,
  });
  const doc = docs.find((d) => d.id === activeId);
  const { data: pages = [] } = useQuery<Page[]>({
    queryKey: ['pages', activeId],
    queryFn: () => api(`/documents/${activeId}/pages`),
    enabled: !!activeId,
  });

  useEffect(() => {
    const prev = prevActiveId.current;
    prevActiveId.current = activeId;
    setSelectedDocIds(activeId ? [activeId] : []);
    setConversationId(null);
    setHistory([]);
    setHighlight(null);
    setPage(1);
    if (prev !== null && prev !== activeId) {
      if (askTimer.current) window.clearTimeout(askTimer.current);
      ctrl.current?.abort();
      setStreaming(false);
      setStatusLine('');
      setAnswer('');
      setHeadline('');
      setCitations([]);
      setGrounding(null);
      setUsage(null);
      setHeat({});
      setPinnedQuestion('');
      setAskError('');
    }
  }, [activeId]);

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'k') {
        e.preventDefault();
        setPaletteOpen(true);
      }
    };
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
  }, []);

  const handlers: Record<string, (d: any) => void> = {
    status: (d) => setStatusLine(String(d.message ?? d.stage ?? '').toUpperCase()),
    conversation: (d) => setConversationId(d.id),
    heat: (d) => setHeat(d.page_heat),
    token: (d) => setAnswer((a) => a + d.text),
    citations: (d) => {
      const list = (d.citations ?? []) as Citation[];
      setCitations(list);
      setGrounding(d.grounding);
      if (list[0]) {
        setHighlight({ page: list[0].page_start, bboxes: list[0].bboxes, snippet: list[0].snippet });
      }
    },
    usage: (d) => { setUsage(d); setHeadline(d.headline ?? ''); },
    error: (d) => { setAskError(d.message ?? 'GENERATION FAILED'); setStreaming(false); },
    done: () => setStreaming(false),
  };

  const stopGeneration = () => {
    if (askTimer.current) window.clearTimeout(askTimer.current);
    ctrl.current?.abort();
    setStreaming(false);
  };

  const ask = async (question: string) => {
    if (!activeId) return;
    if (conversationId) {
      try {
        setHistory(await api<Array<{ role: string; content: string }>>(`/conversations/${conversationId}/messages`));
      } catch {
        setHistory([]);
      }
    }
    if (askTimer.current) window.clearTimeout(askTimer.current);
    ctrl.current?.abort();
    setAnswer(''); setHeadline(''); setCitations([]); setGrounding(null); setUsage(null); setHeat({});
    setHighlight(null); setStatusLine(''); setAskError(''); setPinnedQuestion('');
    setStreaming(true);
    const controller = new AbortController();
    ctrl.current = controller;
    askTimer.current = window.setTimeout(() => controller.abort('timeout'), 300_000);
    const docIds = selectedDocIds.length ? selectedDocIds : [activeId];
    fetchSSE({
      document_ids: docIds,
      question,
      ...(conversationId ? { conversation_id: conversationId } : {}),
    }, handlers, controller.signal)
      .catch((err) => {
        if (controller.signal.aborted && controller.signal.reason !== 'timeout') return;
        setAskError(err?.message ?? 'REQUEST TIMED OUT · TRY AGAIN');
      })
      .finally(() => {
        if (askTimer.current) window.clearTimeout(askTimer.current);
        setStreaming(false);
      });
  };

  const loadConversation = async (id: string) => {
    const msgs = await api<Array<{ role: string; content: string; headline?: string; citations?: Citation[]; grounding?: any }>>(
      `/conversations/${id}/messages`
    );
    setConversationId(id);
    setHistory(msgs.map((m) => ({ role: m.role, content: m.content })));
    const lastAssistant = [...msgs].reverse().find((m) => m.role === 'assistant');
    if (lastAssistant) {
      setAnswer(lastAssistant.content);
      setHeadline(lastAssistant.headline ?? '');
      setCitations(lastAssistant.citations ?? []);
      setGrounding(lastAssistant.grounding ?? null);
    }
    setTab('ask');
  };

  const exportCurrentChat = async (format: 'md' | 'pdf' = 'pdf') => {
    if (!conversationId) return;
    try {
      const url = format === 'pdf'
        ? URL.createObjectURL(await apiBlob(`/conversations/${conversationId}/export?format=pdf`))
        : URL.createObjectURL(
          new Blob([await apiText(`/conversations/${conversationId}/export?format=md`)], { type: 'text/markdown' })
        );
      const a = document.createElement('a');
      a.href = url;
      a.download = `docmind-chat-${conversationId.slice(0, 8)}.${format}`;
      a.click();
      URL.revokeObjectURL(url);
    } catch (err: any) {
      setAskError(err?.message ?? 'EXPORT FAILED');
    }
  };

  const toggleContextDoc = (id: string) => {
    if (!activeId || id === activeId) return;
    setSelectedDocIds((prev) =>
      prev.includes(id) ? prev.filter((item) => item !== id) : [...prev, id]
    );
  };

  const startResize = (e: React.MouseEvent) => {
    e.preventDefault();
    const startX = e.clientX;
    const startW = panelWidth;
    const onMove = (ev: MouseEvent) => {
      const next = Math.min(640, Math.max(340, startW + (startX - ev.clientX)));
      setPanelWidth(next);
    };
    const onUp = () => {
      window.removeEventListener('mousemove', onMove);
      window.removeEventListener('mouseup', onUp);
    };
    window.addEventListener('mousemove', onMove);
    window.addEventListener('mouseup', onUp);
  };

  // First visit: run a deterministic cached demo (zero cost) after documents load.
  useEffect(() => {
    if (!docs.length || localStorage.getItem(DEMO_FLAG)) return;
    const target = docs.find((d) => d.is_demo && (d.name.toLowerCase().includes('msa') || d.name.toLowerCase().includes('agreement')))
      ?? docs.find((d) => d.is_demo);
    if (!target) return;
    localStorage.setItem(DEMO_FLAG, '1');
    useAppStore.getState().setActiveDocument(target.id);
    setTab('ask');
    setPinnedQuestion(DEMO_QUESTION);
    setStreaming(true);
    const timer = window.setTimeout(() => {
      replay(handlers).finally(() => setStreaming(false));
    }, 800);
    return () => window.clearTimeout(timer);
  }, [docs.length]);

  const bestMatchPage = citations[0]?.page_start ?? null;

  if (!authReady) {
    return (
      <div className="min-h-screen bg-canvas text-ink flex items-center justify-center font-mono text-xs uppercase tracking-widest">
        OPENING LIBRARY…
      </div>
    );
  }

  if (!activeId) {
    return (
      <>
        <Library
          docs={docs}
          onOpen={(id) => useAppStore.getState().setActiveDocument(id)}
          onRefresh={() => void refetchDocs()}
          onOpenAuth={() => setAuthOpen(true)}
          onOpenApi={() => setApiOpen(true)}
          onOpenSettings={() => setModelsOpen(true)}
          activeModel={activeModel}
          maxUploadMb={uploadLimits.maxUploadMb}
          accountMaxUploadMb={uploadLimits.accountMaxUploadMb}
          isGuest={uploadLimits.isGuest}
        />
        <ApiDrawer open={apiOpen} onClose={() => setApiOpen(false)} />
        <AuthModal open={authOpen} onClose={() => setAuthOpen(false)} onAuthChange={() => { refreshSessionMeta(); void refetchDocs(); }} />
        <ModelsModal
          open={modelsOpen}
          onClose={() => setModelsOpen(false)}
          onSaved={(state) => setActiveModel(state.chat_model)}
          onOpenAuth={() => setAuthOpen(true)}
          onOpenApi={() => setApiOpen(true)}
        />
      </>
    );
  }

  return (
    <div className="h-screen bg-canvas text-ink font-sans flex flex-col overflow-hidden">
      <header className="bg-surface border-b border-edge h-12 flex items-center px-3 md:px-4 justify-between shrink-0">
        <div className="flex items-center gap-2 min-w-0">
          <button
            type="button"
            onClick={() => setSidebarOpen((v) => !v)}
            aria-label="Toggle sidebar"
            className="w-8 h-8 rounded-md border border-edge bg-subtle hover:bg-canvas flex items-center justify-center text-muted hover:text-ink max-[1024px]:hidden"
          >
            ☰
          </button>
          <button
            type="button"
            onClick={() => useAppStore.getState().setActiveDocument(null)}
            aria-label="Back to library"
            className="w-8 h-8 rounded-md border border-edge bg-subtle hover:bg-canvas flex items-center justify-center text-ink shrink-0"
          >
            ←
          </button>
          <div className="w-5 h-5 rounded-md bg-action text-white flex items-center justify-center font-mono text-[10px] font-bold shrink-0">
            D
          </div>
          <span className="font-semibold text-sm tracking-tight">DOCMIND</span>
          <span className="text-edge max-[640px]:hidden">/</span>
          <span className="font-mono text-xs text-muted truncate max-[640px]:hidden">
            {doc?.name ?? 'NO DOCUMENT'} · {doc?.page_count ?? 0} pp
          </span>
        </div>

        <div className="flex items-center gap-1.5 md:gap-2 shrink-0">
          <button
            type="button"
            onClick={() => setTheme(isDark ? 'light' : 'dark')}
            aria-label="Toggle dark mode"
            title={isDark ? 'Switch to light mode' : 'Switch to dark mode'}
            className="w-8 h-8 rounded-md border border-edge bg-subtle hover:bg-canvas flex items-center justify-center text-muted hover:text-ink"
          >
            <ThemeToggleIcon isDark={isDark} />
          </button>
          <button
            type="button"
            onClick={() => setModelsOpen(true)}
            className="h-8 px-2.5 rounded-md border border-edge bg-subtle hover:border-action font-mono text-[11px] text-ink max-[900px]:hidden flex items-center gap-1.5"
          >
            <span className="w-1.5 h-1.5 rounded-full bg-emerald-500" />
            <span>{activeModel ? `SETTINGS · ${activeModel}` : 'SETTINGS'}</span>
          </button>
          <button
            type="button"
            onClick={() => setHistoryOpen(true)}
            className="h-8 px-2 rounded-md hover:bg-subtle font-mono text-[11px] text-muted hover:text-ink"
          >
            HISTORY
          </button>
          <button
            type="button"
            onClick={() => useAppStore.getState().setActiveDocument(null)}
            className="h-8 px-2 rounded-md hover:bg-subtle font-mono text-[11px] text-muted hover:text-ink max-[640px]:hidden"
          >
            LIBRARY
          </button>
          <button
            type="button"
            onClick={() => setApiOpen(true)}
            className="h-8 px-2 rounded-md hover:bg-subtle font-mono text-[11px] text-muted hover:text-ink max-[768px]:hidden"
          >
            API
          </button>
          <button
            type="button"
            onClick={() => setAuthOpen(true)}
            className="h-8 px-2 rounded-md hover:bg-subtle font-mono text-[11px] text-muted hover:text-ink"
          >
            ACCOUNT
          </button>
          <span className="font-mono text-[11px] text-muted px-1 max-[640px]:hidden">
            ${usage?.cost_usd ?? '—'}
          </span>
          <button
            type="button"
            onClick={() => setPaletteOpen(true)}
            aria-label="Open command palette"
            className="h-8 px-2 rounded-md border border-edge bg-subtle hover:bg-canvas font-mono text-[11px] text-muted hover:text-ink"
          >
            ⌘K
          </button>
        </div>
      </header>

      <main className="flex-1 flex flex-col lg:flex-row overflow-hidden">
        {isDesktop && sidebarOpen && (
          <aside className="w-56 shrink-0 border-r border-edge bg-surface flex flex-col overflow-hidden">
            <div className="p-2 border-b border-edge flex gap-1 bg-subtle/60 shrink-0">
              {(['pages', 'sources'] as const).map((rt) => (
                <button
                  key={rt}
                  type="button"
                  onClick={() => setRailTab(rt)}
                  className={`flex-1 py-1.5 rounded-md font-mono text-[10px] font-semibold uppercase tracking-wider transition-colors ${
                    railTab === rt ? 'bg-surface text-ink shadow-soft border border-edge' : 'text-muted hover:text-ink'
                  }`}
                >
                  {rt === 'pages' ? 'Pages' : `Sources (${docs.length})`}
                </button>
              ))}
            </div>

            {railTab === 'pages' ? (
              <PageMap layout="rail" pageCount={doc?.page_count ?? 0} heat={heat} currentPage={page} onSelect={setPage} />
            ) : (
              <div className="flex-1 overflow-y-auto p-2.5 space-y-2">
                {docs.filter((d) => d.status === 'ready').map((d) => {
                  const isActive = d.id === activeId;
                  const included = selectedDocIds.includes(d.id);
                  return (
                    <div
                      key={d.id}
                      className={`rounded-lg border p-2 transition-colors ${
                        isActive ? 'border-action bg-action/5' : 'border-edge bg-paper'
                      }`}
                    >
                      <button
                        type="button"
                        onClick={() => useAppStore.getState().setActiveDocument(d.id)}
                        className="w-full text-left text-xs font-medium text-ink truncate hover:text-action"
                      >
                        {d.name}
                      </button>
                      <div className="flex items-center justify-between mt-1.5">
                        <span className="font-mono text-[10px] text-muted">{d.page_count ?? '—'} pp</span>
                        {!isActive && (
                          <button
                            type="button"
                            onClick={() => toggleContextDoc(d.id)}
                            className={`rounded px-1.5 py-0.5 font-mono text-[9px] border ${
                              included
                                ? 'bg-action text-white border-action'
                                : 'bg-subtle text-muted border-edge hover:text-ink'
                            }`}
                          >
                            {included ? 'IN CHAT' : '+ ADD'}
                          </button>
                        )}
                      </div>
                    </div>
                  );
                })}
                <button
                  type="button"
                  onClick={() => useAppStore.getState().setActiveDocument(null)}
                  className="w-full rounded-lg border border-dashed border-edge p-2 font-mono text-[10px] text-muted hover:text-ink hover:border-action"
                >
                  + Upload in Library
                </button>
              </div>
            )}
          </aside>
        )}

        {/* Mobile / tablet horizontal Page Map fallback */}
        {!isDesktop && (
          <div className="px-4 pt-3 border-b border-edge bg-surface shrink-0">
            <PageMap pageCount={doc?.page_count ?? 0} heat={heat} currentPage={page} onSelect={setPage} />
          </div>
        )}

        <div className="flex-1 min-w-0 flex flex-col overflow-hidden">
          <Viewer
            documentId={activeId}
            pages={pages}
            current={page}
            onNavigate={setPage}
            highlight={highlight}
            bestMatchPage={bestMatchPage}
          />
        </div>

        <div
          role="separator"
          aria-orientation="vertical"
          aria-label="Resize panel"
          onMouseDown={startResize}
          className="w-1.5 bg-transparent hover:bg-action/30 active:bg-action/50 cursor-col-resize shrink-0 transition-colors max-[1024px]:hidden"
        />

        <div
          style={{ width: panelWidth }}
          className="bg-surface border-l border-edge overflow-hidden flex flex-col shrink-0 max-[1024px]:!w-full max-[1024px]:h-[46vh] max-[1024px]:border-l-0 max-[1024px]:border-t"
        >
          <div className="p-2 m-3 mb-0 rounded-lg bg-subtle border border-edge flex gap-1 shrink-0">
            {(['ask', 'summary', 'outline'] as const).map((t) => (
              <button
                key={t}
                type="button"
                onClick={() => setTab(t)}
                className={`flex-1 px-3 py-2 rounded-md font-mono text-xs uppercase tracking-wider min-h-[38px] transition-colors ${
                  tab === t
                    ? 'bg-surface text-ink font-semibold shadow-soft border border-edge'
                    : 'text-muted hover:text-ink'
                }`}
              >
                {t}
              </button>
            ))}
          </div>

          <div className={`flex-1 overflow-hidden ${tab === 'ask' ? '' : 'hidden'}`}>
            <Ask
              onSubmit={ask}
              onStop={stopGeneration}
              onCite={(c) => {
                setPage(c.page_start);
                setHighlight({ page: c.page_start, bboxes: c.bboxes, snippet: c.snippet });
              }}
              onExport={(fmt) => void exportCurrentChat(fmt)}
              canExport={Boolean(conversationId)}
              contextDocs={docs.filter((d) => d.status === 'ready').map((d) => ({ id: d.id, name: d.name }))}
              selectedDocIds={selectedDocIds}
              onToggleDoc={toggleContextDoc}
              currentPage={page}
              streaming={streaming}
              answer={answer}
              headline={headline}
              citations={citations}
              grounding={grounding}
              usage={usage}
              statusLine={statusLine}
              pinnedQuestion={pinnedQuestion}
              error={askError}
              history={history}
            />
          </div>
          <div className={`flex-1 overflow-hidden ${tab === 'summary' ? '' : 'hidden'}`}>
            <Summary documentId={activeId} onJumpPage={(p) => setPage(p)} />
          </div>
          <div className={`flex-1 overflow-hidden ${tab === 'outline' ? '' : 'hidden'}`}>
            <Outline
              documentName={doc?.name}
              pageCount={doc?.page_count ?? 0}
              chunkCount={doc?.chunk_count ?? 0}
              pages={pages}
              onJumpPage={(p) => setPage(p)}
              onHighlightSnippet={(hl) => {
                setPage(hl.page);
                setHighlight(hl);
              }}
              onAskPrompt={(prompt) => {
                setTab('ask');
                void ask(prompt);
              }}
            />
          </div>
        </div>
      </main>

      <ApiDrawer open={apiOpen} onClose={() => setApiOpen(false)} />
      <HistoryDrawer open={historyOpen} onClose={() => setHistoryOpen(false)} onSelect={(id) => void loadConversation(id)} />
      <AuthModal open={authOpen} onClose={() => setAuthOpen(false)} onAuthChange={() => { refreshSessionMeta(); void refetchDocs(); }} />
      <ModelsModal
        open={modelsOpen}
        onClose={() => setModelsOpen(false)}
        onSaved={(state) => setActiveModel(state.chat_model)}
        onOpenAuth={() => setAuthOpen(true)}
        onOpenApi={() => setApiOpen(true)}
      />
      <Palette
        open={paletteOpen}
        onClose={() => setPaletteOpen(false)}
        actions={[
          { label: 'Open library', run: () => useAppStore.getState().setActiveDocument(null) },
          { label: 'New conversation', run: () => { setTab('ask'); setConversationId(null); setHistory([]); setAnswer(''); setHeadline(''); setCitations([]); } },
          { label: 'Toggle dark / light mode', run: () => setTheme(isDark ? 'light' : 'dark') },
          { label: 'Open settings (Theme, API key & Models)', run: () => setModelsOpen(true) },
          { label: 'Open history', run: () => setHistoryOpen(true) },
          ...(conversationId ? [
            { label: 'Export chat (.pdf)', run: () => void exportCurrentChat('pdf') },
            { label: 'Export chat (.md)', run: () => void exportCurrentChat('md') },
          ] : []),
          { label: 'Summarize document', run: () => setTab('summary') },
          { label: 'Open document outline', run: () => setTab('outline') },
          { label: 'Open API drawer', run: () => setApiOpen(true) },
          { label: 'Account settings', run: () => setAuthOpen(true) },
        ]}
      />
    </div>
  );
}

const queryClient = new QueryClient();

export default function App() {
  return <QueryClientProvider client={queryClient}><Workbench /></QueryClientProvider>;
}
