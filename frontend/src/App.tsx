import { useState, useEffect, useRef } from 'react';
import { useQuery } from '@tanstack/react-query';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { api, refreshGuestToken } from './lib/api';
import { useAppStore } from './app/store';
import PageMap from './features/pagemap/PageMap';
import Viewer from './features/viewer/Viewer';
import Ask from './features/ask/Ask';
import Summary from './features/summary/Summary';
import Extract from './features/extract/Extract';
import Library from './features/library/Library';
import QuestionBank from './features/bank/QuestionBank';
import ApiDrawer from './features/api-drawer/ApiDrawer';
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
  const [tab, setTab] = useState<'ask' | 'summary' | 'extract' | 'bank'>('ask');
  const [apiOpen, setApiOpen] = useState(false);
  const [paletteOpen, setPaletteOpen] = useState(false);
  const [page, setPage] = useState(1);
  const [heat, setHeat] = useState<Record<string, number>>({});
  const [streaming, setStreaming] = useState(false);
  const [answer, setAnswer] = useState('');
  const [headline, setHeadline] = useState('');
  const [citations, setCitations] = useState<any[]>([]);
  const [grounding, setGrounding] = useState<any>(null);
  const [usage, setUsage] = useState<any>(null);
  const [pinnedQuestion, setPinnedQuestion] = useState('');
  const [askError, setAskError] = useState('');
  const [conversationId, setConversationId] = useState<string | null>(null);
  const [history, setHistory] = useState<Array<{ role: string; content: string }>>([]);
  const ctrl = useRef<AbortController | null>(null);
  const askTimer = useRef<number | null>(null);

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
    setConversationId(null);
    setHistory([]);
  }, [activeId]);

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'k') { e.preventDefault(); setPaletteOpen(true); }
    };
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
  }, []);

  const handlers: Record<string, (d: any) => void> = {
    status: () => {},
    conversation: (d) => setConversationId(d.id),
    heat: (d) => setHeat(d.page_heat),
    token: (d) => setAnswer((a) => a + d.text),
    citations: (d) => { setCitations(d.citations); setGrounding(d.grounding); },
    usage: (d) => { setUsage(d); setHeadline(d.headline ?? ''); },
    error: (d) => { setAskError(d.message ?? 'GENERATION FAILED'); setStreaming(false); },
    done: () => setStreaming(false),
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
    setAskError(''); setPinnedQuestion('');
    setStreaming(true);
    const controller = new AbortController();
    ctrl.current = controller;
    askTimer.current = window.setTimeout(() => controller.abort('timeout'), 300_000);
    fetchSSE({
      document_ids: [activeId],
      question,
      ...(conversationId ? { conversation_id: conversationId } : {}),
    }, handlers, controller.signal)
      .catch(() => setAskError('REQUEST TIMED OUT · TRY AGAIN'))
      .finally(() => {
        if (askTimer.current) window.clearTimeout(askTimer.current);
        setStreaming(false);
      });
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
  // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [docs.length]);

  if (!authReady) {
    return <div className="min-h-screen bg-bone text-ink flex items-center justify-center font-mono text-xs uppercase tracking-widest">OPENING LIBRARY…</div>;
  }

  if (!activeId) {
    return <Library docs={docs} onOpen={(id) => useAppStore.getState().setActiveDocument(id)} onRefresh={() => void refetchDocs()} />;
  }

  return (
    <div className="min-h-screen bg-bone text-ink font-sans flex flex-col">
      <header className="bg-ink text-bone h-14 flex items-center px-6 justify-between shrink-0">
        <div className="flex items-center gap-3">
          <button
            onClick={() => useAppStore.getState().setActiveDocument(null)}
            aria-label="Back to library"
            className="w-11 h-11 border-2 border-bone flex items-center justify-center text-lg hover:bg-bone hover:text-ink"
          >
            ←
          </button>
          <div className="w-5 h-5 bg-evidence" />
          <span className="font-bold tracking-tight">DOCMIND</span>
          <span className="font-mono text-xs text-bone/70 ml-4">{doc?.name ?? 'NO DOCUMENT'} · {doc?.page_count ?? 0} PP</span>
        </div>
        <div className="flex items-center gap-4 font-mono text-xs uppercase tracking-widest">
          <button onClick={() => useAppStore.getState().setActiveDocument(null)}>LIBRARY</button>
          <button onClick={() => setApiOpen(true)}>API</button>
          <span>${usage?.cost_usd ?? '—'}</span>
          <span>⌘K</span>
        </div>
      </header>

      <main className="flex-1 grid grid-cols-[1fr_480px] max-[1280px]:grid-cols-[1fr_400px] max-[1024px]:grid-cols-1 overflow-hidden">
        <div className="p-6 overflow-auto border-r-3 border-ink">
          <PageMap pageCount={doc?.page_count ?? 0} heat={heat} currentPage={page} onSelect={setPage} />
          <Viewer documentId={activeId} pages={pages} current={page} onNavigate={setPage} />
        </div>
        <div className="bg-surface overflow-hidden flex flex-col">
          <div className="flex border-b-3 border-ink shrink-0">
            {(['ask', 'summary', 'extract', 'bank'] as const).map((t) => (
              <button key={t} onClick={() => setTab(t)}
                className={`flex-1 px-4 py-3 font-mono text-xs uppercase tracking-widest min-h-[44px] ${tab === t ? 'bg-ink text-bone' : 'bg-surface'}`}>
                {t}
              </button>
            ))}
          </div>
          <div className={`flex-1 overflow-hidden ${tab === 'ask' ? '' : 'hidden'}`}>
            <Ask onSubmit={ask} streaming={streaming} answer={answer} headline={headline}
              citations={citations} grounding={grounding} usage={usage} pinnedQuestion={pinnedQuestion} error={askError} history={history} />
          </div>
          <div className={`flex-1 overflow-hidden ${tab === 'summary' ? '' : 'hidden'}`}>
            <Summary documentId={activeId} />
          </div>
          <div className={`flex-1 overflow-hidden ${tab === 'extract' ? '' : 'hidden'}`}>
            <Extract documentId={activeId} />
          </div>
          <div className={`flex-1 overflow-hidden ${tab === 'bank' ? '' : 'hidden'}`}>
            <QuestionBank documentId={activeId} />
          </div>
        </div>
      </main>
      <ApiDrawer open={apiOpen} onClose={() => setApiOpen(false)} />
      <Palette open={paletteOpen} onClose={() => setPaletteOpen(false)} actions={[
        { label: 'Open library', run: () => useAppStore.getState().setActiveDocument(null) },
        { label: 'New conversation', run: () => { setTab('ask'); setAnswer(''); setHeadline(''); setCitations([]); } },
        { label: 'Summarize document', run: () => setTab('summary') },
        { label: 'Run extraction', run: () => setTab('extract') },
        { label: 'Open question bank', run: () => setTab('bank') },
        { label: 'Open API drawer', run: () => setApiOpen(true) },
      ]} />
    </div>
  );
}

const queryClient = new QueryClient();

export default function App() {
  return <QueryClientProvider client={queryClient}><Workbench /></QueryClientProvider>;
}
