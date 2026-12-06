import '@testing-library/jest-dom/vitest';
import { cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import PageMap from '../pagemap/PageMap';
import Ask from '../ask/Ask';
import EvidenceInspector from '../evidence/EvidenceInspector';
import Compare from '../compare/Compare';
import Summary from '../summary/Summary';
import Outline from '../outline/Outline';
import Library from '../library/Library';
import ApiDrawer from '../api-drawer/ApiDrawer';
import ModelsModal from '../models/ModelsModal';

const memoryStorage = (() => {
  const store = new Map<string, string>();
  return {
    getItem: (k: string) => store.get(k) ?? null,
    setItem: (k: string, v: string) => { store.set(k, String(v)); },
    removeItem: (k: string) => { store.delete(k); },
    clear: () => { store.clear(); },
  };
})();

beforeEach(() => {
  if (typeof globalThis.localStorage?.getItem !== 'function') {
    Object.defineProperty(globalThis, 'localStorage', {
      value: memoryStorage,
      configurable: true,
    });
  }
});

afterEach(() => {
  cleanup();
  vi.restoreAllMocks();
  document.documentElement.classList.remove('dark');
  delete document.documentElement.dataset.theme;
  if (typeof globalThis.localStorage?.clear === 'function') {
    localStorage.clear();
  }
});

describe('PageMap', () => {
  it('renders idle, warm, hit, and active states and supports arrow key navigation', () => {
    const onSelect = vi.fn();
    render(<PageMap pageCount={4} heat={{ '2': 1, '3': 2 }} currentPage={2} onSelect={onSelect} />);

    const p1 = screen.getByRole('button', { name: 'Page 1' });
    const p2 = screen.getByRole('button', { name: 'Page 2' });
    const p3 = screen.getByRole('button', { name: 'Page 3' });

    expect(p1).toHaveClass('bg-paper');
    expect(p2).toHaveClass('bg-evidence-warm', 'outline-action');
    expect(p2).toHaveAttribute('aria-current', 'true');
    expect(p3).toHaveClass('bg-evidence');

    fireEvent.keyDown(p2, { key: 'ArrowRight' });
    expect(onSelect).toHaveBeenCalledWith(3);

    fireEvent.keyDown(p2, { key: 'ArrowLeft' });
    expect(onSelect).toHaveBeenCalledWith(1);
  });
});

describe('Ask', () => {
  it('renders headline, Markdown inline citations, grounding, export buttons, and abstain box', () => {
    const onCite = vi.fn();
    const onExport = vi.fn();
    const { rerender } = render(
      <Ask
        onSubmit={vi.fn()}
        onCite={onCite}
        onExport={onExport}
        canExport
        currentPage={6}
        streaming={false}
        headline="30 DAYS"
        answer={'**Notice Term**\n\n- The notice period is **30 days** [2].'}
        citations={[{ n: 2, page_start: 6, snippet: 'Termination notice period: 30 days.' }]}
        grounding={{ supported: 1, total: 1 }}
        usage={{ tokens: 42, cost_usd: 0.0002, latency_ms: 150, model: 'glm-5.3-flash' }}
      />
    );

    expect(screen.getByRole('heading', { name: '30 DAYS' })).toBeInTheDocument();
    expect(screen.getByText('Notice Term')).toBeInTheDocument();
    expect(screen.getByText('30 days')).toBeInTheDocument();
    expect(screen.getByText('GROUNDED 1/1 CLAIMS')).toBeInTheDocument();

    // Inline pill inside Markdown
    fireEvent.click(screen.getByRole('button', { name: '[2]' }));
    expect(onCite).toHaveBeenCalledWith(expect.objectContaining({ n: 2, page_start: 6 }));

    // Chip button below answer
    const chip = screen.getByRole('button', { name: '[2] P.6' });
    expect(chip).toHaveClass('bg-evidence');
    fireEvent.click(chip);
    expect(onCite).toHaveBeenCalledTimes(2);

    fireEvent.click(screen.getByRole('button', { name: 'EXPORT PDF' }));
    expect(onExport).toHaveBeenCalledWith('pdf');

    rerender(
      <Ask
        onSubmit={vi.fn()}
        streaming={false}
        headline=""
        answer="NOT FOUND IN THIS DOCUMENT"
        citations={[]}
        grounding={null}
        usage={null}
      />
    );
    expect(screen.getByText('NOT FOUND IN THIS DOCUMENT')).toBeInTheDocument();
  });
});

describe('Summary & Outline', () => {
  it('renders Summary empty state and Outline headings + extracted facts', () => {
    const onJumpPage = vi.fn();
    const onAskPrompt = vi.fn();
    const onHighlightSnippet = vi.fn();

    render(<Summary documentId="doc-1" />);
    expect(screen.getByText('NO SUMMARY YET')).toBeInTheDocument();

    render(
      <Outline
        documentName="audit.pdf"
        pageCount={2}
        chunkCount={4}
        pages={[
          { page_no: 1, text: '# Verification Report\nDate: 2026-12-04\nFile report.txt failed at 50%.', is_scanned: true },
          { page_no: 2, text: '## Conclusion\nAll other checksums matched.' },
        ]}
        onJumpPage={onJumpPage}
        onAskPrompt={onAskPrompt}
        onHighlightSnippet={onHighlightSnippet}
      />
    );

    expect(screen.getByText('Verification Report')).toBeInTheDocument();
    expect(screen.getByText('2026-12-04')).toBeInTheDocument();
    expect(screen.getByText('report.txt')).toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: 'Ask about Verification Report' }));
    expect(onAskPrompt).toHaveBeenCalledWith('Explain what the "Verification Report" section says.');
  });
});

