import { useState } from 'react';
import { api } from '../../lib/api';

interface Props {
  open: boolean;
  onClose: () => void;
  onAuthChange: () => void;
}

export default function AuthModal({ open, onClose, onAuthChange }: Props) {
  const [mode, setMode] = useState<'login' | 'register'>('login');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);

  if (!open) return null;

  const submit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    setBusy(true);
    try {
      if (mode === 'register') {
        await api('/auth/register', {
          method: 'POST',
          body: JSON.stringify({ email, password }),
        });
      }
      const res = await api<{ access_token: string }>('/auth/login', {
        method: 'POST',
        body: JSON.stringify({ email, password }),
      });
      localStorage.setItem('dm_access', res.access_token);
      onAuthChange();
      onClose();
    } catch (err: any) {
      setError(err?.message ?? 'AUTHENTICATION FAILED');
    } finally {
      setBusy(false);
    }
  };

  const resetGuest = async () => {
    setBusy(true);
    setError('');
    try {
      await api('/auth/logout', { method: 'POST' });
      const res = await api<{ access_token: string }>('/auth/guest', { method: 'POST' });
      localStorage.setItem('dm_access', res.access_token);
      onAuthChange();
      onClose();
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="fixed inset-0 z-50 bg-slate-950/50 backdrop-blur-[1px] flex items-center justify-center p-4" onClick={onClose}>
      <div
        role="dialog"
        aria-label="Account"
        className="w-full max-w-md bg-surface text-ink border border-edge rounded-xl shadow-sheet p-6"
        onClick={(e) => e.stopPropagation()}
      >
        <div className="flex justify-between items-center mb-5">
          <h2 className="text-lg font-semibold tracking-tight">ACCOUNT</h2>
          <button
            type="button"
            onClick={onClose}
            aria-label="Close account"
            className="w-9 h-9 rounded-lg border border-edge bg-subtle hover:bg-canvas font-mono text-muted hover:text-ink"
          >
            ×
          </button>
        </div>
        <div className="flex gap-1.5 mb-5 rounded-lg bg-subtle border border-edge p-1">
          {(['login', 'register'] as const).map((m) => (
            <button
              key={m}
              type="button"
              onClick={() => setMode(m)}
              className={`flex-1 min-h-[38px] rounded-md font-mono text-xs uppercase transition-colors ${
                mode === m
                  ? 'bg-surface text-ink font-semibold shadow-soft border border-edge'
                  : 'text-muted hover:text-ink'
              }`}
            >
              {m === 'login' ? 'SIGN IN' : 'REGISTER'}
            </button>
          ))}
        </div>
        <form onSubmit={submit} className="space-y-4">
          <div>
            <label htmlFor="auth-email" className="block font-mono text-[11px] uppercase tracking-wider text-muted mb-1.5">
              EMAIL
            </label>
            <input
              id="auth-email"
              type="email"
              required
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              className="w-full rounded-lg border border-edge bg-subtle text-ink px-3 py-2 font-mono text-sm min-h-[42px]"
            />
          </div>
          <div>
            <label htmlFor="auth-password" className="block font-mono text-[11px] uppercase tracking-wider text-muted mb-1.5">
              PASSWORD
            </label>
            <input
              id="auth-password"
              type="password"
              required
              minLength={4}
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              className="w-full rounded-lg border border-edge bg-subtle text-ink px-3 py-2 font-mono text-sm min-h-[42px]"
            />
          </div>
          {error && (
            <p className="rounded-lg border border-red-500/40 bg-red-500/10 text-red-700 dark:text-red-300 p-2.5 font-mono text-xs">
              {error}
            </p>
          )}
          <button
            type="submit"
            disabled={busy}
            className="w-full rounded-lg bg-action text-white font-mono text-xs font-semibold min-h-[42px] hover:opacity-95"
          >
            {busy ? 'WORKING…' : (mode === 'login' ? 'SIGN IN' : 'CREATE ACCOUNT')}
          </button>
        </form>
        <button
          type="button"
          onClick={() => void resetGuest()}
          disabled={busy}
          className="w-full mt-3 rounded-lg border border-edge bg-subtle text-muted hover:text-ink font-mono text-xs min-h-[42px]"
        >
          SWITCH TO NEW GUEST SESSION
        </button>
      </div>
    </div>
  );
}
