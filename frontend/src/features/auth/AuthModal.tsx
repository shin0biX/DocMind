import { useEffect, useState } from 'react';
import { api } from '../../lib/api';

type Mode = 'login' | 'register' | 'forgot' | 'reset';

interface Props {
  open: boolean;
  onClose: () => void;
  onAuthChange: () => void;
  session?: { email: string | null; isGuest: boolean; verified?: boolean };
  initialResetToken?: string | null;
  initialNotice?: string;
  onResetTokenUsed?: () => void;
}

const PASSWORD_MIN_LENGTH = 8;

export default function AuthModal({
  open,
  onClose,
  onAuthChange,
  session,
  initialResetToken,
  initialNotice,
  onResetTokenUsed,
}: Props) {
  const [mode, setMode] = useState<Mode>(initialResetToken ? 'reset' : 'login');
  const [resetToken, setResetToken] = useState(initialResetToken ?? '');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [confirm, setConfirm] = useState('');
  const [error, setError] = useState('');
  const [notice, setNotice] = useState(initialNotice ?? '');
  const [busy, setBusy] = useState(false);
  const [confirmDelete, setConfirmDelete] = useState(false);
  const signedIn = Boolean(session && !session.isGuest && session.email);
  const verified = Boolean(session?.verified);

  useEffect(() => {
    if (initialResetToken) {
      setResetToken(initialResetToken);
      setMode('reset');
      setError('');
    }
  }, [initialResetToken]);

  useEffect(() => {
    if (initialNotice) setNotice(initialNotice);
  }, [initialNotice]);

  if (!open) return null;

  const finish = (accessToken: string) => {
    localStorage.setItem('dm_access', accessToken);
    setPassword('');
    setConfirm('');
    onAuthChange();
    onClose();
  };

  const submitCredentials = async (e: React.FormEvent) => {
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
      finish(res.access_token);
    } catch (err: any) {
      setError(err?.message ?? 'AUTHENTICATION FAILED');
    } finally {
      setBusy(false);
    }
  };

  const submitForgot = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    setNotice('');
    setBusy(true);
    try {
      const res = await api<{ reset_token?: string | null }>('/auth/password/forgot', {
        method: 'POST',
        body: JSON.stringify({ email }),
      });
      if (res.reset_token) {
        setResetToken(res.reset_token);
        setMode('reset');
        setNotice('RESET LINK READY · CHOOSE A NEW PASSWORD BELOW');
      } else {
        setNotice('IF THAT EMAIL HAS AN ACCOUNT, A RESET LINK WAS SENT.');
      }
    } catch (err: any) {
      setError(err?.message ?? 'COULD NOT START A RESET');
    } finally {
      setBusy(false);
    }
  };

  const submitReset = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    if (password.length < PASSWORD_MIN_LENGTH) {
      setError(`PASSWORD MUST BE AT LEAST ${PASSWORD_MIN_LENGTH} CHARACTERS`);
      return;
    }
    if (password !== confirm) {
      setError('PASSWORDS DO NOT MATCH');
      return;
    }
    setBusy(true);
    try {
      const res = await api<{ access_token: string }>('/auth/password/reset', {
        method: 'POST',
        body: JSON.stringify({ token: resetToken, password }),
      });
      setResetToken('');
      onResetTokenUsed?.();
      finish(res.access_token);
    } catch (err: any) {
      setError(err?.message ?? 'COULD NOT RESET THE PASSWORD');
    } finally {
      setBusy(false);
    }
  };

  const requestVerification = async () => {
    setBusy(true);
    setError('');
    setNotice('');
    try {
      const res = await api<{ already_verified?: boolean; sent?: boolean }>(
        '/auth/verify/request',
        { method: 'POST' }
      );
      if (res.already_verified) setNotice('THIS EMAIL IS ALREADY VERIFIED');
      else if (res.sent) setNotice('CHECK YOUR INBOX FOR THE VERIFICATION LINK');
      else setNotice('EMAIL DELIVERY IS NOT CONFIGURED ON THIS SERVER YET');
    } catch (err: any) {
      setError(err?.message ?? 'COULD NOT SEND THE VERIFICATION EMAIL');
    } finally {
      setBusy(false);
    }
  };

  const exportData = async () => {
    setBusy(true);
    setError('');
    setNotice('');
    try {
      const token = localStorage.getItem('dm_access');
      const res = await fetch('/api/v1/auth/me/export', {
        headers: token ? { Authorization: `Bearer ${token}` } : undefined,
      });
      if (!res.ok) throw new Error('EXPORT FAILED');
      const blob = await res.blob();
      const url = URL.createObjectURL(blob);
      const link = document.createElement('a');
      link.href = url;
      link.download = 'docmind-account-export.json';
      document.body.appendChild(link);
      link.click();
      link.remove();
      URL.revokeObjectURL(url);
      setNotice('EXPORT DOWNLOADED · DOCUMENT FILES ARE NOT INCLUDED, ONLY THEIR DETAILS');
    } catch (err: any) {
      setError(err?.message ?? 'COULD NOT EXPORT YOUR DATA');
    } finally {
      setBusy(false);
    }
  };

  const deleteAccount = async () => {
    setBusy(true);
    setError('');
    try {
      await api('/auth/me', { method: 'DELETE' });
      setConfirmDelete(false);
      await startFreshGuest();
    } catch (err: any) {
      setError(err?.message ?? 'COULD NOT DELETE THE ACCOUNT');
    } finally {
      setBusy(false);
    }
  };

  const resetSession = async () => {
    setBusy(true);
    setError('');
    try {
      await api('/auth/logout', { method: 'POST' });
      await startFreshGuest();
    } catch (err: any) {
      setError(err?.message ?? 'COULD NOT START A NEW SESSION');
    } finally {
      setBusy(false);
    }
  };

  const startFreshGuest = async () => {
    try {
      localStorage.removeItem('dm_access');
      const res = await api<{ access_token: string }>('/auth/guest', { method: 'POST' });
      localStorage.setItem('dm_access', res.access_token);
      setEmail('');
      setPassword('');
      setConfirm('');
      setMode('login');
      onAuthChange();
      onClose();
    } catch (err: any) {
      setError(err?.message ?? 'COULD NOT START A NEW SESSION');
    }
  };

  const errorBlock = error && (
    <p className="rounded-lg border border-danger-edge bg-danger-bg text-danger-ink p-2.5 font-mono text-xs">
      {error}
    </p>
  );
  const noticeBlock = notice && (
    <p className="rounded-lg border border-success-edge bg-success-bg text-success-ink p-2.5 font-mono text-xs">
      {notice}
    </p>
  );
  const inputClass =
    'w-full rounded-lg border border-edge bg-subtle text-ink px-3 py-2 font-mono text-base sm:text-sm min-h-[42px]';
  const labelClass =
    'block font-mono text-[11px] uppercase tracking-wider text-muted mb-1.5';

  return (
    <div className="fixed inset-0 z-50 bg-slate-950/50 backdrop-blur-[1px] flex items-center justify-center p-4" onClick={onClose}>
      <div
        role="dialog"
        aria-label="Account"
        className="w-full max-w-md max-h-[92dvh] overflow-y-auto bg-surface text-ink border border-edge rounded-xl shadow-sheet p-6"
        onClick={(e) => e.stopPropagation()}
      >
        <div className="flex justify-between items-center mb-5">
          <h2 className="text-lg font-semibold tracking-tight">
            {mode === 'reset' ? 'NEW PASSWORD' : mode === 'forgot' ? 'RESET PASSWORD' : 'ACCOUNT'}
          </h2>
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
              <p className={`font-mono text-[10px] uppercase tracking-wider mt-3 ${verified ? 'text-success-ink' : 'text-warn-ink'}`}>
                {verified ? 'EMAIL VERIFIED' : 'EMAIL NOT VERIFIED'}
              </p>
            </div>
            {noticeBlock}
            {errorBlock}
            {!verified && (
              <button
                type="button"
                onClick={() => void requestVerification()}
                disabled={busy}
                className="w-full rounded-lg border border-edge bg-subtle text-ink font-mono text-xs min-h-[42px] hover:bg-canvas disabled:opacity-60"
              >
                {busy ? 'WORKING…' : 'VERIFY EMAIL'}
              </button>
            )}
            <button
              type="button"
              onClick={() => void exportData()}
              disabled={busy}
              className="w-full rounded-lg border border-edge bg-subtle text-ink font-mono text-xs min-h-[42px] hover:bg-canvas disabled:opacity-60"
            >
              EXPORT MY DATA
            </button>
            {confirmDelete ? (
              <div className="space-y-2 rounded-lg border border-danger-edge bg-danger-bg p-3">
                <p className="font-mono text-[10px] uppercase tracking-wider text-danger-ink">
                  DELETES EVERY DOCUMENT, CHAT, EXTRACTION AND THE ACCOUNT. CANNOT BE UNDONE.
                </p>
                <button
                  type="button"
                  onClick={() => void deleteAccount()}
                  disabled={busy}
                  className="w-full rounded-lg bg-danger-ink text-white font-mono text-xs font-semibold min-h-[42px] disabled:opacity-60"
                >
                  {busy ? 'DELETING…' : 'DELETE EVERYTHING'}
                </button>
                <button
                  type="button"
                  onClick={() => setConfirmDelete(false)}
                  disabled={busy}
                  className="w-full rounded-lg border border-edge bg-surface text-muted font-mono text-xs min-h-[42px]"
                >
                  KEEP MY ACCOUNT
                </button>
              </div>
            ) : (
              <button
                type="button"
                onClick={() => setConfirmDelete(true)}
                disabled={busy}
                className="w-full rounded-lg border border-danger-edge text-danger-ink font-mono text-xs min-h-[42px] hover:bg-danger-bg disabled:opacity-60"
              >
                DELETE ACCOUNT
              </button>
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
        ) : mode === 'forgot' ? (
          <form onSubmit={submitForgot} className="space-y-4">
            <p className="text-xs text-muted leading-relaxed">
              Enter the email on the account and we will start a password reset.
            </p>
            <div>
              <label htmlFor="auth-email" className={labelClass}>
                EMAIL
              </label>
              <input
                id="auth-email"
                type="email"
                required
                autoComplete="email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                className={inputClass}
              />
            </div>
            {noticeBlock}
            {errorBlock}
            <button
              type="submit"
              disabled={busy}
              className="w-full rounded-lg bg-action text-white font-mono text-xs font-semibold min-h-[42px] hover:opacity-95 disabled:opacity-60"
            >
              {busy ? 'WORKING…' : 'SEND RESET LINK'}
            </button>
            <button
              type="button"
              onClick={() => {
                setMode('login');
                setError('');
                setNotice('');
              }}
              className="w-full rounded-lg border border-edge bg-subtle text-muted hover:text-ink font-mono text-xs min-h-[42px]"
            >
              BACK TO SIGN IN
            </button>
          </form>
        ) : mode === 'reset' ? (
          <form onSubmit={submitReset} className="space-y-4">
            {noticeBlock}
            <div>
              <label htmlFor="auth-password" className={labelClass}>
                NEW PASSWORD
              </label>
              <input
                id="auth-password"
                type="password"
                required
                minLength={PASSWORD_MIN_LENGTH}
                autoComplete="new-password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                className={inputClass}
              />
            </div>
            <div>
              <label htmlFor="auth-confirm" className={labelClass}>
                CONFIRM NEW PASSWORD
              </label>
              <input
                id="auth-confirm"
                type="password"
                required
                minLength={PASSWORD_MIN_LENGTH}
                autoComplete="new-password"
                value={confirm}
                onChange={(e) => setConfirm(e.target.value)}
                className={inputClass}
              />
            </div>
            {errorBlock}
            <button
              type="submit"
              disabled={busy}
              className="w-full rounded-lg bg-action text-white font-mono text-xs font-semibold min-h-[42px] hover:opacity-95 disabled:opacity-60"
            >
              {busy ? 'WORKING…' : 'SET NEW PASSWORD'}
            </button>
            <button
              type="button"
              onClick={() => {
                setMode('login');
                setError('');
                setNotice('');
              }}
              className="w-full rounded-lg border border-edge bg-subtle text-muted hover:text-ink font-mono text-xs min-h-[42px]"
            >
              BACK TO SIGN IN
            </button>
          </form>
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
                    setNotice('');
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
            <form onSubmit={submitCredentials} className="space-y-4">
              <div>
                <label htmlFor="auth-email" className={labelClass}>
                  EMAIL
                </label>
                <input
                  id="auth-email"
                  type="email"
                  required
                  autoComplete="email"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  className={inputClass}
                />
              </div>
              <div>
                <label htmlFor="auth-password" className={labelClass}>
                  PASSWORD
                </label>
                <input
                  id="auth-password"
                  type="password"
                  required
                  minLength={mode === 'register' ? PASSWORD_MIN_LENGTH : 4}
                  autoComplete={mode === 'register' ? 'new-password' : 'current-password'}
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  className={inputClass}
                />
              </div>
              {noticeBlock}
              {errorBlock}
              <button
                type="submit"
                disabled={busy}
                className="w-full rounded-lg bg-action text-white font-mono text-xs font-semibold min-h-[42px] hover:opacity-95 disabled:opacity-60"
              >
                {busy ? 'WORKING…' : (mode === 'login' ? 'SIGN IN' : 'CREATE ACCOUNT')}
              </button>
            </form>
            <div className="mt-3 flex items-center justify-between gap-2">
              <p className="text-[11px] leading-relaxed text-muted">
                {mode === 'register'
                  ? 'Creating an account keeps the files you uploaded in this guest session.'
                  : 'Guest files stay in this browser session until you sign in or it expires.'}
              </p>
              {mode === 'login' && (
                <button
                  type="button"
                  onClick={() => {
                    setMode('forgot');
                    setError('');
                    setNotice('');
                  }}
                  className="shrink-0 font-mono text-[11px] text-action underline underline-offset-2 min-h-[32px]"
                >
                  FORGOT PASSWORD?
                </button>
              )}
            </div>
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
