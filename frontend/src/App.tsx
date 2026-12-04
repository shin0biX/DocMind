import { useState, useEffect, useRef } from 'react';
import { useQuery, QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { api, apiBlob, apiText, refreshGuestToken } from './lib/api';
import { useAppStore } from './app/store';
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

function Workbench() {
  const activeId = useAppStore((s) => s.activeDocumentId);
  const [authReady, setAuthReady] = useState(false);
  const [tab, setTab] = useState<'ask' | 'summary' | 'outline'>('ask');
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
    queryKey: ['pages', activeId], queryFn: () => api(`/documents/${activeId}/pages`), enabled: !!activeId,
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
      if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'k') { e.preventDefault(); setPaletteOpen(true); }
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
    return <div className="min-h-screen bg-bone text-ink flex items-center justify-center font-mono text-xs uppercase tracking-widest">OPENING LIBRARY…</div>;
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
          onOpenModels={() => setModelsOpen(true)}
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
        />
      </>
    );
  }

  return (
    <div className="min-h-screen bg-bone text-ink font-sans flex flex-col">
      <header className="bg-ink text-bone h-14 flex items-center px-4 md:px-6 justify-between shrink-0">
        <div className="flex items-center gap-3 min-w-0">
          <button
            onClick={() => useAppStore.getState().setActiveDocument(null)}
            aria-label="Back to library"
            className="w-11 h-11 border-2 border-bone flex items-center justify-center text-lg hover:bg-bone hover:text-ink shrink-0"
          >
            ←
          </button>
          <div className="w-5 h-5 bg-evidence shrink-0" />
          <span className="font-bold tracking-tight">DOCMIND</span>
          <span className="font-mono text-xs text-bone/70 ml-2 truncate max-[640px]:hidden">{doc?.name ?? 'NO DOCUMENT'} · {doc?.page_count ?? 0} PP</span>
        </div>
        <div className="flex items-center gap-2 md:gap-4 font-mono text-xs uppercase tracking-widest shrink-0">
          <button onClick={() => setModelsOpen(true)} className="min-h-[44px] px-2 hover:text-evidence max-[900px]:hidden">
            {activeModel ? `MODELS · ${activeModel}` : 'MODELS'}
          </button>
          <button onClick={() => setHistoryOpen(true)} className="min-h-[44px] px-2 hover:text-evidence">HISTORY</button>
          <button onClick={() => useAppStore.getState().setActiveDocument(null)} className="min-h-[44px] px-2 hover:text-evidence">LIBRARY</button>
          <button onClick={() => setApiOpen(true)} className="min-h-[44px] px-2 hover:text-evidence">API</button>
          <button onClick={() => setAuthOpen(true)} className="min-h-[44px] px-2 hover:text-evidence">ACCOUNT</button>
          <span className="max-[640px]:hidden">${usage?.cost_usd ?? '—'}</span>
          <button onClick={() => setPaletteOpen(true)} aria-label="Open command palette" className="min-h-[44px] px-2 border border-bone/40 hover:bg-bone hover:text-ink">⌘K</button>
        </div>
      </header>

      <main className="flex-1 grid grid-cols-[1fr_480px] max-[1280px]:grid-cols-[1fr_400px] max-[1024px]:grid-cols-1 overflow-hidden">
        <div className="p-6 overflow-auto border-r-3 border-ink max-[1024px]:border-r-0 max-[1024px]:border-b-3">
          <PageMap pageCount={doc?.page_count ?? 0} heat={heat} currentPage={page} onSelect={setPage} />
          <Viewer
            documentId={activeId}
            pages={pages}
            current={page}
            onNavigate={setPage}
            highlight={highlight}
            bestMatchPage={bestMatchPage}
          />
        </div>
        <div className="bg-surface overflow-hidden flex flex-col max-[1024px]:border-t-3 max-[1024px]:border-ink">
          <div className="flex border-b-3 border-ink shrink-0">
            {(['ask', 'summary', 'outline'] as const).map((t) => (
              <button key={t} onClick={() => setTab(t)}
                className={`flex-1 px-4 py-3 font-mono text-xs uppercase tracking-widest min-h-[44px] ${tab === t ? 'bg-ink text-bone' : 'bg-surface'}`}>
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
      />
      <Palette open={paletteOpen} onClose={() => setPaletteOpen(false)} actions={[
        { label: 'Open library', run: () => useAppStore.getState().setActiveDocument(null) },
        { label: 'New conversation', run: () => { setTab('ask'); setConversationId(null); setHistory([]); setAnswer(''); setHeadline(''); setCitations([]); } },
        { label: 'Open history', run: () => setHistoryOpen(true) },
        ...(conversationId ? [
          { label: 'Export chat (.pdf)', run: () => void exportCurrentChat('pdf') },
          { label: 'Export chat (.md)', run: () => void exportCurrentChat('md') },
        ] : []),
        { label: 'Summarize document', run: () => setTab('summary') },
        { label: 'Open document outline', run: () => setTab('outline') },
        { label: 'Switch AI model / provider', run: () => setModelsOpen(true) },
        { label: 'Open API drawer', run: () => setApiOpen(true) },
        { label: 'Account settings', run: () => setAuthOpen(true) },
      ]} />
    </div>
  );
}

const queryClient = new QueryClient();

export default function App() {
  return <QueryClientProvider client={queryClient}><Workbench /></QueryClientProvider>;
}
