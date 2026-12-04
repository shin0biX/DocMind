import { useEffect, useState } from 'react';
import { api, apiBlob, apiText } from '../../lib/api';

interface ConversationItem {
  id: string;
  title: string;
  created_at: string;
}

interface Props {
  open: boolean;
  onClose: () => void;
  onSelect: (conversationId: string) => void;
}

export default function HistoryDrawer({ open, onClose, onSelect }: Props) {
  const [items, setItems] = useState<ConversationItem[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const load = async () => {
    setLoading(true);
    setError('');
    try {
      setItems(await api<ConversationItem[]>('/conversations'));
    } catch (e: any) {
      setError(e.message ?? 'FAILED TO LOAD');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (open) void load();
  }, [open]);

  if (!open) return null;

  const exportChat = async (id: string, title: string, format: 'md' | 'pdf') => {
    const slug = title.slice(0, 32).replace(/[^a-z0-9]+/gi, '-') || 'chat';
    const url = format === 'pdf'
      ? URL.createObjectURL(await apiBlob(`/conversations/${id}/export?format=pdf`))
      : URL.createObjectURL(new Blob([await apiText(`/conversations/${id}/export?format=md`)], { type: 'text/markdown' }));
    const a = document.createElement('a');
    a.href = url;
    a.download = `${slug}.${format}`;
    a.click();
    URL.revokeObjectURL(url);
  };

  const remove = async (id: string) => {
    await api(`/conversations/${id}`, { method: 'DELETE' });
    setItems((prev) => prev.filter((item) => item.id !== id));
  };

  return (
    <div className="fixed inset-0 z-50 bg-slate-950/50 backdrop-blur-[1px] flex justify-end" onClick={onClose}>
      <div
        role="dialog"
        aria-label="Conversation history"
        className="w-full max-w-md bg-surface text-ink border-l border-edge p-6 overflow-auto shadow-sheet"
        onClick={(e) => e.stopPropagation()}
      >
        <div className="flex justify-between items-center mb-6">
          <h2 className="text-lg font-semibold tracking-tight">HISTORY</h2>
          <button
            type="button"
            onClick={onClose}
            aria-label="Close history"
            className="w-9 h-9 rounded-lg border border-edge bg-subtle hover:bg-canvas font-mono text-muted hover:text-ink"
          >
            ×
          </button>
        </div>

        {loading && <p className="font-mono text-xs text-muted">LOADING CONVERSATIONS…</p>}
        {error && (
          <p className="rounded-lg border border-red-500/40 bg-red-500/10 text-red-700 dark:text-red-300 p-3 font-mono text-xs mb-4">
            {error}
          </p>
        )}
        {!loading && items.length === 0 && (
          <div className="rounded-xl border border-dashed border-edge bg-subtle/60 p-6 font-mono text-xs text-muted text-center">
            NO SAVED CONVERSATIONS
          </div>
        )}

        <div className="space-y-3">
          {items.map((item) => (
            <div key={item.id} className="rounded-xl border border-edge bg-subtle/50 p-3.5">
              <button
                type="button"
                onClick={() => { onSelect(item.id); onClose(); }}
                className="w-full text-left font-medium text-sm text-ink min-h-[38px] hover:text-action"
              >
                {item.title}
              </button>
              <div className="flex items-center justify-between gap-2 mt-2.5 pt-2.5 border-t border-edge font-mono text-[10px]">
                <span className="text-muted">{new Date(item.created_at).toLocaleDateString()}</span>
                <div className="flex gap-1.5">
                  <button
                    type="button"
                    onClick={() => void exportChat(item.id, item.title, 'pdf')}
                    className="rounded-md border border-edge bg-surface px-2.5 min-h-[34px] font-medium text-ink hover:border-action hover:text-action"
                  >
                    EXPORT PDF
                  </button>
                  <button
                    type="button"
                    onClick={() => void exportChat(item.id, item.title, 'md')}
                    className="rounded-md border border-edge bg-surface px-2.5 min-h-[34px] text-muted hover:text-ink"
                  >
                    EXPORT MD
                  </button>
                  <button
                    type="button"
                    onClick={() => void remove(item.id)}
                    className="rounded-md border border-edge bg-surface px-2.5 min-h-[34px] text-muted hover:text-red-600"
                  >
                    DELETE
                  </button>
                </div>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
