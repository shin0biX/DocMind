import { useEffect, useState } from 'react';
import { api } from '../../lib/api';
import { useAppStore } from '../../app/store';
import type { ThemeMode } from '../../lib/theme';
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
  onOpenAuth?: () => void;
  onOpenApi?: () => void;
}

const THEME_OPTIONS: Array<{ id: ThemeMode; label: string; hint: string }> = [
  { id: 'light', label: 'Light', hint: 'Clean studio canvas' },
  { id: 'dark', label: 'Dark', hint: 'Obsidian night mode' },
  { id: 'system', label: 'System', hint: 'Match OS appearance' },
];

export default function ModelsModal({ open, onClose, onSaved, onOpenAuth, onOpenApi }: Props) {
  const theme = useAppStore((s) => s.theme);
  const setTheme = useAppStore((s) => s.setTheme);

  const [settings, setSettings] = useState<ModelSettingsState | null>(null);
  const [provider, setProvider] = useState('opencode-go');
  const [chatModel, setChatModel] = useState('');
  const [fastModel, setFastModel] = useState('');
  const [visionModel, setVisionModel] = useState('');
  const [apiKey, setApiKey] = useState('');
  const [showKey, setShowKey] = useState(false);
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
    setShowKey(false);
    setClearKey(false);
  };

  useEffect(() => {
    if (!open) return;
    setError('');
    setNotice('');
    setModels([]);
    api<ModelSettingsState>('/models/settings')
      .then((res) => applyState(res))
      .catch((err) => setError(err instanceof Error ? err.message : 'Could not load settings'));
  }, [open]);

  if (!open) return null;

  const activeMeta = settings?.providers.find((p) => p.id === provider);
  const hasSavedCustomKey = Boolean(!clearKey && settings?.has_custom_key && settings?.provider === provider);
  const hasKeyAvailable = Boolean(apiKey.trim() || hasSavedCustomKey || activeMeta?.env_configured);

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
      setNotice(`Loaded ${res.models.length} models from ${provider}`);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Model discovery failed');
    } finally {
      setDiscovering(false);
    }
  };

  const save = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!chatModel.trim()) {
      setError('Chat model is required');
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
      setNotice(`Active · ${res.provider} / ${res.chat_model}`);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Could not save settings');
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
      setNotice(`Reset to server defaults (${res.provider} / ${res.chat_model})`);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Could not reset');
    } finally {
      setSaving(false);
    }
  };

  return (
    <div
      className="fixed inset-0 z-50 bg-slate-950/50 backdrop-blur-[1px] flex items-center justify-center p-4"
      onClick={onClose}
    >
      <div
        role="dialog"
        aria-label="Settings"
        className="w-full max-w-2xl bg-surface text-ink border border-edge rounded-xl shadow-sheet max-h-[90vh] overflow-auto"
        onClick={(e) => e.stopPropagation()}
      >
        <div className="flex justify-between items-center px-6 py-4 border-b border-edge">
          <div>
            <p className="font-mono text-[11px] uppercase tracking-wider text-muted">Workspace &amp; AI Configuration</p>
            <h2 className="text-lg font-semibold tracking-tight">SETTINGS</h2>
          </div>
          <button
            type="button"
            onClick={onClose}
            aria-label="Close settings"
            className="w-9 h-9 rounded-lg border border-edge bg-subtle hover:bg-canvas flex items-center justify-center text-muted hover:text-ink"
          >
            ×
          </button>
        </div>

        <div className="p-6 space-y-6">
          {/* Appearance / Theme */}
          <section className="space-y-3">
            <div className="flex items-center justify-between">
              <div>
                <h3 className="text-sm font-semibold">Appearance</h3>
                <p className="text-xs text-muted">Switch between clean light studio and dark obsidian mode.</p>
              </div>
              <span className="font-mono text-[11px] px-2 py-0.5 rounded-md bg-subtle border border-edge text-muted uppercase">
                {theme}
              </span>
            </div>
            <div className="grid grid-cols-3 gap-2.5" role="group" aria-label="Theme mode">
              {THEME_OPTIONS.map((opt) => {
                const active = theme === opt.id;
                return (
                  <button
                    key={opt.id}
                    type="button"
                    aria-label={`${opt.label} theme`}
                    aria-pressed={active}
                    onClick={() => setTheme(opt.id)}
                    className={`rounded-lg border p-3 text-left transition-colors min-h-[44px] ${
                      active
                        ? 'border-action bg-action/10 ring-1 ring-action'
                        : 'border-edge bg-subtle hover:border-muted/50'
                    }`}
                  >
                    <div className="flex items-center justify-between gap-2 mb-1">
                      <span className="text-xs font-semibold text-ink">{opt.label}</span>
                      <span
                        className={`w-3.5 h-3.5 rounded-full border ${
                          opt.id === 'dark'
                            ? 'bg-slate-900 border-slate-600'
                            : opt.id === 'light'
                              ? 'bg-slate-50 border-slate-300'
                              : 'bg-gradient-to-r from-slate-100 to-slate-900 border-slate-400'
                        }`}
                      />
                    </div>
                    <p className="text-[11px] text-muted">{opt.hint}</p>
                  </button>
                );
              })}
            </div>
          </section>

          <hr className="border-edge" />

          {/* AI Provider, API Key & Models */}
          <form onSubmit={save} className="space-y-4">
            <div className="flex items-center justify-between">
              <div>
                <h3 className="text-sm font-semibold">AI Provider, API Key &amp; Models</h3>
                <p className="text-xs text-muted">Encrypted per-user API key override and live model selection.</p>
              </div>
              {settings?.is_custom && (
                <span className="font-mono text-[10px] px-2 py-0.5 rounded-full bg-action/10 text-action border border-action/20">
                  CUSTOM CONFIG
                </span>
              )}
            </div>

            <div>
              <label htmlFor="model-provider" className="block font-mono text-[11px] uppercase tracking-wider text-muted mb-1.5">
                PROVIDER
              </label>
              <select
                id="model-provider"
                value={provider}
                onChange={(e) => {
                  setProvider(e.target.value);
                  setModels([]);
                  setNotice('');
                }}
                className="w-full rounded-lg border border-edge bg-subtle text-ink px-3 py-2 font-mono text-xs min-h-[42px]"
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
                    {p.label} {p.requires_key ? (p.env_configured ? '· Server key ready' : '· API key needed') : '· Local'}
                  </option>
                ))}
              </select>
            </div>

            {activeMeta?.requires_key !== false && (
              <div>
                <div className="flex items-center justify-between mb-1.5">
                  <label htmlFor="model-api-key" className="font-mono text-[11px] uppercase tracking-wider text-muted">
                    API KEY {hasSavedCustomKey ? `(SAVED: ${settings?.key_hint})` : ''}
                  </label>
                  <div className="flex items-center gap-3">
                    {hasSavedCustomKey && (
                      <button
                        type="button"
                        onClick={() => setClearKey(true)}
                        className="font-mono text-[10px] text-muted underline hover:text-ink"
                      >
                        CLEAR SAVED KEY
                      </button>
                    )}
                    <button
                      type="button"
                      onClick={() => setShowKey((v) => !v)}
                      className="font-mono text-[10px] text-muted hover:text-ink"
                    >
                      {showKey ? 'HIDE' : 'SHOW'}
                    </button>
                  </div>
                </div>
                <div className="flex flex-wrap sm:flex-nowrap gap-2">
                  <input
                    id="model-api-key"
                    type={showKey ? 'text' : 'password'}
                    value={apiKey}
                    onChange={(e) => {
                      setApiKey(e.target.value);
                      if (clearKey) setClearKey(false);
                    }}
                    placeholder={
                      hasKeyAvailable
                        ? 'Enter new API key to replace active key…'
                        : 'Paste provider API key…'
                    }
                    className="flex-1 rounded-lg border border-edge bg-subtle text-ink px-3 py-2 font-mono text-xs min-h-[42px]"
                  />
                  <button
                    type="button"
                    onClick={() => void discover()}
                    disabled={discovering}
                    className="rounded-lg border border-edge bg-surface px-4 font-mono text-xs font-medium text-ink hover:bg-subtle min-h-[42px] disabled:opacity-50"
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
                className="rounded-lg border border-edge bg-surface px-4 font-mono text-xs font-medium text-ink hover:bg-subtle min-h-[42px] disabled:opacity-50"
              >
                {discovering ? 'FETCHING…' : 'FETCH MODELS'}
              </button>
            )}

            <ProgressBar label="FETCHING AVAILABLE MODELS" active={discovering} />

            {models.length > 0 && (
              <div>
                <label htmlFor="model-picker" className="block font-mono text-[11px] uppercase tracking-wider text-muted mb-1.5">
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
                  className="w-full rounded-lg border border-edge bg-subtle text-ink px-3 py-2 font-mono text-xs min-h-[42px]"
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
                <label htmlFor="chat-model-input" className="block font-mono text-[11px] uppercase tracking-wider text-muted mb-1.5">
                  CHAT MODEL
                </label>
                <input
                  id="chat-model-input"
                  value={chatModel}
                  onChange={(e) => setChatModel(e.target.value)}
                  required
                  className="w-full rounded-lg border border-edge bg-subtle text-ink px-3 py-2 font-mono text-xs min-h-[42px]"
                />
              </div>
              <div>
                <label htmlFor="fast-model-input" className="block font-mono text-[11px] uppercase tracking-wider text-muted mb-1.5">
                  FAST / REWRITE
                </label>
                <input
                  id="fast-model-input"
                  value={fastModel}
                  onChange={(e) => setFastModel(e.target.value)}
                  className="w-full rounded-lg border border-edge bg-subtle text-ink px-3 py-2 font-mono text-xs min-h-[42px]"
                />
              </div>
              <div>
                <label htmlFor="vision-model-input" className="block font-mono text-[11px] uppercase tracking-wider text-muted mb-1.5">
                  VISION OCR
                </label>
                <input
                  id="vision-model-input"
                  value={visionModel}
                  onChange={(e) => setVisionModel(e.target.value)}
                  className="w-full rounded-lg border border-edge bg-subtle text-ink px-3 py-2 font-mono text-xs min-h-[42px]"
                />
              </div>
            </div>

            {error && (
              <p className="rounded-lg border border-red-500/40 bg-red-500/10 p-3 font-mono text-xs text-red-700 dark:text-red-300">
                {error}
              </p>
            )}
            {notice && (
              <p className="rounded-lg border border-emerald-500/40 bg-emerald-500/10 p-3 font-mono text-xs text-emerald-700 dark:text-emerald-300">
                {notice}
              </p>
            )}

            <div className="flex flex-wrap gap-2.5 pt-1">
              <button
                type="submit"
                disabled={saving}
                className="flex-1 rounded-lg bg-action text-white px-5 font-mono text-xs font-semibold min-h-[44px] hover:opacity-95 disabled:opacity-50"
              >
                {saving ? 'SAVING…' : 'SAVE & APPLY'}
              </button>
              {settings?.is_custom && (
                <button
                  type="button"
                  onClick={() => void resetDefaults()}
                  disabled={saving}
                  className="rounded-lg border border-edge bg-subtle px-4 font-mono text-xs text-ink min-h-[44px] hover:bg-canvas"
                >
                  RESET DEFAULT
                </button>
              )}
            </div>
          </form>

          {(onOpenAuth || onOpenApi) && (
            <>
              <hr className="border-edge" />
              <div className="flex flex-wrap items-center justify-between gap-2 text-xs text-muted">
                <span>Account &amp; developer access</span>
                <div className="flex gap-2">
                  {onOpenApi && (
                    <button
                      type="button"
                      onClick={() => { onClose(); onOpenApi(); }}
                      className="rounded-lg border border-edge bg-subtle px-3 py-2 font-mono text-[11px] text-ink hover:bg-canvas"
                    >
                      DOCMIND API KEYS
                    </button>
                  )}
                  {onOpenAuth && (
                    <button
                      type="button"
                      onClick={() => { onClose(); onOpenAuth(); }}
                      className="rounded-lg border border-edge bg-subtle px-3 py-2 font-mono text-[11px] text-ink hover:bg-canvas"
                    >
                      ACCOUNT SIGN IN
                    </button>
                  )}
                </div>
              </div>
            </>
          )}
        </div>
      </div>
    </div>
  );
}
