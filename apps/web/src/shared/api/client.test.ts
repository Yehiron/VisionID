import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import { ApiError, apiFetch } from "./client";

function jsonResponse(body: unknown, status = 200, headers: Record<string, string> = {}) {
  return new Response(JSON.stringify(body), {
    status,
    headers: { "Content-Type": "application/json", ...headers },
  });
}

describe("apiFetch", () => {
  const fetchMock = vi.fn();

  beforeEach(() => {
    vi.stubGlobal("fetch", fetchMock);
    document.cookie = "sara_csrf=token-de-prueba; path=/";
  });

  afterEach(() => {
    fetchMock.mockReset();
    vi.unstubAllGlobals();
    document.cookie = "sara_csrf=; expires=Thu, 01 Jan 1970 00:00:00 GMT; path=/";
  });

  it("envía la cabecera CSRF en métodos que modifican", async () => {
    fetchMock.mockResolvedValue(jsonResponse({ ok: true }));
    await apiFetch("/api/v1/x", { method: "POST", body: "{}" });
    const [, init] = fetchMock.mock.calls[0] as [string, RequestInit];
    expect(new Headers(init.headers).get("X-CSRF-Token")).toBe("token-de-prueba");
    expect(init.credentials).toBe("same-origin");
  });

  it("no envía la cabecera CSRF en GET", async () => {
    fetchMock.mockResolvedValue(jsonResponse({ ok: true }));
    await apiFetch("/api/v1/x");
    const [, init] = fetchMock.mock.calls[0] as [string, RequestInit];
    expect(new Headers(init.headers).has("X-CSRF-Token")).toBe(false);
  });

  it("pide un token CSRF si no hay cookie", async () => {
    document.cookie = "sara_csrf=; expires=Thu, 01 Jan 1970 00:00:00 GMT; path=/";
    fetchMock
      .mockResolvedValueOnce(jsonResponse({ csrf_token: "nuevo" }))
      .mockResolvedValueOnce(jsonResponse({ ok: true }));
    await apiFetch("/api/v1/x", { method: "POST" });
    expect(fetchMock.mock.calls[0]?.[0]).toBe("/api/v1/auth/csrf");
    const [, init] = fetchMock.mock.calls[1] as [string, RequestInit];
    expect(new Headers(init.headers).get("X-CSRF-Token")).toBe("nuevo");
  });

  it("convierte Problem Details y Retry-After en ApiError", async () => {
    fetchMock.mockResolvedValue(
      jsonResponse({ type: "t", title: "Demasiados intentos", status: 429 }, 429, {
        "Retry-After": "42",
      }),
    );
    const error = await apiFetch("/api/v1/x").catch((e: unknown) => e);
    expect(error).toBeInstanceOf(ApiError);
    expect((error as ApiError).status).toBe(429);
    expect((error as ApiError).retryAfter).toBe(42);
  });

  it("devuelve undefined en 204", async () => {
    fetchMock.mockResolvedValue(new Response(null, { status: 204 }));
    await expect(apiFetch("/api/v1/x", { method: "POST" })).resolves.toBeUndefined();
  });
});
