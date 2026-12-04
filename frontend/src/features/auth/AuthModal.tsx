import { useState } from 'react';
import { api } from '../../lib/api';

interface Props {
  open: boolean;
  onClose: () => void;
  onAuthChange: () => void;
  session?: { email: string | null; isGuest: boolean };
}

export default function AuthModal({ open, onClose, onAuthChange, session }: Props) {
  const [mode, setMode] = useState<'login' | 'register'>('login');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [notice, setNotice] = useState('');
  const [busy, setBusy] = useState(false);
  const signedIn = Boolean(session && !session.isGuest && session.email);

  if (!open) return null;

  const submit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    setNotice('');
    setBusy(true);
    try {
      if (mode === 'register') {
        const created = await api<{ claimed?: Record<string, number> }>('/auth/register', {
          method: 'POST',
          body: JSON.stringify({ email, password }),
        });
        const moved = created?.claimed?.documents ?? 0;
        if (moved > 0) {
          setNotice(`ACCOUNT CREATED · ${moved} UPLOADED FILE${moved === 1 ? '' : 'S'} MOVED TO IT`);
        }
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

  const resetSession = async () => {
    setBusy(true);
    setError('');
    try {
      await api('/auth/logout', { method: 'POST' });
      localStorage.removeItem('dm_access');
      const res = await api<{ access_token: string }>('/auth/guest', { method: 'POST' });
      localStorage.setItem('dm_access', res.access_token);
      setEmail('');
      setPassword('');
      setMode('login');
      onAuthChange();
      onClose();
    } catch (err: any) {
      setError(err?.message ?? 'COULD NOT START A NEW SESSION');
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="fixed inset-0 z-50 bg-slate-950/50 backdrop-blur-[1px] flex items-center justify-center p-4" onClick={onClose}>
      <div
        role="dialog"
        aria-label="Account"
        className="w-full max-w-md max-h-[92dvh] overflow-y-auto bg-surface text-ink border border-edge rounded-xl shadow-sheet p-6"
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

        {signedIn ? (
          <div className="space-y-4">
            <div className="rounded-lg border border-edge bg-subtle p-4">
              <p className="font-mono text-[10px] uppercase tracking-wider text-muted">SIGNED IN AS</p>
              <p className="font-mono text-sm text-ink break-all mt-1">{session?.email}</p>
              <p className="text-xs text-muted mt-2">
                Uploads, conversations and extractions belong to this account and survive signing out.
              </p>
            </div>
            {notice && (
              <p className="rounded-lg border border-success-edge bg-success-bg text-success-ink p-2.5 font-mono text-xs">
                {notice}
              </p>
            )}
            {error && (
              <p className="rounded-lg border border-danger-edge bg-danger-bg text-danger-ink p-2.5 font-mono text-xs">
                {error}
              </p>
            )}
            <button
              type="button"
              onClick={() => void resetSession()}
              disabled={busy}
              className="w-full rounded-lg bg-action text-white font-mono text-xs font-semibold min-h-[42px] hover:opacity-95 disabled:opacity-60"
            >
              {busy ? 'WORKING…' : 'SIGN OUT'}
            </button>
            <p className="font-mono text-[10px] uppercase tracking-wider text-muted text-center">
              SIGNING OUT STARTS A NEW GUEST SESSION
            </p>
          </div>
        ) : (
          <>
            <div className="flex gap-1.5 mb-5 rounded-lg bg-subtle border border-edge p-1">
              {(['login', 'register'] as const).map((m) => (
                <button
                  key={m}
                  type="button"
                  onClick={() => {
                    setMode(m);
                    setError('');
                  }}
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
                  autoComplete="email"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  className="w-full rounded-lg border border-edge bg-subtle text-ink px-3 py-2 font-mono text-base sm:text-sm min-h-[42px]"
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
                  autoComplete={mode === 'register' ? 'new-password' : 'current-password'}
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  className="w-full rounded-lg border border-edge bg-subtle text-ink px-3 py-2 font-mono text-base sm:text-sm min-h-[42px]"
                />
              </div>
              {notice && (
                <p className="rounded-lg border border-success-edge bg-success-bg text-success-ink p-2.5 font-mono text-xs">
                  {notice}
                </p>
              )}
              {error && (
                <p className="rounded-lg border border-danger-edge bg-danger-bg text-danger-ink p-2.5 font-mono text-xs">
                  {error}
                </p>
              )}
              <button
                type="submit"
                disabled={busy}
                className="w-full rounded-lg bg-action text-white font-mono text-xs font-semibold min-h-[42px] hover:opacity-95 disabled:opacity-60"
              >
                {busy ? 'WORKING…' : (mode === 'login' ? 'SIGN IN' : 'CREATE ACCOUNT')}
              </button>
            </form>
            <p className="mt-3 text-[11px] leading-relaxed text-muted">
              {mode === 'register'
                ? 'Creating an account keeps the files you uploaded in this guest session.'
                : 'Guest files stay in this browser session until you sign in or it expires.'}
            </p>
            <button
              type="button"
              onClick={() => void resetSession()}
              disabled={busy}
              className="w-full mt-3 rounded-lg border border-edge bg-subtle text-muted hover:text-ink font-mono text-xs min-h-[42px]"
            >
              START A FRESH GUEST SESSION
            </button>
          </>
        )}
      </div>
    </div>
  );
}
