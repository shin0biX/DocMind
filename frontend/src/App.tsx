import { useState } from 'react';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { api } from './lib/api';
import { useAppStore } from './app/store';

interface Doc { id: string; name: string; status: string; page_count: number | null; chunk_count: number; is_demo: boolean }

const STATUS_LABEL: Record<string, string> = {
  uploaded: 'UPLOADED', parsing: 'PARSING', ocr: 'OCR', chunking: 'CHUNKING',
  embedding: 'EMBEDDING', ready: 'READY', failed: 'FAILED',
};

function Library() {
  const qc = useQueryClient();
  const setActive = useAppStore((s) => s.setActiveDocument);
  const active = useAppStore((s) => s.activeDocumentId);
  const [drag, setDrag] = useState(false);

  const { data: docs = [] } = useQuery<Doc[]>({ queryKey: ['docs'], queryFn: () => api<Doc[]>('/documents') });
  const upload = useMutation({
    mutationFn: async (files: FileList) => {
      const form = new FormData();
      Array.from(files).forEach((f) => form.append('files', f));
      const token = localStorage.getItem('dm_access');
      const res = await fetch('/api/v1/documents', {
        method: 'POST',
        body: form,
        headers: token ? { Authorization: `Bearer ${token}` } : {},
      });
      if (!res.ok) throw new Error('Upload failed');
      return res.json();
    },
    onSuccess: () => qc.invalidateQueries({ queryKey: ['docs'] }),
  });

  return (
    <div className="min-h-screen bg-bone text-ink font-sans" onDragOver={(e) => { e.preventDefault(); setDrag(true); }}
      onDragLeave={() => setDrag(false)} onDrop={(e) => { e.preventDefault(); setDrag(false); upload.mutate(e.dataTransfer.files); }}>
      <header className="bg-ink text-bone h-14 flex items-center px-6 justify-between">
        <div className="flex items-center gap-3">
          <div className="w-5 h-5 bg-evidence" />
          <span className="font-bold tracking-tight">DOCMIND</span>
        </div>
        <div className="font-mono text-xs uppercase tracking-widest">CASE FILE WORKBENCH</div>
      </header>

      {drag && <div className="fixed inset-0 z-50 border-4 border-dashed border-action bg-bone/90 flex items-center justify-center">
        <p className="font-mono text-2xl tracking-widest">DROP TO UPLOAD</p>
      </div>}

      <main className="p-8 max-w-5xl mx-auto">
        <h1 className="text-5xl font-bold tracking-tight mb-2">Library</h1>
        <p className="font-mono text-xs uppercase tracking-widest text-muted mb-8">upload documents · ask questions · cite evidence</p>

        <label className="block border-3 border-ink bg-paper p-8 mb-8 cursor-pointer hard-shadow">
          <input type="file" multiple className="hidden" onChange={(e) => e.target.files && upload.mutate(e.target.files)} />
          <span className="font-mono text-sm uppercase tracking-widest">+ DROP FILES OR CLICK TO BROWSE</span>
        </label>

        <div className="space-y-3">
          {docs.map((doc) => (
            <button key={doc.id} onClick={() => setActive(doc.id)}
              className={`w-full flex items-center justify-between border-3 border-ink bg-paper p-4 text-left ${active === doc.id ? 'hard-shadow' : ''}`}>
              <div>
                <p className="font-semibold">{doc.name}</p>
                <p className="font-mono text-xs text-muted uppercase">{doc.page_count ?? '—'} PP · {doc.chunk_count} CHUNKS</p>
              </div>
              <span className={`font-mono text-xs px-2 py-1 border-2 border-ink ${doc.status === 'ready' ? 'bg-evidence' : 'bg-bone'}`}>
                {STATUS_LABEL[doc.status] ?? doc.status.toUpperCase()}
              </span>
            </button>
          ))}
          {docs.length === 0 && <div className="border-3 border-dashed border-ink p-8 text-center font-mono text-sm text-muted">NO DOCUMENTS — UPLOAD ONE ABOVE</div>}
        </div>
      </main>
    </div>
  );
}

const queryClient = new QueryClient();

export default function App() {
  return <QueryClientProvider client={queryClient}><Library /></QueryClientProvider>;
}
