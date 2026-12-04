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
    <div className="fixed inset-0 z-50 bg-ink/80 flex justify-end" onClick={onClose}>
      <div
        role="dialog"
        aria-label="Conversation history"
        className="w-full max-w-md bg-surface border-l-3 border-ink p-6 overflow-auto"
        onClick={(e) => e.stopPropagation()}
      >
        <div className="flex justify-between items-center mb-6">
          <h2 className="text-2xl font-bold">HISTORY</h2>
          <button onClick={onClose} aria-label="Close history" className="w-11 h-11 border-2 border-ink font-mono">×</button>
        </div>

        {loading && <p className="font-mono text-xs text-muted">LOADING CONVERSATIONS…</p>}
        {error && <p className="border-3 border-dashed border-ink bg-evidence p-3 font-mono text-xs mb-4">{error}</p>}
        {!loading && items.length === 0 && (
          <div className="border-3 border-dashed border-ink dm-hatched p-6 font-mono text-xs text-muted text-center">
            NO SAVED CONVERSATIONS
          </div>
        )}

        <div className="space-y-3">
          {items.map((item) => (
            <div key={item.id} className="border-3 border-ink bg-paper p-3">
              <button
                type="button"
                onClick={() => { onSelect(item.id); onClose(); }}
                className="w-full text-left font-bold min-h-[44px] hover:text-action"
              >
                {item.title}
              </button>
              <div className="flex items-center justify-between gap-2 mt-2 pt-2 border-t-2 border-ink/20 font-mono text-[11px]">
                <span className="text-muted">{new Date(item.created_at).toLocaleDateString()}</span>
                <div className="flex gap-2">
                  <button
                    type="button"
                    onClick={() => void exportChat(item.id, item.title, 'pdf')}
                    className="border-2 border-ink bg-evidence px-2 min-h-[44px] font-bold hover:bg-action hover:text-white"
                  >
                    EXPORT PDF
                  </button>
                  <button
                    type="button"
                    onClick={() => void exportChat(item.id, item.title, 'md')}
                    className="border-2 border-ink px-2 min-h-[44px] hover:bg-evidence"
                  >
                    EXPORT MD
                  </button>
                  <button
                    type="button"
                    onClick={() => void remove(item.id)}
                    className="border-2 border-ink px-2 min-h-[44px] hover:bg-evidence"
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
