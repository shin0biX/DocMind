export async function api(path, init) {
    const token = localStorage.getItem('dm_access');
    const res = await fetch(`/api/v1${path}`, {
        ...init,
        headers: {
            ...(init?.body ? { 'Content-Type': 'application/json' } : {}),
            ...(token ? { Authorization: `Bearer ${token}` } : {}),
            ...init?.headers,
        },
    });
    if (!res.ok)
        throw new Error(`API ${res.status}`);
    return res.json();
}
export const health = () => fetch('/healthz').then((r) => r.json());
