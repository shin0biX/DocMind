import { useEffect, useRef, useState } from 'react';
import { api } from '../../lib/api';
import ProgressBar from '../../components/ProgressBar';

interface Props {
  documentId: string | null;
  onCite?: (citation: any) => void;
}

export default function QuestionBank({ documentId, onCite }: Props) {
  const fileRef = useRef<HTMLInputElement>(null);
  const [banks, setBanks] = useState<any[]>([]);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const [count, setCount] = useState(10);
  const [pasted, setPasted] = useState('');

  const load = async () => {
    if (!documentId) return;
    try {
      setBanks(await api<any[]>(`/documents/${documentId}/question-bank`));
    } catch {
      setError('COULD NOT LOAD QUESTION BANK');
    }
  };

  const processing = banks.some((b) => b.status === 'processing');

  useEffect(() => {
    void load();
    if (!processing) return;
    const timer = window.setInterval(() => void load(), 1500);
    return () => window.clearInterval(timer);
  }, [documentId, processing]);

  async function upload(files: File[]) {
    if (!documentId || !files.length) return;
    setBusy(true);
    setError('');
    try {
      const form = new FormData();
      for (const file of files) form.append('files', file);
      await api(`/documents/${documentId}/question-bank/upload`, { method: 'POST', body: form });
      await load();
    } catch (err) {
      setError(`UPLOAD FAILED · ${err instanceof Error ? err.message : 'UNKNOWN ERROR'}`);
    } finally {
      setBusy(false);
      if (fileRef.current) fileRef.current.value = '';
    }
  }

  async function extractFromDocument() {
    if (!documentId) return;
    setBusy(true);
    setError('');
    try {
      await api(`/documents/${documentId}/question-bank/extract`, { method: 'POST' });
      await load();
    } catch (err) {
      setError(`EXTRACT FAILED · ${err instanceof Error ? err.message : 'UNKNOWN ERROR'}`);
    } finally {
      setBusy(false);
    }
  }

  async function generate() {
    if (!documentId) return;
    setBusy(true);
    setError('');
    try {
      await api(`/documents/${documentId}/question-bank/generate`, {
        method: 'POST', body: JSON.stringify({ count }),
      });
      await load();
    } catch (err) {
      setError(`GENERATION FAILED · ${err instanceof Error ? err.message : 'UNKNOWN ERROR'}`);
    } finally {
      setBusy(false);
    }
  }

  async function exportBank(bank: any, format: 'json' | 'csv' | 'md') {
    const token = localStorage.getItem('dm_access');
    const res = await fetch(`/api/v1/question-banks/${bank.id}/export?format=${format}`, {
      headers: token ? { Authorization: `Bearer ${token}` } : {},
    });
    if (!res.ok) {
      setError(`EXPORT FAILED · API ${res.status}`);
      return;
    }
    const blob = await res.blob();
    const a = document.createElement('a');
    a.href = URL.createObjectURL(blob);
    a.download = `question-bank.${format}`;
    a.click();
    URL.revokeObjectURL(a.href);
  }

  return (
    <div className="p-6 overflow-auto h-full">
      <p className="font-mono text-xs uppercase tracking-widest text-muted mb-4">QUESTION BANK · ANSWERS WITH CITATIONS</p>

      <input
        ref={fileRef}
        type="file"
        accept=".txt,.csv,text/plain,text/csv"
        multiple
        className="hidden"
        onChange={(e) => e.target.files && upload(Array.from(e.target.files))}
      />

      <div className="space-y-3 border-3 border-ink bg-paper p-4 mb-4">
        <button
          onClick={() => fileRef.current?.click()}
          disabled={busy}
          className="w-full bg-action text-white border-2 border-ink px-4 py-3 font-mono text-xs font-bold min-h-[44px] disabled:opacity-50"
        >
          UPLOAD QUESTIONS (.TXT / .CSV)
        </button>
        <label htmlFor="pasted-questions" className="block font-mono text-[11px] uppercase tracking-widest">
          OR PASTE ONE QUESTION PER LINE
        </label>
        <textarea
          id="pasted-questions"
          value={pasted}
          onChange={(e) => setPasted(e.target.value)}
          rows={3}
          className="w-full border-2 border-ink bg-bone p-2 font-mono text-xs"
        />
        <button
          onClick={() => {
            const text = pasted.trim();
            if (text) upload([new File([text], 'pasted-questions.txt', { type: 'text/plain' })]);
          }}
          disabled={busy || !pasted.trim()}
          className="w-full border-3 border-ink bg-surface px-4 py-3 font-mono text-xs font-bold min-h-[44px] disabled:opacity-50"
        >
          USE PASTED QUESTIONS
        </button>
        <button
          onClick={() => void extractFromDocument()}
          disabled={busy}
          className="w-full bg-evidence border-3 border-ink px-4 py-3 font-mono text-xs font-bold min-h-[44px] shadow-[3px_3px_0_#111] disabled:opacity-50"
        >
          ANSWER THIS DOCUMENT'S QUESTIONS
        </button>
        <div className="flex items-center gap-2">
          <label htmlFor="q-count" className="font-mono text-[11px] uppercase tracking-widest">GENERATE</label>
          <input
            id="q-count"
            type="number"
            min={1}
            max={50}
            value={count}
            onChange={(e) => setCount(Number(e.target.value))}
            className="w-20 border-2 border-ink bg-bone p-2 font-mono text-xs"
          />
          <button
            onClick={() => void generate()}
            disabled={busy}
            className="bg-ink text-bone border-2 border-ink px-4 py-3 font-mono text-xs font-bold min-h-[44px] disabled:opacity-50"
          >
            QUESTIONS FROM PDF
          </button>
        </div>
      </div>

      <ProgressBar label={busy ? 'PREPARING QUESTION BANK' : ''} active={busy} />
      {error && <p className="border-3 border-dashed border-ink bg-evidence p-3 font-mono text-xs font-bold mb-4">{error}</p>}

      {banks.length === 0 ? (
        <div className="border-3 border-dashed border-ink p-8 text-center font-mono text-sm text-muted">NO QUESTION BANK YET</div>
      ) : (
        <div className="space-y-6">
          {banks.map((bank) => (
            <section key={bank.id} className="border-3 border-ink bg-paper">
              <header className="flex items-center justify-between gap-3 border-b-3 border-ink p-3">
                <div>
                  <p className="font-mono text-[11px] uppercase tracking-widest">{bank.source} · {bank.item_count} QUESTIONS</p>
                  <p className="font-bold text-sm break-all">{bank.name}</p>
                </div>
                <span className="bg-ink text-bone px-2 py-1 font-mono text-[10px] uppercase">{bank.status}</span>
              </header>
              <ProgressBar label="ANSWERING QUESTIONS" active={bank.status === 'processing'} />
              <div className="divide-y-2 divide-ink">
                {bank.items.map((item: any, i: number) => (
                  <article key={i} className="p-4">
                    <p className="font-mono text-[11px] uppercase tracking-wider text-muted">Q{i + 1}</p>
                    <p className="text-base font-bold mb-2">{item.question}</p>
                    {item.headline && <p className="text-xl font-semibold mb-2">{item.headline}</p>}
                    {item.answer && <p className="text-sm whitespace-pre-wrap">{item.answer}</p>}
                    <div className="flex flex-wrap items-center gap-2 mt-3">
                      <span className="font-mono text-[10px] uppercase border-2 border-ink px-2">{item.status}</span>
                      {(item.citations ?? []).map((c: any) => (
                        <button
                          key={c.n}
                          type="button"
                          onClick={() => onCite?.(c)}
                          className="bg-evidence border-2 border-ink px-2 py-1 font-mono text-[10px] font-bold hover:bg-action hover:text-white min-h-[28px]"
                        >
                          P.{c.page_start}
                        </button>
                      ))}
                    </div>
                  </article>
                ))}
              </div>
              <footer className="flex flex-wrap gap-2 border-t-3 border-ink p-3">
                <button onClick={() => void exportBank(bank, 'md')} className="border-2 border-ink bg-evidence px-4 py-2 font-mono text-[11px] min-h-[44px]">EXPORT MARKDOWN</button>
                <button onClick={() => void exportBank(bank, 'csv')} className="border-2 border-ink bg-surface px-4 py-2 font-mono text-[11px] min-h-[44px]">EXPORT CSV</button>
                <button onClick={() => void exportBank(bank, 'json')} className="border-2 border-ink bg-surface px-4 py-2 font-mono text-[11px] min-h-[44px]">EXPORT JSON</button>
              </footer>
            </section>
          ))}
        </div>
      )}
    </div>
  );
}
