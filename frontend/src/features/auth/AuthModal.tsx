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
    <div className="fixed inset-0 z-50 bg-ink/80 flex items-center justify-center p-4" onClick={onClose}>
      <div
        role="dialog"
        aria-label="Account"
        className="w-full max-w-md bg-surface border-3 border-ink shadow-[8px_8px_0_#111] p-6"
        onClick={(e) => e.stopPropagation()}
      >
        <div className="flex justify-between items-center mb-5">
          <h2 className="text-2xl font-bold">ACCOUNT</h2>
          <button onClick={onClose} aria-label="Close account" className="w-11 h-11 border-2 border-ink font-mono">×</button>
        </div>
        <div className="flex gap-2 mb-5">
          {(['login', 'register'] as const).map((m) => (
            <button
              key={m}
              type="button"
              onClick={() => setMode(m)}
              className={`flex-1 min-h-[44px] border-2 border-ink font-mono text-xs uppercase ${mode === m ? 'bg-ink text-bone' : 'bg-paper'}`}
            >
              {m === 'login' ? 'SIGN IN' : 'REGISTER'}
            </button>
          ))}
        </div>
        <form onSubmit={submit} className="space-y-4">
          <div>
            <label htmlFor="auth-email" className="block font-mono text-xs uppercase mb-1">EMAIL</label>
            <input
              id="auth-email"
              type="email"
              required
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              className="w-full border-2 border-ink bg-paper px-3 py-2 font-mono text-sm min-h-[44px]"
            />
          </div>
          <div>
            <label htmlFor="auth-password" className="block font-mono text-xs uppercase mb-1">PASSWORD</label>
            <input
              id="auth-password"
              type="password"
              required
              minLength={4}
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              className="w-full border-2 border-ink bg-paper px-3 py-2 font-mono text-sm min-h-[44px]"
            />
          </div>
          {error && <p className="border-2 border-ink bg-evidence p-2 font-mono text-xs">{error}</p>}
          <button
            type="submit"
            disabled={busy}
            className="w-full bg-action text-white font-mono font-bold min-h-[44px]"
          >
            {busy ? 'WORKING…' : (mode === 'login' ? 'SIGN IN' : 'CREATE ACCOUNT')}
          </button>
        </form>
        <button
          type="button"
          onClick={() => void resetGuest()}
          disabled={busy}
          className="w-full mt-4 border-2 border-ink bg-paper font-mono text-xs min-h-[44px] hover:bg-evidence"
        >
          SWITCH TO NEW GUEST SESSION
        </button>
      </div>
    </div>
  );
}
