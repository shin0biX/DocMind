async function refreshGuestToken() {
    const res = await fetch('/api/v1/auth/guest', { method: 'POST' });
    if (!res.ok)
        throw new Error('Guest session failed');
    const data = await res.json();
    localStorage.setItem('dm_access', data.access_token);
    return data.access_token;
}
export { refreshGuestToken };
export async function api(path, init, retry = true) {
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
        return api(path, {
            ...init,
            headers: {
                ...init?.headers,
                Authorization: `Bearer ${fresh}`,
            },
        }, false);
    }
    if (!res.ok)
        throw new Error(`API ${res.status}`);
    return res.json();
}
export const health = () => fetch('/healthz').then((r) => r.json());
