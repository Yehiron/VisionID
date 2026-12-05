/**
 * Cliente HTTP de SARA.
 * - Las cookies (sesión HttpOnly y CSRF) viajan solas: mismo origen + credentials.
 * - En métodos que modifican se envía la cabecera X-CSRF-Token (double-submit, ADR-0002).
 * - Los errores llegan como Problem Details (RFC 9457).
 */

export interface Problem {
  type: string;
  title: string;
  status: number;
  detail?: string;
  /** Códigos de regla incumplida en la política de contraseña (nunca la contraseña). */
  violations?: string[];
}

export class ApiError extends Error {
  readonly status: number;
  readonly problem: Problem | null;
  readonly retryAfter: number | null;

  constructor(status: number, problem: Problem | null, retryAfter: number | null) {
    super(problem?.title ?? `Error ${status}`);
    this.status = status;
    this.problem = problem;
    this.retryAfter = retryAfter;
  }
}

const UNSAFE = new Set(["POST", "PUT", "PATCH", "DELETE"]);
const CSRF_COOKIES = ["__Host-sara_csrf", "sara_csrf"];

function readCookie(name: string): string | null {
  for (const part of document.cookie.split(";")) {
    const [key, ...rest] = part.trim().split("=");
    if (key === name) return decodeURIComponent(rest.join("="));
  }
  return null;
}

function csrfFromCookie(): string | null {
  for (const name of CSRF_COOKIES) {
    const value = readCookie(name);
    if (value) return value;
  }
  return null;
}

async function ensureCsrf(): Promise<string> {
  const existing = csrfFromCookie();
  if (existing) return existing;
  const response = await fetch("/api/v1/auth/csrf", { credentials: "same-origin" });
  const body = (await response.json()) as { csrf_token: string };
  return body.csrf_token;
}

export async function apiFetch<T>(path: string, init: RequestInit = {}): Promise<T> {
  const method = (init.method ?? "GET").toUpperCase();
  const headers = new Headers(init.headers);
  headers.set("Accept", "application/json");
  if (init.body !== undefined) headers.set("Content-Type", "application/json");
  if (UNSAFE.has(method)) headers.set("X-CSRF-Token", await ensureCsrf());

  const response = await fetch(path, { ...init, method, headers, credentials: "same-origin" });
  if (!response.ok) {
    const problem = await response.json().then(
      (body: unknown) => body as Problem,
      () => null,
    );
    const retry = response.headers.get("Retry-After");
    throw new ApiError(response.status, problem, retry ? Number(retry) : null);
  }
  if (response.status === 204) return undefined as T;
  return (await response.json()) as T;
}
