import { useEffect, useState } from 'react';
import { api } from '../../lib/api';
import ProgressBar from '../../components/ProgressBar';

export interface ProviderOption {
  id: string;
  label: string;
  requires_key: boolean;
  env_configured: boolean;
}

export interface ModelSettingsState {
  provider: string;
  chat_model: string;
  fast_model: string;
  vision_model: string;
  is_custom: boolean;
  has_custom_key: boolean;
  key_hint: string | null;
  providers: ProviderOption[];
}

interface Props {
  open: boolean;
  onClose: () => void;
  onSaved?: (state: ModelSettingsState) => void;
}

export default function ModelsModal({ open, onClose, onSaved }: Props) {
  const [settings, setSettings] = useState<ModelSettingsState | null>(null);
  const [provider, setProvider] = useState('opencode-go');
  const [chatModel, setChatModel] = useState('');
  const [fastModel, setFastModel] = useState('');
  const [visionModel, setVisionModel] = useState('');
  const [apiKey, setApiKey] = useState('');
  const [clearKey, setClearKey] = useState(false);
  const [models, setModels] = useState<string[]>([]);
  const [discovering, setDiscovering] = useState(false);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState('');
  const [notice, setNotice] = useState('');

  const applyState = (res: ModelSettingsState) => {
    setSettings(res);
    setProvider(res.provider);
    setChatModel(res.chat_model);
    setFastModel(res.fast_model);
    setVisionModel(res.vision_model);
    setApiKey('');
    setClearKey(false);
  };

  useEffect(() => {
    if (!open) return;
    setError('');
    setNotice('');
    setModels([]);
    api<ModelSettingsState>('/models/settings')
      .then((res) => applyState(res))
      .catch((err) => setError(err instanceof Error ? err.message : 'COULD NOT LOAD MODEL SETTINGS'));
  }, [open]);

  if (!open) return null;

  const activeMeta = settings?.providers.find((p) => p.id === provider);
  const hasKeyAvailable = Boolean(
    apiKey.trim() ||
    (!clearKey && settings?.has_custom_key && settings?.provider === provider) ||
    activeMeta?.env_configured
  );

  const discover = async () => {
    setDiscovering(true);
    setError('');
    setNotice('');
    try {
      const res = await api<{ provider: string; models: string[] }>('/models/discover', {
        method: 'POST',
        body: JSON.stringify({ provider, ...(apiKey.trim() ? { api_key: apiKey.trim() } : {}) }),
      });
      setModels(res.models);
      if (res.models.length > 0 && (!chatModel || !res.models.includes(chatModel))) {
        setChatModel(res.models[0]);
        setFastModel(res.models[0]);
        setVisionModel(res.models[0]);
      }
      setNotice(`LOADED ${res.models.length} MODELS FROM ${provider.toUpperCase()}`);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'MODEL DISCOVERY FAILED');
    } finally {
      setDiscovering(false);
    }
  };

  const save = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!chatModel.trim()) {
      setError('CHAT MODEL IS REQUIRED');
      return;
    }
    setSaving(true);
    setError('');
    setNotice('');
    try {
      const res = await api<ModelSettingsState>('/models/settings', {
        method: 'PUT',
        body: JSON.stringify({
          provider,
          chat_model: chatModel.trim(),
          fast_model: fastModel.trim() || chatModel.trim(),
          vision_model: visionModel.trim() || chatModel.trim(),
          ...(apiKey.trim() ? { api_key: apiKey.trim() } : {}),
          clear_key: clearKey,
        }),
      });
      applyState(res);
      onSaved?.(res);
      setNotice(`ACTIVE · ${res.provider.toUpperCase()} / ${res.chat_model}`);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'COULD NOT SAVE MODEL SETTINGS');
    } finally {
      setSaving(false);
    }
  };

  const resetDefaults = async () => {
    setSaving(true);
    setError('');
    setNotice('');
    try {
      const res = await api<ModelSettingsState>('/models/settings', { method: 'DELETE' });
      applyState(res);
      onSaved?.(res);
      setModels([]);
      setNotice(`RESET TO SERVER DEFAULTS (${res.provider.toUpperCase()} / ${res.chat_model})`);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'COULD NOT RESET');
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="fixed inset-0 z-50 bg-ink/80 flex items-center justify-center p-4" onClick={onClose}>
      <div
        role="dialog"
        aria-label="Model settings"
        className="w-full max-w-xl bg-surface border-3 border-ink shadow-[8px_8px_0_#111] p-6 max-h-[90vh] overflow-auto"
        onClick={(e) => e.stopPropagation()}
      >
        <div className="flex justify-between items-center mb-5">
          <div>
            <p className="font-mono text-[10px] uppercase tracking-widest text-muted">AI PROVIDER &amp; MODELS</p>
            <h2 className="text-2xl font-bold">MODEL SETTINGS</h2>
          </div>
          <button onClick={onClose} aria-label="Close model settings" className="w-11 h-11 border-2 border-ink font-mono">×</button>
        </div>

        <form onSubmit={save} className="space-y-4">
          <div>
            <label htmlFor="model-provider" className="block font-mono text-xs uppercase mb-1">PROVIDER</label>
            <select
              id="model-provider"
              value={provider}
              onChange={(e) => {
                setProvider(e.target.value);
                setModels([]);
                setNotice('');
              }}
              className="w-full border-2 border-ink bg-paper px-3 py-2 font-mono text-sm min-h-[44px]"
            >
              {(settings?.providers ?? [
                { id: 'opencode-go', label: 'OpenCode Go', requires_key: true, env_configured: false },
                { id: 'gemini', label: 'Google Gemini', requires_key: true, env_configured: false },
                { id: 'openai', label: 'OpenAI', requires_key: true, env_configured: false },
                { id: 'anthropic', label: 'Anthropic Claude', requires_key: true, env_configured: false },
                { id: 'groq', label: 'Groq', requires_key: true, env_configured: false },
                { id: 'ollama', label: 'Ollama (Local)', requires_key: false, env_configured: true },
                { id: 'fake', label: 'Fake (Offline Test)', requires_key: false, env_configured: true },
              ]).map((p) => (
                <option key={p.id} value={p.id}>
                  {p.label} {p.requires_key ? (p.env_configured ? '· SERVER KEY READY' : '· KEY NEEDED') : '· LOCAL'}
                </option>
              ))}
            </select>
          </div>

          {activeMeta?.requires_key !== false && (
            <div>
              <div className="flex items-center justify-between mb-1">
                <label htmlFor="model-api-key" className="font-mono text-xs uppercase">
                  API KEY {settings?.has_custom_key && settings?.provider === provider && !clearKey ? `(SAVED: ${settings.key_hint})` : ''}
                </label>
                {settings?.has_custom_key && settings?.provider === provider && !clearKey && (
                  <button
                    type="button"
                    onClick={() => setClearKey(true)}
                    className="font-mono text-[10px] underline hover:text-action"
                  >
                    CLEAR SAVED KEY
                  </button>
                )}
              </div>
              <div className="flex gap-2">
                <input
                  id="model-api-key"
                  type="password"
                  value={apiKey}
                  onChange={(e) => {
                    setApiKey(e.target.value);
                    if (clearKey) setClearKey(false);
                  }}
                  placeholder={hasKeyAvailable ? 'Leave blank to use active/server key' : 'Paste API key…'}
                  className="flex-1 border-2 border-ink bg-paper px-3 py-2 font-mono text-xs min-h-[44px]"
                />
                <button
                  type="button"
                  onClick={() => void discover()}
                  disabled={discovering}
                  className="border-2 border-ink bg-evidence px-4 font-mono text-xs font-bold min-h-[44px] hover:bg-action hover:text-white disabled:opacity-50"
                >
                  {discovering ? 'FETCHING…' : 'FETCH MODELS'}
                </button>
              </div>
            </div>
          )}

          {activeMeta?.requires_key === false && (
            <button
              type="button"
              onClick={() => void discover()}
              disabled={discovering}
              className="border-2 border-ink bg-evidence px-4 font-mono text-xs font-bold min-h-[44px] hover:bg-action hover:text-white disabled:opacity-50"
            >
              {discovering ? 'FETCHING…' : 'FETCH MODELS'}
            </button>
          )}

          <ProgressBar label="FETCHING AVAILABLE MODELS" active={discovering} />

          {models.length > 0 && (
            <div>
              <label htmlFor="model-picker" className="block font-mono text-xs uppercase mb-1">
                AVAILABLE MODELS ({models.length})
              </label>
              <select
                id="model-picker"
                value={models.includes(chatModel) ? chatModel : ''}
                onChange={(e) => {
                  const chosen = e.target.value;
                  if (!chosen) return;
                  setChatModel(chosen);
                  setFastModel(chosen);
                  setVisionModel(chosen);
                }}
                className="w-full border-2 border-ink bg-paper px-3 py-2 font-mono text-xs min-h-[44px]"
              >
                <option value="">Select discovered model…</option>
                {models.map((m) => (
                  <option key={m} value={m}>{m}</option>
                ))}
              </select>
            </div>
          )}

          <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
            <div>
              <label htmlFor="chat-model-input" className="block font-mono text-[11px] uppercase mb-1">CHAT MODEL</label>
              <input
                id="chat-model-input"
                value={chatModel}
                onChange={(e) => setChatModel(e.target.value)}
                required
                className="w-full border-2 border-ink bg-paper px-3 py-2 font-mono text-xs min-h-[44px]"
              />
            </div>
            <div>
              <label htmlFor="fast-model-input" className="block font-mono text-[11px] uppercase mb-1">FAST / REWRITE</label>
              <input
                id="fast-model-input"
                value={fastModel}
                onChange={(e) => setFastModel(e.target.value)}
                className="w-full border-2 border-ink bg-paper px-3 py-2 font-mono text-xs min-h-[44px]"
              />
            </div>
            <div>
              <label htmlFor="vision-model-input" className="block font-mono text-[11px] uppercase mb-1">VISION OCR</label>
              <input
                id="vision-model-input"
                value={visionModel}
                onChange={(e) => setVisionModel(e.target.value)}
                className="w-full border-2 border-ink bg-paper px-3 py-2 font-mono text-xs min-h-[44px]"
              />
            </div>
          </div>

          {error && <p className="border-3 border-dashed border-ink bg-evidence p-3 font-mono text-xs font-bold">{error}</p>}
          {notice && <p className="border-2 border-ink bg-paper p-3 font-mono text-xs">{notice}</p>}

          <div className="flex flex-wrap gap-3 pt-2">
            <button
              type="submit"
              disabled={saving}
              className="flex-1 bg-action text-white px-5 font-mono text-xs font-bold min-h-[44px] disabled:opacity-50"
            >
              {saving ? 'SAVING…' : 'SAVE & APPLY'}
            </button>
            {settings?.is_custom && (
              <button
                type="button"
                onClick={() => void resetDefaults()}
                disabled={saving}
                className="border-2 border-ink bg-paper px-4 font-mono text-xs min-h-[44px] hover:bg-evidence"
              >
                RESET DEFAULT
              </button>
            )}
          </div>
        </form>
      </div>
    </div>
  );
}
