import '@testing-library/jest-dom/vitest';
import { cleanup, fireEvent, render, screen } from '@testing-library/react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import PageMap from '../pagemap/PageMap';
import Ask from '../ask/Ask';
import Summary from '../summary/Summary';
import Extract from '../extract/Extract';
import Library from '../library/Library';
import ApiDrawer from '../api-drawer/ApiDrawer';

afterEach(() => {
  cleanup();
  vi.restoreAllMocks();
});

describe('PageMap', () => {
  it('renders idle, warm, hit, and active states and supports arrow key navigation', () => {
    const onSelect = vi.fn();
    render(<PageMap pageCount={4} heat={{ '2': 1, '3': 2 }} currentPage={2} onSelect={onSelect} />);

    const p1 = screen.getByRole('button', { name: 'Page 1' });
    const p2 = screen.getByRole('button', { name: 'Page 2' });
    const p3 = screen.getByRole('button', { name: 'Page 3' });

    expect(p1).toHaveClass('bg-paper');
    expect(p2).toHaveClass('bg-[#FBF2A0]', 'outline-action');
    expect(p2).toHaveAttribute('aria-current', 'true');
    expect(p3).toHaveClass('bg-evidence', 'hard-shadow');

    fireEvent.keyDown(p2, { key: 'ArrowRight' });
    expect(onSelect).toHaveBeenCalledWith(3);

    fireEvent.keyDown(p2, { key: 'ArrowLeft' });
    expect(onSelect).toHaveBeenCalledWith(1);
  });
});

describe('Ask', () => {
  it('renders headline, grounding, clickable citation chips, and abstain box', () => {
    const onCite = vi.fn();
    const { rerender } = render(
      <Ask
        onSubmit={vi.fn()}
        onCite={onCite}
        currentPage={6}
        streaming={false}
        headline="30 DAYS"
        answer="The notice period is 30 days [2]."
        citations={[{ n: 2, page_start: 6, snippet: 'Termination notice period: 30 days.' }]}
        grounding={{ supported: 1, total: 1 }}
        usage={{ tokens: 42, cost_usd: 0.0002, latency_ms: 150 }}
      />
    );

    expect(screen.getByRole('heading', { name: '30 DAYS' })).toBeInTheDocument();
    expect(screen.getByText('GROUNDED 1/1 CLAIMS')).toBeInTheDocument();
    const chip = screen.getByRole('button', { name: '[2] P.6' });
    expect(chip).toHaveClass('bg-evidence');
    fireEvent.click(chip);
    expect(onCite).toHaveBeenCalledWith(expect.objectContaining({ n: 2, page_start: 6 }));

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

describe('Summary & Extract', () => {
  it('renders empty states and custom schema builder in Extract', () => {
    render(<Summary documentId="doc-1" />);
    expect(screen.getByText('NO SUMMARY YET')).toBeInTheDocument();

    render(<Extract documentId="doc-1" />);
    fireEvent.click(screen.getByRole('button', { name: 'custom' }));
    expect(screen.getByLabelText('Field name 1')).toHaveValue('party_a');
    fireEvent.click(screen.getByRole('button', { name: '+ ADD FIELD' }));
    expect(screen.getByLabelText('Field name 3')).toBeInTheDocument();
  });
});

describe('Library', () => {
  it('shows active OCR progress banner, error detail, and retry button on failed docs', () => {
    const onOpenAuth = vi.fn();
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
        onOpenAuth={onOpenAuth}
      />
    );
    expect(screen.getByText(/OCR IN PROGRESS/i)).toBeInTheDocument();
    expect(screen.getByText(/Encrypted PDFs are not supported/)).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Retry broken.doc' })).toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: 'ACCOUNT' }));
    expect(onOpenAuth).toHaveBeenCalledTimes(1);
  });
});

describe('ApiDrawer', () => {
  it('renders upload, chat, and extract snippets alongside active keys', async () => {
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
    expect(screen.getByText('EXTRACT')).toBeInTheDocument();
  });
});
