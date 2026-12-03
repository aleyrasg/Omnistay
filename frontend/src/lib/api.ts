/**
 * Cliente mínimo de la API. En desarrollo Vite redirige /api a localhost:8000;
 * en pruebas y producción VITE_API_URL apunta al dominio de la API (Caddy).
 * Los tipos de cada endpoint se generan con `npm run gen:api` (OpenAPI → src/api/schema.d.ts).
 */
const BASE_URL = import.meta.env.VITE_API_URL ?? "/api";

export async function api<T>(path: string, init: RequestInit = {}): Promise<T> {
  const token = localStorage.getItem("token");
  const res = await fetch(`${BASE_URL}${path}`, {
    ...init,
    headers: {
      "Content-Type": "application/json",
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
      ...init.headers,
    },
  });
  if (!res.ok) throw new Error(`${res.status} ${res.statusText}`);
  return res.json() as Promise<T>;
}
