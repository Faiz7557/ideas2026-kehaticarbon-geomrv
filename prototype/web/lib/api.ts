// API access. Server components call FastAPI directly with the user's cookie forwarded;
// client components call the same-origin rewrite /api/v1/... (TRD §9).
export interface ApiErrorBody {
  error: { code: string; message_id: string; message_en: string };
}

export class ApiError extends Error {
  constructor(public status: number, public body: ApiErrorBody["error"]) {
    super(body.message_en);
  }
}

export interface Me {
  id: string;
  login: string;
  display_name: string;
  role: Role;
  is_demo: boolean;
  title_id: string;
  title_en: string;
}

export type Role = "perencana" | "lahan" | "hsse" | "manajer" | "verifikator" | "admin";

async function parse<T>(res: Response): Promise<T> {
  const body = await res.json().catch(() => null);
  if (!res.ok) {
    const err = body?.error ?? { code: "http_error", message_id: `Galat ${res.status}`, message_en: `Error ${res.status}` };
    throw new ApiError(res.status, err);
  }
  return body as T;
}

/** Client-side call through the /api rewrite. */
export async function api<T>(path: string, init?: RequestInit & { json?: unknown }): Promise<T> {
  const { json, ...rest } = init ?? {};
  const res = await fetch(`/api${path}`, {
    ...rest,
    credentials: "same-origin",
    headers: { ...(json !== undefined ? { "content-type": "application/json" } : {}), ...rest.headers },
    body: json !== undefined ? JSON.stringify(json) : rest.body,
  });
  return parse<T>(res);
}

/** Server-side call; pass the incoming Cookie header so the API sees the session. */
export async function apiServer<T>(path: string, cookie: string): Promise<T> {
  const base = process.env.API_URL ?? "http://localhost:8000";
  const res = await fetch(`${base}${path}`, { headers: { cookie }, cache: "no-store" });
  return parse<T>(res);
}
