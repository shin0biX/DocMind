function getAccessToken(): string | null {
  try {
    return typeof localStorage !== 'undefined' && typeof localStorage.getItem === 'function'
      ? localStorage.getItem('dm_access')
      : null;
  } catch {
    return null;
  }
}

function setAccessToken(token: string): void {
  try {
    if (typeof localStorage !== 'undefined' && typeof localStorage.setItem === 'function') {
      localStorage.setItem('dm_access', token);
    }
  } catch {
    // ignore storage restrictions
  }
}

// The refresh cookie is httpOnly, so the readable half of the double-submit pair
// is this cookie. The server compares the header against the cookie it issued.
function csrfToken(): string | null {
  try {
    if (typeof document === 'undefined') return null;
    const match = document.cookie.match(/(?:^|;\s*)csrf_token=([^;]*)/);
    return match ? decodeURIComponent(match[1]) : null;
  } catch {
    return null;
  }
}

// Refresh with the httpOnly refresh cookie so the same user (and their documents)
// survive access-token expiry. Only fall back to a brand-new guest with no session.
async function refreshGuestToken(): Promise<string> {
  const csrf = csrfToken();
  const refreshed = await fetch('/api/v1/auth/refresh', {
    method: 'POST',
    headers: csrf ? { 'X-CSRF-Token': csrf } : {},
  });
  if (refreshed.ok) {
    const data = await refreshed.json() as { access_token: string };
    setAccessToken(data.access_token);
    return data.access_token;
  }
  const res = await fetch('/api/v1/auth/guest', { method: 'POST' });
  if (!res.ok) throw new Error('Guest session failed');
  const data = await res.json() as { access_token: string };
  setAccessToken(data.access_token);
  return data.access_token;
}

export { refreshGuestToken };

async function readErrorMessage(res: Response): Promise<string> {
  try {
    const body = await res.json() as { error?: { message?: string }; detail?: string };
    if (body?.error?.message) return body.error.message;
    if (typeof body?.detail === 'string') return body.detail;
  } catch {
    // ignore non-JSON error bodies
  }
  return `API ${res.status}`;
}

export async function api<T>(path: string, init?: RequestInit, retry = true): Promise<T> {
  const token = getAccessToken();
  const isFormData = init?.body instanceof FormData;
  const csrf = csrfToken();
  const res = await fetch(`/api/v1${path}`, {
    ...init,
    headers: {
      ...(init?.body && !isFormData ? { 'Content-Type': 'application/json' } : {}),
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
      ...(csrf ? { 'X-CSRF-Token': csrf } : {}),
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

  if (!res.ok) throw new Error(await readErrorMessage(res));
  return res.json() as Promise<T>;
}

export async function apiText(path: string): Promise<string> {
  const token = getAccessToken();
  const res = await fetch(`/api/v1${path}`, {
    headers: token ? { Authorization: `Bearer ${token}` } : {},
  });
  if (res.status === 401) {
    const fresh = await refreshGuestToken();
    const retry = await fetch(`/api/v1${path}`, {
      headers: { Authorization: `Bearer ${fresh}` },
    });
    if (!retry.ok) throw new Error(await readErrorMessage(retry));
    return retry.text();
  }
  if (!res.ok) throw new Error(await readErrorMessage(res));
  return res.text();
}

export async function apiBlob(path: string, init?: RequestInit): Promise<Blob> {
  const token = getAccessToken();
  const hasJsonBody = typeof init?.body === 'string';
  const buildHeaders = (authToken: string | null) => ({
    ...(hasJsonBody ? { 'Content-Type': 'application/json' } : {}),
    ...(authToken ? { Authorization: `Bearer ${authToken}` } : {}),
    ...init?.headers,
  });
  const res = await fetch(`/api/v1${path}`, {
    ...init,
    headers: buildHeaders(token),
  });
  if (res.status === 401) {
    const fresh = await refreshGuestToken();
    const retry = await fetch(`/api/v1${path}`, {
      ...init,
      headers: buildHeaders(fresh),
    });
    if (!retry.ok) throw new Error(await readErrorMessage(retry));
    return retry.blob();
  }
  if (!res.ok) throw new Error(await readErrorMessage(res));
  return res.blob();
}

export const health = () => fetch('/healthz').then((r) => r.json());