describe('Library, ApiDrawer & Settings', () => {
  it('shows active OCR progress banner, error detail, Retry button, and Settings button', () => {
    const onOpenSettings = vi.fn();
    render(
      <Library
        docs={[
          { id: 'd1', name: 'slides.pptx', status: 'ocr', page_count: 6, chunk_count: 0 },
          {
            id: 'd2',
            name: 'broken.doc',
            status: 'failed',
            error: 'Encrypted PDFs are not supported',
            page_count: 1,
            chunk_count: 0,
          },
        ]}
        onOpen={vi.fn()}
        onRefresh={vi.fn()}
        onOpenSettings={onOpenSettings}
        activeModel="glm-5.3-flash"
      />
    );
    expect(screen.getByText(/OCR IN PROGRESS/i)).toBeInTheDocument();
    expect(screen.getByText(/Encrypted PDFs are not supported/)).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Retry broken.doc' })).toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: 'SETTINGS · glm-5.3-flash' }));
    expect(onOpenSettings).toHaveBeenCalledTimes(1);
  });

  it('shows live guest/account upload limits and rejects oversized files before upload', () => {
    const fetchSpy = vi.spyOn(globalThis, 'fetch');
    render(
      <Library
        docs={[]}
        onOpen={vi.fn()}
        onRefresh={vi.fn()}
        maxUploadMb={50}
        accountMaxUploadMb={100}
        isGuest
      />
    );
    expect(screen.getByText(/up to 50 MB \(100 MB signed in\)/)).toBeInTheDocument();
    const bigFile = new File(['x'], 'large-report.pdf', { type: 'application/pdf' });
    Object.defineProperty(bigFile, 'size', { value: 60 * 1024 * 1024 });
    fireEvent.drop(screen.getByLabelText('Upload documents'), {
      dataTransfer: { files: [bigFile] },
    });
    expect(
      screen.getByText(/large-report\.pdf \(60\.0 MB\) exceeds the 50 MB limit\. Sign in via ACCOUNT for up to 100 MB\./)
    ).toBeInTheDocument();
    expect(fetchSpy).not.toHaveBeenCalled();
  });

  it('renders upload, chat, summarize, and PDF export curl snippets in ApiDrawer', async () => {
    vi.spyOn(globalThis, 'fetch').mockResolvedValue(
      new Response(JSON.stringify([{ id: 'k1', name: 'cli', prefix: 'dm_abc12', last_used_at: null }]), {
        status: 200,
        headers: { 'Content-Type': 'application/json' },
      })
    );
    render(<ApiDrawer open onClose={vi.fn()} />);
    expect(await screen.findByText('cli')).toBeInTheDocument();
    expect(screen.getByText('UPLOAD')).toBeInTheDocument();
    expect(screen.getByText('CHAT (SSE)')).toBeInTheDocument();
    expect(screen.getByText('SUMMARIZE')).toBeInTheDocument();
    expect(screen.getByText('EXPORT CHAT PDF')).toBeInTheDocument();
  });

  it('switches dark mode, updates API key field, and discovers provider models in Settings', async () => {
    const fetchMock = vi.spyOn(globalThis, 'fetch')
      .mockResolvedValueOnce(
        new Response(JSON.stringify({
          provider: 'opencode-go',
          chat_model: 'glm-5.3-flash',
          fast_model: 'glm-5.3-flash',
          vision_model: 'glm-5.3-flash',
          is_custom: false,
          has_custom_key: false,
          key_hint: null,
          providers: [
            { id: 'opencode-go', label: 'OpenCode Go', requires_key: true, env_configured: true },
            { id: 'openai', label: 'OpenAI', requires_key: true, env_configured: false },
          ],
        }), { status: 200, headers: { 'Content-Type': 'application/json' } })
      )
      .mockResolvedValueOnce(
        new Response(JSON.stringify({
          provider: 'opencode-go',
          models: ['glm-5.3-flash', 'claude-haiku-5-5'],
        }), { status: 200, headers: { 'Content-Type': 'application/json' } })
      );

    render(<ModelsModal open onClose={vi.fn()} />);
    await screen.findByText(/OpenCode Go/);

    // Dark mode toggle in Settings
    fireEvent.click(screen.getByRole('button', { name: /Dark/i }));
    expect(document.documentElement.classList.contains('dark')).toBe(true);
    expect(localStorage.getItem('dm_theme')).toBe('dark');

    // Change API key + Fetch models
    const keyInput = screen.getByLabelText(/API KEY/i);
    fireEvent.change(keyInput, { target: { value: 'sk-new-key-123' } });
    expect(keyInput).toHaveValue('sk-new-key-123');

    expect(screen.getByLabelText('CHAT MODEL')).toHaveValue('glm-5.3-flash');
    fireEvent.click(screen.getByRole('button', { name: 'FETCH MODELS' }));
    expect(await screen.findByText('AVAILABLE MODELS (2)')).toBeInTheDocument();
    expect(fetchMock).toHaveBeenCalledTimes(2);
  });
});

