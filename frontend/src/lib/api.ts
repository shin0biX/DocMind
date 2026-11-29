// Refresh with the httpOnly refresh cookie so the same user (and their documents)
// survive access-token expiry. Only fall back to a brand-new guest with no session.
async function refreshGuestToken(): Promise<string> {
  const refreshed = await fetch('/api/v1/auth/refresh', { method: 'POST' });
  if (refreshed.ok) {
    const data = await refreshed.json() as { access_token: string };
    localStorage.setItem('dm_access', data.access_token);
    return data.access_token;
  }
  const res = await fetch('/api/v1/auth/guest', { method: 'POST' });
  if (!res.ok) throw new Error('Guest session failed');
  const data = await res.json() as { access_token: string };
  localStorage.setItem('dm_access', data.access_token);
  return data.access_token;
}

export { refreshGuestToken };

export async function api<T>(path: string, init?: RequestInit, retry = true): Promise<T> {
  const token = localStorage.getItem('dm_access');
  const isFormData = init?.body instanceof FormData;
  const res = await fetch(`/api/v1${path}`, {
    ...init,
    headers: {
      ...(init?.body && !isFormData ? { 'Content-Type': 'application/json' } : {}),
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
      ...init?.headers,
    },
  });

  if (res.status === 401 && retry) {
    const fresh = await refreshGuestToken();
    return api<T>(path, {
      ...init,
      headers: {
        ...init?.headers,
        Authorization: `Bearer ${fresh}`,
      },
    }, false);
  }

  if (!res.ok) throw new Error(`API ${res.status}`);
  return res.json() as Promise<T>;
}

export const health = () => fetch('/healthz').then((r) => r.json());
