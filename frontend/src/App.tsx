import { useState, useEffect, useRef } from 'react';
import { useQuery } from '@tanstack/react-query';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { api } from './lib/api';
import { useAppStore } from './app/store';
import PageMap from './features/pagemap/PageMap';
import Viewer from './features/viewer/Viewer';
import Ask from './features/ask/Ask';
import Summary from './features/summary/Summary';
import Extract from './features/extract/Extract';
import ApiDrawer from './features/api-drawer/ApiDrawer';

interface Doc { id: string; name: string; status: string; page_count: number | null }
interface Page { page_no: number; text: string; width: number | null; height: number | null }

function fetchSSE(body: unknown, handlers: Record<string, (d: any) => void>, signal?: AbortSignal) {
  const token = localStorage.getItem('dm_access');
  return fetch('/api/v1/chat', {
    method: 'POST', signal,
    headers: { 'Content-Type': 'application/json', ...(token ? { Authorization: `Bearer ${token}` } : {}) },
    body: JSON.stringify(body),
  }).then(async (res) => {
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
  });
}

function Workbench() {
  const activeId = useAppStore((s) => s.activeDocumentId);
  const [tab, setTab] = useState<'ask' | 'summary' | 'extract'>('ask');
  const [apiOpen, setApiOpen] = useState(false);
  const [page, setPage] = useState(1);
  const [heat, setHeat] = useState<Record<string, number>>({});
  const [streaming, setStreaming] = useState(false);
  const [answer, setAnswer] = useState('');
  const [headline, setHeadline] = useState('');
  const [citations, setCitations] = useState<any[]>([]);
  const [grounding, setGrounding] = useState<any>(null);
  const [usage, setUsage] = useState<any>(null);
  const ctrl = useRef<AbortController | null>(null);

  const { data: docs = [] } = useQuery<Doc[]>({ queryKey: ['docs'], queryFn: () => api('/documents') });
  const doc = docs.find((d) => d.id === activeId);
  const { data: pages = [] } = useQuery<Page[]>({
    queryKey: ['pages', activeId], queryFn: () => api(`/documents/${activeId}/pages`), enabled: !!activeId,
  });

  useEffect(() => { if (!activeId && docs.length) useAppStore.getState().setActiveDocument(docs[0].id); }, [docs, activeId]);

  const ask = (question: string) => {
    if (!activeId) return;
    setAnswer(''); setHeadline(''); setCitations([]); setGrounding(null); setUsage(null); setHeat({});
    setStreaming(true);
    ctrl.current = new AbortController();
    fetchSSE({ document_ids: [activeId], question }, {
      status: () => {},
      heat: (d) => setHeat(d.page_heat),
      token: (d) => setAnswer((a) => a + d.text),
      citations: (d) => { setCitations(d.citations); setGrounding(d.grounding); },
      usage: (d) => { setUsage(d); setHeadline(d.headline ?? ''); },
      done: () => setStreaming(false),
    }, ctrl.current.signal).finally(() => setStreaming(false));
  };

  return (
    <div className="min-h-screen bg-bone text-ink font-sans flex flex-col">
      <header className="bg-ink text-bone h-14 flex items-center px-6 justify-between shrink-0">
        <div className="flex items-center gap-3">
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
          <Viewer pages={pages} current={page} onNavigate={setPage} />
        </div>
        <div className="bg-surface overflow-hidden flex flex-col">
          <div className="flex border-b-3 border-ink shrink-0">
            {(['ask', 'summary', 'extract'] as const).map((t) => (
              <button key={t} onClick={() => setTab(t)}
                className={`flex-1 px-4 py-3 font-mono text-xs uppercase tracking-widest min-h-[44px] ${tab === t ? 'bg-ink text-bone' : 'bg-surface'}`}>
                {t}
              </button>
            ))}
          </div>
          <div className="flex-1 overflow-hidden">
            {tab === 'ask' && <Ask onSubmit={ask} streaming={streaming} answer={answer} headline={headline}
              citations={citations} grounding={grounding} usage={usage} />}
            {tab === 'summary' && <Summary documentId={activeId} />}
            {tab === 'extract' && <Extract documentId={activeId} />}
          </div>
        </div>
      </main>
      <ApiDrawer open={apiOpen} onClose={() => setApiOpen(false)} />
    </div>
  );
}

const queryClient = new QueryClient();

export default function App() {
  return <QueryClientProvider client={queryClient}><Workbench /></QueryClientProvider>;
}