describe('EvidenceInspector, Compare & Collections', () => {
  it('renders EvidenceInspector verified excerpt, surrounding context, and claim verification', () => {
    const onJump = vi.fn();
    render(
      <EvidenceInspector
        citations={[
          {
            n: 1,
            document_id: 'd1',
            document_name: 'contract.pdf',
            page_start: 4,
            snippet: 'Renewal notice is 30 days prior to expiration.',
            context_before: 'Section 8 covers term.',
            context_after: 'Late notices automatically renew.',
            verified: true,
          },
        ]}
        claims={[
          { text: 'Notice requires 30 days [1].', supported: true, markers: [1] },
          { text: 'No penalty applies.', supported: false, markers: [] },
        ]}
        grounding={{ supported: 1, total: 2 }}
        selectedIndex={0}
        onSelectIndex={vi.fn()}
        onJumpToCitation={onJump}
      />
    );

    expect(screen.getByText('VERIFIED SOURCE')).toBeInTheDocument();
    expect(screen.getByText(/Section 8 covers term/)).toBeInTheDocument();
    expect(screen.getByText(/Late notices automatically renew/)).toBeInTheDocument();
    expect(screen.getByText('NO SOURCE')).toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: /JUMP & HIGHLIGHT IN VIEWER \(P\.4\)/i }));
    expect(onJump).toHaveBeenCalledWith(expect.objectContaining({ page_start: 4 }));
  });

  it('runs cross-document Compare and renders contradictions with side-by-side action', async () => {
    const onInspect = vi.fn();
    vi.spyOn(globalThis, 'fetch').mockResolvedValueOnce(
      new Response(JSON.stringify({
        doc_a: { id: 'a', name: 'v1.pdf', page_count: 2 },
        doc_b: { id: 'b', name: 'v2.pdf', page_count: 2 },
        topic: 'Notice',
        summary: 'Found 1 contradiction on notice periods.',
        counts: { contradiction: 1, aligned: 0, unique_a: 0, unique_b: 0 },
        comparisons: [
          {
            topic: 'Termination Notice',
            status: 'contradiction',
            explanation: 'v1 specifies 30 days whereas v2 requires 60 days.',
            source_a: { document_id: 'a', document_name: 'v1.pdf', page: 1, quote: '30 days written notice', verified: true },
            source_b: { document_id: 'b', document_name: 'v2.pdf', page: 2, quote: '60 days written notice', verified: true },
          },
        ],
      }), { status: 200, headers: { 'Content-Type': 'application/json' } })
    );

    render(
      <Compare
        docs={[
          { id: 'a', name: 'v1.pdf', status: 'ready', page_count: 2 },
          { id: 'b', name: 'v2.pdf', status: 'ready', page_count: 2 },
        ]}
        activeDocumentId="a"
        sideBySideActive={false}
        onToggleSideBySide={vi.fn()}
        onInspectComparison={onInspect}
      />
    );

    fireEvent.click(screen.getByRole('button', { name: 'COMPARE DOCUMENTS' }));
    expect(await screen.findByText('CONTRADICTION')).toBeInTheDocument();
    expect(screen.getByText('30 days written notice')).toBeInTheDocument();
    expect(screen.getByText('60 days written notice')).toBeInTheDocument();
    expect(onInspect).toHaveBeenCalledTimes(1);
  });

  it('filters documents by Project folder and opens project workspace', () => {
    const onOpen = vi.fn();
    render(
      <Library
        docs={[
          { id: 'd1', name: 'audit-a.pdf', status: 'ready', page_count: 3, chunk_count: 4 },
          { id: 'd2', name: 'other.pdf', status: 'ready', page_count: 2, chunk_count: 2 },
        ]}
        collections={[
          { id: 'c1', name: 'Audit Pack', description: 'Vendor audits', document_ids: ['d1'], document_count: 1, created_at: '2026-12-04T00:00:00Z' },
        ]}
        onOpen={onOpen}
        onRefresh={vi.fn()}
      />
    );

    // Files inside a folder must stay hidden outside the folder at root Library view
    expect(screen.queryByText('audit-a.pdf')).not.toBeInTheDocument();
    expect(screen.getByText('other.pdf')).toBeInTheDocument();

    fireEvent.click(screen.getByRole('button', { name: 'Audit Pack (1)' }));
    expect(screen.getByText('audit-a.pdf')).toBeInTheDocument();
    expect(screen.queryByText('other.pdf')).not.toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: 'OPEN PROJECT WORKSPACE' }));
    expect(onOpen).toHaveBeenCalledWith('d1', ['d1'], 'c1');
  });

  it('creates a new Project folder and uploads a file straight into an open Project', async () => {
    const fetchMock = vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
      const url = typeof input === 'string' ? input : input.toString();
      if (url.endsWith('/api/v1/collections')) {
        return new Response(
          JSON.stringify({ id: 'proj-new', name: 'New Folder', description: 'Unit 2 slides', document_ids: [], document_count: 0, created_at: '2026-12-04T00:00:00Z' }),
          { status: 200, headers: { 'Content-Type': 'application/json' } }
        );
      }
      if (url.endsWith('/api/v1/documents')) {
        return new Response(
          JSON.stringify([{ id: 'doc-uploaded', name: 'Unit-2.ppt', status: 'uploaded' }]),
          { status: 200, headers: { 'Content-Type': 'application/json' } }
        );
      }
      if (url.endsWith('/api/v1/collections/proj-1/documents')) {
        return new Response(
          JSON.stringify({ id: 'proj-1', name: 'HB Lectures', description: null, document_ids: ['doc-uploaded'], document_count: 1, created_at: '2026-12-04T00:00:00Z' }),
          { status: 200, headers: { 'Content-Type': 'application/json' } }
        );
      }
      return new Response('{}', { status: 200 });
    });

    const onRefresh = vi.fn();
    const onRefreshCollections = vi.fn();
    const initialCols = [
      { id: 'proj-1', name: 'HB Lectures', description: null, document_ids: [], document_count: 0, created_at: '2026-12-04T00:00:00Z' },
    ];
    const { rerender } = render(
      <Library
        docs={[]}
        collections={initialCols}
        onOpen={vi.fn()}
        onRefresh={onRefresh}
        onRefreshCollections={onRefreshCollections}
      />
    );

    // Open project folder and upload a file directly into it
    fireEvent.click(screen.getByRole('button', { name: 'HB Lectures (0)' }));
    const fileInput = screen.getByLabelText('Choose files to upload');
    const file = new File(['hello'], 'Unit-2.ppt', { type: 'application/vnd.ms-powerpoint' });
    fireEvent.change(fileInput, { target: { files: [file] } });

    await waitFor(() => {
      expect(fetchMock).toHaveBeenCalledWith(
        '/api/v1/collections/proj-1/documents',
        expect.objectContaining({ method: 'POST' })
      );
      expect(onRefreshCollections).toHaveBeenCalled();
    });

    // Create a brand new project folder and verify App refreshes into it
    fireEvent.click(screen.getByRole('button', { name: /\+ NEW PROJECT/i }));
    fireEvent.change(screen.getByLabelText('Project name'), { target: { value: 'New Folder' } });
    fireEvent.click(screen.getByRole('button', { name: 'CREATE PROJECT' }));
    await waitFor(() => {
      expect(fetchMock).toHaveBeenCalledWith(
        '/api/v1/collections',
        expect.objectContaining({ method: 'POST' })
      );
    });
    rerender(
      <Library
        docs={[]}
        collections={[
          ...initialCols,
          { id: 'proj-new', name: 'New Folder', description: 'Unit 2 slides', document_ids: [], document_count: 0, created_at: '2026-12-04T00:00:00Z' },
        ]}
        onOpen={vi.fn()}
        onRefresh={onRefresh}
        onRefreshCollections={onRefreshCollections}
      />
    );
    expect(await screen.findByRole('heading', { name: 'New Folder' })).toBeInTheDocument();
    fetchMock.mockRestore();
  });

  it('supports multi-file Summary, Outline file switcher, and Project-scoped Compare defaults', async () => {
    const fetchMock = vi.spyOn(globalThis, 'fetch').mockResolvedValueOnce(
      new Response(JSON.stringify({
        document_ids: ['d1', 'd2'],
        title: 'CHECK',
        model: 'glm-5.3-flash',
        prompt_version: 'v1',
        result: {
          tldr: 'Synthesized invoice and certificate together.',
          key_points: [
            { text: '[invoice.pdf] Invoice total due $450.', pages: [1] },
            { text: '[cert.pdf] Issued to Ujjawal Jain.', pages: [1] },
          ],
          action_items: [],
        },
        cached: false,
      }), { status: 200, headers: { 'Content-Type': 'application/json' } })
    );

    const onJumpSource = vi.fn();
    render(
      <Summary
        documentId="d1"
        selectedDocIds={['d1', 'd2']}
        docs={[
          { id: 'd1', name: 'invoice.pdf', status: 'ready' },
          { id: 'd2', name: 'cert.pdf', status: 'ready' },
        ]}
        projectTitle="CHECK"
        onJumpSource={onJumpSource}
      />
    );

    expect(screen.getByText('SUMMARY · 2 FILES')).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'ALL 2 FILES' })).toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: 'SUMMARIZE' }));

    expect(await screen.findByText('Synthesized invoice and certificate together.')).toBeInTheDocument();
    expect(fetchMock).toHaveBeenCalledWith(
      '/api/v1/summaries/multi',
      expect.objectContaining({ method: 'POST' })
    );

    const pageButtons = screen.getAllByRole('button', { name: '1' });
    fireEvent.click(pageButtons[1]);
    expect(onJumpSource).toHaveBeenCalledWith(1, 'd2');

    const onSelectDoc = vi.fn();
    render(
      <Outline
        documentName="invoice.pdf"
        pageCount={1}
        chunkCount={1}
        pages={[{ page_no: 1, text: '# Invoice Summary\nTotal: $450' }]}
        workspaceDocs={[
          { id: 'd1', name: 'invoice.pdf', status: 'ready', page_count: 1 },
          { id: 'd2', name: 'cert.pdf', status: 'ready', page_count: 1 },
        ]}
        activeDocId="d1"
        projectTitle="CHECK"
        onSelectDoc={onSelectDoc}
        onJumpPage={vi.fn()}
        onHighlightSnippet={vi.fn()}
        onAskPrompt={vi.fn()}
      />
    );
    expect(screen.getByText(/PROJECT · CHECK · 2 FILES · 2 PP TOTAL/i)).toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: 'cert.pdf (1p)' }));
    expect(onSelectDoc).toHaveBeenCalledWith('d2');

    render(
      <Compare
        docs={[
          { id: 'unrelated', name: 'unrelated.pdf', status: 'ready', page_count: 3 },
          { id: 'd1', name: 'invoice.pdf', status: 'ready', page_count: 1 },
          { id: 'd2', name: 'cert.pdf', status: 'ready', page_count: 1 },
        ]}
        activeDocumentId="d1"
        preferredDocIds={['d1', 'd2']}
        projectTitle="CHECK"
        sideBySideActive={false}
        onToggleSideBySide={vi.fn()}
        onInspectComparison={vi.fn()}
      />
    );
    expect(screen.getByLabelText('DOCUMENT A')).toHaveValue('d1');
    expect(screen.getByLabelText('DOCUMENT B')).toHaveValue('d2');
    fetchMock.mockRestore();
  });
});

