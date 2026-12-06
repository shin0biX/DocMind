import { useState, useEffect, useRef } from 'react';
import { useQuery, QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { api, apiBlob, apiText, refreshGuestToken } from './lib/api';
import { useAppStore } from './app/store';
import { resolveTheme } from './lib/theme';
import PageMap from './features/pagemap/PageMap';
import Viewer, { type ViewerHighlight } from './features/viewer/Viewer';
import Ask, {
  type AnswerStatus,
  type Citation,
  type ClaimItem,
  type ContradictionNote,
  type QuestionComponentItem,
} from './features/ask/Ask';
import EvidenceInspector from './features/evidence/EvidenceInspector';
import Compare, { type CompareItem, type CompareReport } from './features/compare/Compare';
import Summary from './features/summary/Summary';
import Outline from './features/outline/Outline';
import Extract from './features/extract/Extract';
import Library, { type CollectionItem } from './features/library/Library';
import ApiDrawer from './features/api-drawer/ApiDrawer';
import HistoryDrawer from './features/history/HistoryDrawer';
import AuthModal from './features/auth/AuthModal';
import ModelsModal from './features/models/ModelsModal';
import Palette from './features/palette/Palette';
import { DEMO_FLAG, DEMO_QUESTION, replay } from './features/demo/replay';

interface Doc { id: string; name: string; mime_type?: string; status: string; page_count: number | null; chunk_count: number; is_demo: boolean }
interface Page { page_no: number; text: string; width: number | null; height: number | null; is_scanned?: boolean; ocr_failed?: boolean }

interface CompareSplitState {
  active: boolean;
  docAId: string;
  docAName: string;
  pageA: number;
  hlA: ViewerHighlight | null;
  docBId: string;
  docBName: string;
  pageB: number;
  hlB: ViewerHighlight | null;
}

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
  const [tab, setTab] = useState<'ask' | 'compare' | 'evidence' | 'summary' | 'outline' | 'extract'>('ask');
  const [railTab, setRailTab] = useState<'pages' | 'sources'>('pages');
  const [sidebarOpen, setSidebarOpen] = useState(true);
  const [panelWidth, setPanelWidth] = useState(460);
  const [apiOpen, setApiOpen] = useState(false);
  const [historyOpen, setHistoryOpen] = useState(false);
  const [authOpen, setAuthOpen] = useState(false);
  const [modelsOpen, setModelsOpen] = useState(false);
  const [activeModel, setActiveModel] = useState('');
  const [uploadLimits, setUploadLimits] = useState({ maxUploadMb: 100, accountMaxUploadMb: 100, isGuest: false });
  const [collections, setCollections] = useState<CollectionItem[]>([]);
  const [activeProjectId, setActiveProjectId] = useState<string | null>(null);
  const [paletteOpen, setPaletteOpen] = useState(false);
  const [selectedDocIds, setSelectedDocIds] = useState<string[]>([]);
  const [viewerDocId, setViewerDocId] = useState<string | null>(null);
  const [page, setPage] = useState(1);
  const [highlight, setHighlight] = useState<ViewerHighlight | null>(null);
  const [heat, setHeat] = useState<Record<string, number>>({});
  const [streaming, setStreaming] = useState(false);
  const [statusLine, setStatusLine] = useState('');
  const [answer, setAnswer] = useState('');
  const [headline, setHeadline] = useState('');
  const [citations, setCitations] = useState<Citation[]>([]);
  const [claims, setClaims] = useState<ClaimItem[]>([]);
  const [components, setComponents] = useState<QuestionComponentItem[]>([]);
  const [answerStatus, setAnswerStatus] = useState<AnswerStatus | null>(null);
  const [fullyGrounded, setFullyGrounded] = useState<boolean | null>(null);
  const [contradictions, setContradictions] = useState<ContradictionNote[]>([]);
  const [inspectedIdx, setInspectedIdx] = useState<number | null>(null);
  const [grounding, setGrounding] = useState<any>(null);
  const [usage, setUsage] = useState<any>(null);
  const [account, setAccount] = useState<{ email: string | null; isGuest: boolean; verified: boolean }>({
    email: null,
    isGuest: true,
    verified: false,
  });
  const [resetToken, setResetToken] = useState<string | null>(() =>
    typeof window === 'undefined'
      ? null
      : new URLSearchParams(window.location.search).get('reset')
  );
  const [verifyNotice, setVerifyNotice] = useState('');
  const [pinnedQuestion, setPinnedQuestion] = useState('');
  const [askError, setAskError] = useState('');
  const [conversationId, setConversationId] = useState<string | null>(null);
  const [history, setHistory] = useState<Array<{ role: string; content: string }>>([]);
  const [compareSplit, setCompareSplit] = useState<CompareSplitState | null>(null);

  const ctrl = useRef<AbortController | null>(null);
  const askTimer = useRef<number | null>(null);
  const prevActiveId = useRef<string | null>(null);
  const pendingContextRef = useRef<string[] | null>(null);
  const pendingProjectRef = useRef<string | null>(null);
  const autoAddedDocsRef = useRef<Set<string>>(new Set());
  const docsRef = useRef<Doc[]>([]);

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

  useEffect(() => {
    if (resetToken) setAuthOpen(true);
  }, [resetToken]);

  // A verification link lands as /?verify=<token>: confirm it, then show the account panel.
  useEffect(() => {
    if (typeof window === 'undefined') return;
    const url = new URL(window.location.href);
    const token = url.searchParams.get('verify');
    if (!token) return;
    const clear = () => {
      url.searchParams.delete('verify');
      window.history.replaceState({}, '', url.toString());
    };
    const access = localStorage.getItem('dm_access');
    fetch('/api/v1/auth/verify', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', ...(access ? { Authorization: `Bearer ${access}` } : {}) },
      body: JSON.stringify({ token }),
    })
      .then(async (res) => {
        const body = await res.json().catch(() => ({}));
        setVerifyNotice(res.ok ? 'EMAIL CONFIRMED · PASSWORD RESET CAN NOW REACH YOU' : (body?.error?.message ?? body?.detail ?? 'COULD NOT VERIFY'));
      })
      .catch(() => setVerifyNotice('COULD NOT VERIFY'))
      .finally(() => {
        clear();
        refreshSessionMeta();
        setAuthOpen(true);
      });
  }, []);

  const clearResetToken = () => {
    setResetToken(null);
    const url = new URL(window.location.href);
    url.searchParams.delete('reset');
    window.history.replaceState({}, '', url.toString());
  };

  const refreshCollections = () => {
    const token = localStorage.getItem('dm_access');
    if (!token) return;
    fetch('/api/v1/collections', { headers: { Authorization: `Bearer ${token}` } })
      .then(async (res) => {
        if (!res.ok) return;
        const data = await res.json() as CollectionItem[];
        if (Array.isArray(data)) setCollections(data);
      })
      .catch(() => {});
  };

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
        const data = await res.json() as {
          max_upload_mb?: number;
          account_max_upload_mb?: number;
          is_guest?: boolean;
          email?: string | null;
          email_verified?: boolean;
        };
        setAccount({
          email: data.email ?? null,
          isGuest: Boolean(data.is_guest),
          verified: Boolean(data.email_verified),
        });
        if (typeof data.max_upload_mb === 'number') {
          setUploadLimits({
            maxUploadMb: data.max_upload_mb,
            accountMaxUploadMb: data.account_max_upload_mb ?? data.max_upload_mb,
            isGuest: Boolean(data.is_guest),
          });
        }
      })
      .catch(() => {});
    refreshCollections();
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
  docsRef.current = docs;

  const primaryDoc = docs.find((d) => d.id === activeId);
  const effectiveViewerId = viewerDocId ?? activeId;
  const viewerDoc = docs.find((d) => d.id === effectiveViewerId);

  const { data: primaryPages = [] } = useQuery<Page[]>({
    queryKey: ['pages', activeId],
    queryFn: () => api(`/documents/${activeId}/pages`),
    enabled: !!activeId,
  });

  const { data: viewerPages = [] } = useQuery<Page[]>({
    queryKey: ['pages', effectiveViewerId],
    queryFn: () => api(`/documents/${effectiveViewerId}/pages`),
    enabled: !!effectiveViewerId && effectiveViewerId !== activeId,
  });

  const currentViewerPages = effectiveViewerId === activeId ? primaryPages : viewerPages;

  const { data: comparePagesA = [] } = useQuery<Page[]>({
    queryKey: ['pages', compareSplit?.docAId],
    queryFn: () => api(`/documents/${compareSplit!.docAId}/pages`),
    enabled: Boolean(tab === 'compare' && compareSplit?.active && compareSplit.docAId),
  });
  const { data: comparePagesB = [] } = useQuery<Page[]>({
    queryKey: ['pages', compareSplit?.docBId],
    queryFn: () => api(`/documents/${compareSplit!.docBId}/pages`),
    enabled: Boolean(tab === 'compare' && compareSplit?.active && compareSplit.docBId),
  });

  useEffect(() => {
    const prev = prevActiveId.current;
    prevActiveId.current = activeId;
    const presetCtx = pendingContextRef.current;
    pendingContextRef.current = null;
    const presetProject = pendingProjectRef.current;
    pendingProjectRef.current = null;
    setActiveProjectId(activeId ? presetProject : null);
    if (presetCtx && presetCtx.length) {
      const next = Array.from(new Set(activeId ? [activeId, ...presetCtx] : presetCtx));
      autoAddedDocsRef.current = new Set(next);
      setSelectedDocIds(next);
    } else {
      autoAddedDocsRef.current = new Set(activeId ? [activeId] : []);
      setSelectedDocIds(activeId ? [activeId] : []);
    }
    setViewerDocId(activeId);
    setConversationId(null);
    setHistory([]);
    setHighlight(null);
    setPage(1);
    setCompareSplit(null);
    if (prev !== null && prev !== activeId) {
      if (askTimer.current) window.clearTimeout(askTimer.current);
      ctrl.current?.abort();
      setStreaming(false);
      setStatusLine('');
      setAnswer('');
      setHeadline('');
      setCitations([]);
      setClaims([]);
      setComponents([]);
      setAnswerStatus(null);
      setFullyGrounded(null);
      setContradictions([]);
      setInspectedIdx(null);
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

  const jumpToCitation = (c: Citation) => {
    if (
      c.document_id &&
      docsRef.current.some((d) => d.id === c.document_id) &&
      c.document_id !== effectiveViewerId
    ) {
      setViewerDocId(c.document_id);
    }
    setPage(c.page_start);
    setHighlight({ page: c.page_start, bboxes: c.bboxes, snippet: c.snippet });
  };

  const handlers: Record<string, (d: any) => void> = {
    status: (d) => setStatusLine(String(d.message ?? d.stage ?? '').toUpperCase()),
    conversation: (d) => setConversationId(d.id),
    heat: (d) => setHeat(d.page_heat),
    token: (d) => setAnswer((a) => a + d.text),
    citations: (d) => {
      const list = (d.citations ?? []) as Citation[];
      setCitations(list);
      setStatusLine('');
      setClaims((d.claims ?? []) as ClaimItem[]);
      setComponents((d.components ?? []) as QuestionComponentItem[]);
      setAnswerStatus((d.answer_status ?? null) as AnswerStatus | null);
      setFullyGrounded(typeof d.fully_grounded === 'boolean' ? d.fully_grounded : null);
      setContradictions((d.contradictions ?? []) as ContradictionNote[]);
      setInspectedIdx(list.length > 0 ? 0 : null);
      setGrounding(d.grounding);
      if (list[0]) {
        const citedId = list[0].document_id;
        if (citedId && docsRef.current.some((docItem) => docItem.id === citedId) && citedId !== effectiveViewerId) {
          setViewerDocId(citedId);
        }
        setHighlight({ page: list[0].page_start, bboxes: list[0].bboxes, snippet: list[0].snippet });
      }
    },
    usage: (d) => { setUsage(d); setHeadline(d.headline ?? ''); },
    error: (d) => { setAskError(d.message ?? 'GENERATION FAILED'); setStreaming(false); },
    done: () => { setStreaming(false); setStatusLine(''); },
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
    setAnswer(''); setHeadline(''); setCitations([]); setClaims([]); setComponents([]); setAnswerStatus(null); setFullyGrounded(null); setContradictions([]); setInspectedIdx(null);
    setGrounding(null); setUsage(null); setHeat({});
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
        const message = String(err?.message ?? '');
        if (message.includes('404')) {
          // A conversation from before a restart no longer exists; drop it so the
          // next question starts a fresh one instead of failing the same way.
          setConversationId(null);
          setAskError('CONVERSATION NO LONGER EXISTS · ASK AGAIN TO START A NEW ONE');
          return;
        }
        setAskError(message || 'REQUEST TIMED OUT · TRY AGAIN');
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
      const loadedCites = lastAssistant.citations ?? [];
      setCitations(loadedCites);
      setClaims((lastAssistant.grounding?.claims ?? []) as ClaimItem[]);
      setComponents((lastAssistant.grounding?.components ?? []) as QuestionComponentItem[]);
      setAnswerStatus((lastAssistant.grounding?.answer_status ?? null) as AnswerStatus | null);
      setFullyGrounded(
        typeof lastAssistant.grounding?.fully_grounded === 'boolean'
          ? lastAssistant.grounding.fully_grounded
          : null,
      );
      setContradictions((lastAssistant.grounding?.contradictions ?? []) as ContradictionNote[]);
      setInspectedIdx(loadedCites.length > 0 ? 0 : null);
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
      a.download = `recto-chat-${conversationId.slice(0, 8)}.${format}`;
      a.click();
      URL.revokeObjectURL(url);
    } catch (err: any) {
      setAskError(err?.message ?? 'EXPORT FAILED');
    }
  };

  const toggleContextDoc = (id: string) => {
    setSelectedDocIds((prev) => {
      if (prev.includes(id)) {
        return prev.length > 1 ? prev.filter((item) => item !== id) : prev;
      }
      return [...prev, id];
    });
  };

  useEffect(() => {
    if (!authReady || !docs.some((d) => !['ready', 'failed'].includes(d.status))) return;
    const timer = window.setInterval(() => { void refetchDocs(); }, 2000);
    return () => window.clearInterval(timer);
  }, [authReady, docs, refetchDocs]);

  const activeProject = collections.find((c) => c.id === activeProjectId) ?? null;

  useEffect(() => {
    if (!activeProject) return;
    const newlyReady = docs
      .filter(
        (d) =>
          d.status === 'ready' &&
          activeProject.document_ids.includes(d.id) &&
          !autoAddedDocsRef.current.has(d.id)
      )
      .map((d) => d.id);
    if (!newlyReady.length) return;
    newlyReady.forEach((id) => autoAddedDocsRef.current.add(id));
    setSelectedDocIds((prev) => {
      const next = Array.from(new Set([...prev, ...newlyReady]));
      return next.length === prev.length ? prev : next;
    });
  }, [activeProject, docs]);

  const openDocument = (docId: string, contextIds?: string[], projectId?: string) => {
    pendingContextRef.current = contextIds ?? null;
    pendingProjectRef.current = projectId ?? null;
    useAppStore.getState().setActiveDocument(docId);
  };

  const switchViewerDoc = (docId: string) => {
    setViewerDocId(docId);
    setPage(1);
    setHighlight(null);
  };

  const handleInspectCompare = (item: CompareItem, report: CompareReport) => {
    const pageA = item.source_a?.page ?? 1;
    const pageB = item.source_b?.page ?? 1;
    setCompareSplit({
      active: true,
      docAId: report.doc_a.id,
      docAName: report.doc_a.name,
      pageA,
      hlA: item.source_a ? { page: pageA, bboxes: item.source_a.bboxes, snippet: item.source_a.quote } : null,
      docBId: report.doc_b.id,
      docBName: report.doc_b.name,
      pageB,
      hlB: item.source_b ? { page: pageB, bboxes: item.source_b.bboxes, snippet: item.source_b.quote } : null,
    });
  };

  const startResize = (e: React.MouseEvent) => {
    e.preventDefault();
    const startX = e.clientX;
    const startW = panelWidth;
    const onMove = (ev: MouseEvent) => {
      const next = Math.min(680, Math.max(360, startW + (startX - ev.clientX)));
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

  const bestMatchPage =
    citations[0] && (!citations[0].document_id || citations[0].document_id === effectiveViewerId)
      ? citations[0].page_start
      : null;

  const projectScopeDocs = activeProject
    ? docs.filter((d) => activeProject.document_ids.includes(d.id))
    : selectedDocIds.length > 1
      ? docs.filter((d) => selectedDocIds.includes(d.id))
      : primaryDoc
        ? [primaryDoc]
        : [];
  const activeOutlineDoc = viewerDoc ?? primaryDoc;
  const isDualCompare = tab === 'compare' && Boolean(compareSplit?.active);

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
          collections={collections}
          onOpen={(id, ctx, projId) => openDocument(id, ctx, projId)}
          onRefresh={() => void refetchDocs()}
          onRefreshCollections={refreshCollections}
          onOpenAuth={() => setAuthOpen(true)}
          onOpenApi={() => setApiOpen(true)}
          onOpenSettings={() => setModelsOpen(true)}
          activeModel={activeModel}
          maxUploadMb={uploadLimits.maxUploadMb}
          accountMaxUploadMb={uploadLimits.accountMaxUploadMb}
          isGuest={uploadLimits.isGuest}
        />
        <ApiDrawer open={apiOpen} onClose={() => setApiOpen(false)} />
        <AuthModal
          open={authOpen}
          session={account}
          initialResetToken={resetToken}
          initialNotice={verifyNotice}
          onResetTokenUsed={clearResetToken}
          onClose={() => { setAuthOpen(false); setVerifyNotice(''); }}
          onAuthChange={() => { refreshSessionMeta(); void refetchDocs(); }}
        />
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
    <div className="h-screen supports-[height:100dvh]:h-[100dvh] bg-canvas text-ink font-sans flex flex-col overflow-hidden">
      <header className="bg-surface border-b border-edge h-12 max-[640px]:h-11 flex items-center gap-2 px-3 md:px-4 justify-between shrink-0">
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
            className="w-8 h-8 max-[640px]:w-10 max-[640px]:h-10 rounded-md border border-edge bg-subtle hover:bg-canvas flex items-center justify-center text-ink shrink-0"
          >
            ←
          </button>
          <div className="w-5 h-5 rounded-md bg-action text-white flex items-center justify-center font-mono text-[10px] font-bold shrink-0">
            D
          </div>
          <span className="font-semibold text-sm tracking-tight whitespace-nowrap max-[640px]:hidden">RECTO</span>
          <span className="text-edge max-[640px]:hidden">/</span>
          <span className="font-mono text-xs text-muted truncate max-[640px]:hidden">
            {viewerDoc?.name ?? primaryDoc?.name ?? 'NO DOCUMENT'} · {viewerDoc?.page_count ?? primaryDoc?.page_count ?? 0} pp
          </span>
        </div>

        <div className="flex items-center gap-1.5 md:gap-2 shrink-0">
          <button
            type="button"
            onClick={() => setTheme(isDark ? 'light' : 'dark')}
            aria-label="Toggle dark mode"
            title={isDark ? 'Switch to light mode' : 'Switch to dark mode'}
            className="w-8 h-8 max-[640px]:w-10 max-[640px]:h-10 rounded-md border border-edge bg-subtle hover:bg-canvas flex items-center justify-center text-muted hover:text-ink"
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
            className="h-8 max-[640px]:h-10 px-2 max-[640px]:px-1.5 rounded-md hover:bg-subtle font-mono text-[11px] max-[640px]:text-[10px] text-muted hover:text-ink"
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
            className="h-8 max-[640px]:h-10 px-2 max-[640px]:px-1.5 rounded-md hover:bg-subtle font-mono text-[11px] max-[640px]:text-[10px] text-muted hover:text-ink"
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
            className="h-8 max-[640px]:h-10 px-2 max-[640px]:px-1.5 rounded-md border border-edge bg-subtle hover:bg-canvas font-mono text-[11px] max-[640px]:text-[10px] text-muted hover:text-ink"
          >
            ⌘K
          </button>
        </div>
      </header>

      <main className="flex-1 flex flex-col lg:flex-row overflow-hidden">
        {(() => {
          const workspaceDocs = activeProject
            ? docs.filter((d) => activeProject.document_ids.includes(d.id))
            : selectedDocIds.length > 1
              ? docs.filter((d) => selectedDocIds.includes(d.id))
              : [];
          const viewerHeat = effectiveViewerId === activeId
            ? heat
            : Object.fromEntries(
                citations
                  .filter((c) => c.document_id === effectiveViewerId)
                  .map((c) => [String(c.page_start), 2])
              );
          return (
            <>
              {isDesktop && sidebarOpen && !isDualCompare && (
                <aside className="w-60 shrink-0 border-r border-edge bg-surface flex flex-col overflow-hidden">
                  {(activeProject || workspaceDocs.length > 1) && (
                    <div className="border-b border-edge bg-subtle/40 p-2.5 space-y-1.5 max-h-56 overflow-y-auto shrink-0">
                      <p className="font-mono text-[9px] uppercase tracking-wider text-muted px-1 truncate">
                        {activeProject ? `PROJECT · ${activeProject.name}` : 'WORKSPACE FILES'} ({workspaceDocs.length})
                      </p>
                      <div className="space-y-1">
                        {workspaceDocs.map((d) => {
                          const isViewing = d.id === effectiveViewerId;
                          const isReady = d.status === 'ready';
                          const included = selectedDocIds.includes(d.id);
                          return (
                            <div
                              key={d.id}
                              className={`rounded-lg border px-2 py-1.5 transition-colors flex items-center justify-between gap-1.5 ${
                                isViewing ? 'border-action bg-action/10' : 'border-edge bg-paper'
                              }`}
                            >
                              <button
                                type="button"
                                disabled={!isReady}
                                onClick={() => isReady && switchViewerDoc(d.id)}
                                title={d.name}
                                className="flex-1 min-w-0 text-left text-[11px] font-medium text-ink truncate enabled:hover:text-action disabled:opacity-60"
                              >
                                {d.name}
                              </button>
                              {!isReady ? (
                                <span className="shrink-0 font-mono text-[9px] uppercase px-1.5 py-0.5 rounded bg-warn-bg text-warn-ink border border-warn-edge">
                                  {d.status}
                                </span>
                              ) : selectedDocIds.length > 1 || d.id !== activeId ? (
                                <button
                                  type="button"
                                  onClick={() => toggleContextDoc(d.id)}
                                  className={`shrink-0 rounded px-1.5 py-0.5 font-mono text-[9px] border ${
                                    included
                                      ? 'bg-action text-white border-action'
                                      : 'bg-subtle text-muted border-edge hover:text-ink'
                                  }`}
                                >
                                  {included ? 'IN CHAT' : '+ ADD'}
                                </button>
                              ) : null}
                            </div>
                          );
                        })}
                      </div>
                    </div>
                  )}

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
                    <PageMap
                      layout="rail"
                      pageCount={viewerDoc?.page_count ?? 0}
                      heat={viewerHeat}
                      currentPage={page}
                      onSelect={setPage}
                    />
                  ) : (
                    <div className="flex-1 overflow-y-auto p-2.5 space-y-3">
                      {collections.length > 0 && (
                        <div className="space-y-1.5">
                          <p className="font-mono text-[9px] uppercase tracking-wider text-muted px-1">
                            PROJECTS
                          </p>
                          {collections.map((col) => (
                            <button
                              key={col.id}
                              type="button"
                              onClick={() => {
                                setActiveProjectId(col.id);
                                const readyCol = docs
                                  .filter((d) => d.status === 'ready' && col.document_ids.includes(d.id))
                                  .map((d) => d.id);
                                if (readyCol.length) {
                                  autoAddedDocsRef.current = new Set(readyCol);
                                  setSelectedDocIds(readyCol);
                                  if (!effectiveViewerId || !readyCol.includes(effectiveViewerId)) {
                                    switchViewerDoc(readyCol[0]);
                                  }
                                }
                              }}
                              className={`w-full text-left rounded-lg border px-2.5 py-1.5 text-[11px] font-mono flex items-center justify-between transition-colors ${
                                activeProjectId === col.id
                                  ? 'border-action bg-action/10 text-ink'
                                  : 'border-edge bg-subtle text-ink hover:border-action'
                              }`}
                            >
                              <span className="truncate">{col.name}</span>
                              <span className="text-muted shrink-0 ml-1">{col.document_count}</span>
                            </button>
                          ))}
                        </div>
                      )}

                      {(() => {
                        const filedIds = new Set(collections.flatMap((c) => c.document_ids));
                        const looseDocs = docs.filter((d) => !filedIds.has(d.id));
                        return (
                          <div className="space-y-1.5">
                            <p className="font-mono text-[9px] uppercase tracking-wider text-muted px-1">
                              {collections.length > 0 ? 'UNFILED DOCUMENTS' : 'DOCUMENTS'}
                            </p>
                            {looseDocs.length === 0 && collections.length > 0 && (
                              <p className="font-mono text-[10px] text-muted px-1 py-1">
                                All documents are inside folders above.
                              </p>
                            )}
                            {looseDocs.map((d) => {
                              const isViewing = d.id === effectiveViewerId;
                              const isReady = d.status === 'ready';
                              const included = selectedDocIds.includes(d.id);
                              return (
                                <div
                                  key={d.id}
                                  className={`rounded-lg border p-2 transition-colors ${
                                    isViewing ? 'border-action bg-action/5' : 'border-edge bg-paper'
                                  }`}
                                >
                                  <button
                                    type="button"
                                    disabled={!isReady}
                                    onClick={() => isReady && switchViewerDoc(d.id)}
                                    className="w-full text-left text-xs font-medium text-ink truncate enabled:hover:text-action disabled:opacity-60"
                                  >
                                    {d.name}
                                  </button>
                                  <div className="flex items-center justify-between mt-1.5">
                                    <span className="font-mono text-[10px] text-muted">
                                      {isReady ? `${d.page_count ?? '—'} pp` : d.status.toUpperCase()}
                                    </span>
                                    {isReady && (selectedDocIds.length > 1 || d.id !== activeId) && (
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
                              + Upload / Manage Projects
                            </button>
                          </div>
                        );
                      })()}
                    </div>
                  )}
                </aside>
              )}

              {/* Mobile / tablet horizontal Page Map fallback */}
              {!isDesktop && !isDualCompare && (
                <div className="px-4 pt-3 border-b border-edge bg-surface shrink-0 space-y-2">
                  {workspaceDocs.length > 1 && (
                    <div className="flex gap-1.5 overflow-x-auto pb-1">
                      {workspaceDocs.map((d) => (
                        <button
                          key={d.id}
                          type="button"
                          disabled={d.status !== 'ready'}
                          onClick={() => d.status === 'ready' && switchViewerDoc(d.id)}
                          className={`shrink-0 rounded-md border px-2.5 py-1 font-mono text-[10px] ${
                            d.id === effectiveViewerId
                              ? 'border-action bg-action text-white'
                              : 'border-edge bg-subtle text-ink disabled:opacity-50'
                          }`}
                        >
                          {d.name}
                        </button>
                      ))}
                    </div>
                  )}
                  <PageMap
                    pageCount={viewerDoc?.page_count ?? 0}
                    heat={viewerHeat}
                    currentPage={page}
                    onSelect={setPage}
                  />
                </div>
              )}
            </>
          );
        })()}

        <div className="flex-1 min-w-0 flex flex-col overflow-hidden">
          {isDualCompare && compareSplit ? (
            <div className="flex-1 flex flex-col overflow-hidden">
              <div className="px-4 py-2 border-b border-edge bg-subtle flex items-center justify-between gap-2 shrink-0">
                <span className="font-mono text-[11px] font-semibold text-ink truncate">
                  SIDE-BY-SIDE · {compareSplit.docAName} vs {compareSplit.docBName}
                </span>
                <button
                  type="button"
                  onClick={() => setCompareSplit((prev) => (prev ? { ...prev, active: false } : null))}
                  className="rounded-md border border-edge bg-surface px-2.5 py-1 font-mono text-[10px] text-ink hover:border-action"
                >
                  SINGLE VIEWER
                </button>
              </div>
              <div className="flex-1 grid grid-cols-1 xl:grid-cols-2 divide-y xl:divide-y-0 xl:divide-x divide-edge overflow-hidden">
                <div className="flex flex-col overflow-hidden">
                  <div className="px-3 py-1.5 bg-surface border-b border-edge font-mono text-[10px] font-semibold text-muted truncate">
                    DOCUMENT A · {compareSplit.docAName}
                  </div>
                  <div className="flex-1 overflow-hidden">
                    <Viewer
                      documentId={compareSplit.docAId}
                      mimeType={docs.find((d) => d.id === compareSplit.docAId)?.mime_type}
                      pages={comparePagesA}
                      current={compareSplit.pageA}
                      onNavigate={(nextPage) =>
                        setCompareSplit((prev) => (prev ? { ...prev, pageA: nextPage } : null))
                      }
                      highlight={compareSplit.hlA}
                    />
                  </div>
                </div>
                <div className="flex flex-col overflow-hidden">
                  <div className="px-3 py-1.5 bg-surface border-b border-edge font-mono text-[10px] font-semibold text-muted truncate">
                    DOCUMENT B · {compareSplit.docBName}
                  </div>
                  <div className="flex-1 overflow-hidden">
                    <Viewer
                      documentId={compareSplit.docBId}
                      mimeType={docs.find((d) => d.id === compareSplit.docBId)?.mime_type}
                      pages={comparePagesB}
                      current={compareSplit.pageB}
                      onNavigate={(nextPage) =>
                        setCompareSplit((prev) => (prev ? { ...prev, pageB: nextPage } : null))
                      }
                      highlight={compareSplit.hlB}
                    />
                  </div>
                </div>
              </div>
            </div>
          ) : (
            <>
              {effectiveViewerId !== activeId && (
                <div className="px-4 py-1.5 bg-action/10 border-b border-action/20 flex items-center justify-between gap-2 shrink-0">
                  <span className="font-mono text-[11px] text-action font-medium truncate">
                    Viewing cited source: {viewerDoc?.name ?? effectiveViewerId}
                  </span>
                  <button
                    type="button"
                    onClick={() => { setViewerDocId(activeId); setPage(1); setHighlight(null); }}
                    className="rounded border border-action/30 bg-surface px-2 py-0.5 font-mono text-[10px] text-action hover:bg-action hover:text-white"
                  >
                    Back to {primaryDoc?.name ?? 'primary'}
                  </button>
                </div>
              )}
              <Viewer
                documentId={effectiveViewerId}
                mimeType={viewerDoc?.mime_type}
                pages={currentViewerPages}
                current={page}
                onNavigate={setPage}
                highlight={highlight}
                bestMatchPage={bestMatchPage}
              />
            </>
          )}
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
          className="bg-surface border-l border-edge overflow-hidden flex flex-col shrink-0 max-[1024px]:!w-full max-[1024px]:h-[46vh] max-[1024px]:supports-[height:100dvh]:h-[46dvh] max-[640px]:h-[56vh] max-[640px]:supports-[height:100dvh]:h-[56dvh] max-[1024px]:border-l-0 max-[1024px]:border-t max-[1024px]:pb-[env(safe-area-inset-bottom)]"
        >
          <div className="p-1.5 m-3 mb-0 rounded-lg bg-subtle border border-edge flex gap-1 shrink-0 overflow-x-auto max-[1024px]:gap-0.5 max-[640px]:grid max-[640px]:grid-cols-3 max-[640px]:gap-1">
            {(['ask', 'compare', 'evidence', 'summary', 'outline', 'extract'] as const).map((t) => (
              <button
                key={t}
                type="button"
                onClick={() => setTab(t)}
                className={`flex-1 px-2.5 py-2 rounded-md font-mono text-[11px] uppercase tracking-wider min-h-[36px] transition-colors whitespace-nowrap shrink-0 max-[1024px]:px-1.5 max-[1024px]:text-[10px] max-[1024px]:tracking-normal max-[640px]:w-full max-[640px]:min-h-[44px] ${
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
              onCite={jumpToCitation}
              onInspectCitation={(idx) => {
                setInspectedIdx(idx);
                if (citations[idx]) jumpToCitation(citations[idx]);
                setTab('evidence');
              }}
              onExport={(fmt) => void exportCurrentChat(fmt)}
              canExport={Boolean(conversationId)}
              contextDocs={(activeProject ? projectScopeDocs : docs).filter((d) => d.status === 'ready').map((d) => ({ id: d.id, name: d.name }))}
              selectedDocIds={selectedDocIds}
              onToggleDoc={toggleContextDoc}
              currentPage={page}
              currentDocId={effectiveViewerId}
              streaming={streaming}
              answer={answer}
              headline={headline}
              citations={citations}
              claims={claims}
              components={components}
              answerStatus={answerStatus}
              fullyGrounded={fullyGrounded}
              contradictions={contradictions}
              grounding={grounding}
              usage={usage}
              statusLine={statusLine}
              pinnedQuestion={pinnedQuestion}
              error={askError}
              history={history}
            />
          </div>
          <div className={`flex-1 overflow-hidden ${tab === 'compare' ? '' : 'hidden'}`}>
            <Compare
              docs={docs}
              activeDocumentId={activeId}
              preferredDocIds={projectScopeDocs.map((d) => d.id)}
              projectTitle={activeProject?.name ?? null}
              sideBySideActive={Boolean(compareSplit?.active)}
              onToggleSideBySide={(enabled) =>
                setCompareSplit((prev) => (prev ? { ...prev, active: enabled } : null))
              }
              onInspectComparison={handleInspectCompare}
            />
          </div>
          <div className={`flex-1 overflow-hidden ${tab === 'evidence' ? '' : 'hidden'}`}>
            <EvidenceInspector
              citations={citations}
              claims={claims}
              components={components}
              answerStatus={answerStatus}
              fullyGrounded={fullyGrounded}
              grounding={grounding}
              selectedIndex={inspectedIdx}
              onSelectIndex={(idx) => {
                setInspectedIdx(idx);
                if (citations[idx]) jumpToCitation(citations[idx]);
              }}
              onJumpToCitation={jumpToCitation}
            />
          </div>
          <div className={`flex-1 overflow-hidden ${tab === 'summary' ? '' : 'hidden'}`}>
            <Summary
              documentId={activeId}
              selectedDocIds={selectedDocIds}
              docs={docs}
              projectTitle={activeProject?.name ?? null}
              onJumpPage={(p) => setPage(p)}
              onJumpSource={(p, docId) => {
                if (docId && docId !== effectiveViewerId) {
                  switchViewerDoc(docId);
                }
                setPage(p);
              }}
            />
          </div>
          <div className={`flex-1 overflow-hidden ${tab === 'extract' ? '' : 'hidden'}`}>
            <Extract
              documentId={activeId}
              documentName={primaryDoc?.name}
              onJumpPage={(p) => setPage(p)}
              onHighlightSnippet={(hl) => {
                if (effectiveViewerId) setViewerDocId(effectiveViewerId);
                setPage(hl.page);
                setHighlight(hl);
              }}
            />
          </div>
          <div className={`flex-1 overflow-hidden ${tab === 'outline' ? '' : 'hidden'}`}>
            <Outline
              documentName={activeOutlineDoc?.name}
              pageCount={activeOutlineDoc?.page_count ?? 0}
              chunkCount={activeOutlineDoc?.chunk_count ?? 0}
              pages={currentViewerPages}
              workspaceDocs={projectScopeDocs}
              activeDocId={effectiveViewerId}
              projectTitle={activeProject?.name ?? null}
              onSelectDoc={(docId) => switchViewerDoc(docId)}
              onJumpToDocPage={(docId, p) => {
                if (docId && docId !== effectiveViewerId) {
                  switchViewerDoc(docId);
                }
                setPage(p);
              }}
              onJumpPage={(p) => setPage(p)}
              onHighlightSnippet={(hl) => {
                if (effectiveViewerId) setViewerDocId(effectiveViewerId);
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
      <AuthModal
        open={authOpen}
        session={account}
        initialResetToken={resetToken}
        initialNotice={verifyNotice}
        onResetTokenUsed={clearResetToken}
        onClose={() => { setAuthOpen(false); setVerifyNotice(''); }}
        onAuthChange={() => { refreshSessionMeta(); void refetchDocs(); }}
      />
      <ModelsModal open={modelsOpen}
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
          { label: 'New conversation', run: () => { setTab('ask'); setConversationId(null); setHistory([]); setAnswer(''); setHeadline(''); setCitations([]); setClaims([]); setComponents([]); setAnswerStatus(null); setFullyGrounded(null); setContradictions([]); } },
          { label: 'Compare two documents', run: () => setTab('compare') },
          { label: 'Inspect evidence & claims', run: () => setTab('evidence') },
          { label: 'Toggle dark / light mode', run: () => setTheme(isDark ? 'light' : 'dark') },
          { label: 'Open settings (Theme, API key & Models)', run: () => setModelsOpen(true) },
          { label: 'Open history', run: () => setHistoryOpen(true) },
          ...(conversationId ? [
            { label: 'Export chat (.pdf)', run: () => void exportCurrentChat('pdf') },
            { label: 'Export chat (.md)', run: () => void exportCurrentChat('md') },
          ] : []),
          { label: 'Summarize document', run: () => setTab('summary') },
          { label: 'Open document outline', run: () => setTab('outline') },
          { label: 'Extract invoice / contract fields', run: () => setTab('extract') },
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
