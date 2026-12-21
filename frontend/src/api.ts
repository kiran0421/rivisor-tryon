// All URLs are resolved relative to the page, so the app works under any base path / proxy.
export const url = (path: string) => new URL(path, document.baseURI).toString();

export const wsUrl = (path: string) => {
  const u = new URL(path, document.baseURI);
  u.protocol = u.protocol === "https:" ? "wss:" : "ws:";
  return u.toString();
};

export type Garment = {
  id: string; name: string; category: string; image_url: string; description: string;
  colours: string[]; sizes: string[]; variants: { sku: string; size?: string }[];
};

export type Bootstrap = {
  session_token: string; expires_in: number; session_id: string; merchant_name: string;
  garment: Garment | null; variant: string | null;
};

export async function api<T>(path: string, token: string | null, init: RequestInit = {}): Promise<T> {
  const res = await fetch(url(path), {
    ...init,
    headers: { "content-type": "application/json", ...(token ? { authorization: `Bearer ${token}` } : {}) },
  });
  const body = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(body.detail || `HTTP ${res.status}`);
  return body as T;
}