describe('Claim verification states', () => {
  const claims = [
    { text: 'The invoice total is $10,355.00 [1].', supported: true, status: 'supported' as const, markers: [1] },
    { text: 'A loyalty rebate of $500 applies.', supported: false, status: 'unsupported' as const, markers: [], reason: 'no citation' },
  ];

  it('keeps unverified statements visible with a notice instead of hiding them', () => {
    render(
      <Ask
        onSubmit={vi.fn()}
        streaming={false}
        headline="Total due"
        answer={'The invoice total is $10,355.00 [1]. A loyalty rebate of $500 applies.'}
        citations={[{ n: 1, page_start: 1, snippet: 'Total due: $10,355.00' }]}
        claims={claims}
        grounding={{ supported: 1, unsupported: 1, error: 0, total: 2 }}
        usage={{ tokens: 20, cost_usd: 0.0001, latency_ms: 90 }}
      />
    );
    expect(screen.getByText('1 statement not verified against the cited sources')).toBeInTheDocument();
    expect(screen.getByText('NO SOURCE')).toBeInTheDocument();
    expect(screen.getByText('A loyalty rebate of $500 applies.')).toBeInTheDocument();
    expect(screen.getByText('GROUNDED 1/2 CLAIMS')).toBeInTheDocument();
  });

  it('separates a partly supported claim from one with no source', () => {
    render(
      <Ask
        onSubmit={vi.fn()}
        streaming={false}
        headline="Term end"
        answer={'The term ends on 1 February 2028 [1]. The vendor has 40 staff [1].'}
        citations={[{ n: 1, page_start: 1, snippet: 'Term is 24 months from 1 February 2026' }]}
        claims={[
          { text: 'The term ends on 1 February 2028 [1].', supported: false, status: 'partial' as const, markers: [1], reason: 'missing date: 2028' },
          { text: 'The vendor has 40 staff [1].', supported: false, status: 'unsupported' as const, markers: [1], reason: 'number 40 not in evidence' },
        ]}
        grounding={{ supported: 0, partial: 1, unsupported: 1, error: 0, total: 2 }}
        usage={{ tokens: 20, cost_usd: 0.0001, latency_ms: 90 }}
      />
    );
    expect(screen.getByText('1 statement only partly supported by the cited sources')).toBeInTheDocument();
    expect(screen.getByText('PARTIAL')).toBeInTheDocument();
    expect(screen.getByText('NOT SUPPORTED')).toBeInTheDocument();
    expect(screen.queryByText('NO SOURCE')).toBeNull();
    expect(screen.getByText('missing date: 2028')).toBeInTheDocument();
  });

  it('shows verifier failures as UNVERIFIED with their reason', () => {
    render(
      <EvidenceInspector
        citations={[{ n: 1, page_start: 1, snippet: 'Total due: $10,355.00' }]}
        claims={[{ text: 'The total is $10,355.00 [1].', supported: false, status: 'error', markers: [1], reason: 'verification timed out after 20s', verifier: 'entailment' }]}
        grounding={{ supported: 0, error: 1, total: 1 }}
        selectedIndex={0}
        onSelectIndex={vi.fn()}
        onJumpToCitation={vi.fn()}
      />
    );
    expect(screen.getAllByText('UNVERIFIED').length).toBeGreaterThan(0);
    expect(screen.getByText(/verification timed out after 20s/)).toBeInTheDocument();
    expect(screen.getByText('0/1 VERIFIED')).toBeInTheDocument();
  });

  it('distinguishes partially answered components from fully grounded answers in Ask and EvidenceInspector', () => {
    const comps = [
      {
        id: 'c1',
        question: 'What is the termination notice period?',
        status: 'supported' as const,
        answered: true,
        reason: 'Answered and verified against cited sources',
        citations: [1],
        pages: [6],
      },
      {
        id: 'c2',
        question: 'What is the aggregate liability cap?',
        status: 'not_answerable' as const,
        answered: false,
        reason: 'No relevant evidence in sources',
      },
    ];

    render(
      <Ask
        onSubmit={vi.fn()}
        streaming={false}
        headline="30 DAYS NOTICE"
        answer={'Termination notice is 30 days [1]. Liability cap is not stated in sources.'}
        citations={[{ n: 1, page_start: 6, snippet: 'Termination notice period: 30 days.' }]}
        claims={[
          { text: 'Termination notice is 30 days [1].', supported: true, status: 'supported', markers: [1] },
          { text: 'Liability cap is not stated in sources.', supported: false, status: 'not_answerable', markers: [] },
        ]}
        components={comps}
        answerStatus="partial"
        fullyGrounded={false}
        grounding={{ supported: 1, partial: 0, unsupported: 0, error: 0, total: 1 }}
        usage={{ tokens: 35, cost_usd: 0.0001, latency_ms: 110 }}
      />
    );

    expect(screen.getByText('PARTIAL ANSWER · 1/2 PARTS')).toBeInTheDocument();
    expect(screen.getByText('QUESTION PARTS (1/2 SUPPORTED)')).toBeInTheDocument();
    expect(screen.getByText('UNANSWERED')).toBeInTheDocument();
    // Never falsely surfaces "NO SOURCE" on the honest missing-component notice.
    expect(screen.queryByText('NO SOURCE')).toBeNull();
    // Never styles the grounding pill as green full success when a component is missing.
    expect(screen.getByText('GROUNDED 1/1 CLAIMS')).toHaveClass('bg-warn-bg');

    render(
      <EvidenceInspector
        citations={[{ n: 1, page_start: 6, snippet: 'Termination notice period: 30 days.' }]}
        claims={[
          { text: 'Termination notice is 30 days [1].', supported: true, status: 'supported', markers: [1] },
        ]}
        components={comps}
        answerStatus="partial"
        fullyGrounded={false}
        grounding={{ supported: 1, partial: 0, unsupported: 0, error: 0, total: 1 }}
        selectedIndex={0}
        onSelectIndex={vi.fn()}
        onJumpToCitation={vi.fn()}
      />
    );
    expect(screen.getByText('QUESTION COMPONENTS (1/2 SUPPORTED)')).toBeInTheDocument();
    expect(screen.getByText('1/2 PARTS SUPPORTED')).toBeInTheDocument();
    expect(screen.getByText('1/1 VERIFIED')).toHaveClass('bg-warn-bg');
  });

  it('surfaces decomposition or retrieval failures honestly instead of NOT FOUND', () => {
    render(
      <Ask
        onSubmit={vi.fn()}
        streaming={false}
        headline=""
        answer="RETRIEVAL FAILED: Could not search the selected documents."
        citations={[]}
        claims={[]}
        components={[
          {
            id: 'c1',
            question: 'What is the termination notice?',
            status: 'failed',
            answered: false,
            reason: 'retrieval failed (RuntimeError)',
          },
        ]}
        answerStatus="failed"
        fullyGrounded={false}
        grounding={{ supported: 0, total: 0 }}
        usage={{ tokens: 0, cost_usd: 0, latency_ms: 15 }}
      />
    );
    expect(screen.getByText('RETRIEVAL OR DECOMPOSITION FAILED')).toBeInTheDocument();
    expect(screen.queryByText('NOT FOUND IN THIS DOCUMENT')).toBeNull();
  });
});
