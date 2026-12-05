import { screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import { axeViolations } from "../../test/axe";
import { renderAt } from "../../test/render";

const fetchMock = vi.fn();
const NEUTRAL = "Si el correo corresponde a una cuenta activa, enviaremos un enlace.";
const GOOD = "una frase nueva bastante larga";

function json(status: number, body: unknown, headers: Record<string, string> = {}) {
  const type = status >= 400 ? "application/problem+json" : "application/json";
  return new Response(status === 204 ? null : JSON.stringify(body), {
    status,
    headers: { "Content-Type": type, ...headers },
  });
}

beforeEach(() => {
  vi.stubGlobal("fetch", fetchMock);
  document.cookie = "sara_csrf=t; path=/";
});
afterEach(() => {
  fetchMock.mockReset();
  vi.unstubAllGlobals();
});

describe("ForgotPasswordPage", () => {
  it("es accesible", async () => {
    const { container } = renderAt("/recuperar");
    expect(await axeViolations(container)).toEqual([]);
  });

  it("muestra el mensaje neutral del servidor tras enviar", async () => {
    fetchMock.mockResolvedValue(json(202, { detail: NEUTRAL }));
    renderAt("/recuperar");
    const user = userEvent.setup();
    await user.type(screen.getByLabelText("Correo"), "nadie@demo.test");
    await user.click(screen.getByRole("button", { name: "Enviar enlace" }));
    expect(await screen.findByRole("status")).toHaveTextContent(NEUTRAL);
    const [url, init] = fetchMock.mock.calls[0] as [string, RequestInit];
    expect(url).toBe("/api/v1/auth/password-reset");
    expect(JSON.parse(init.body as string)).toEqual({ email: "nadie@demo.test" });
  });

  it("indica cuánto esperar ante 429", async () => {
    fetchMock.mockResolvedValue(
      json(429, { type: "t", title: "x", status: 429 }, { "Retry-After": "60" }),
    );
    renderAt("/recuperar");
    const user = userEvent.setup();
    await user.type(screen.getByLabelText("Correo"), "a@demo.test");
    await user.click(screen.getByRole("button", { name: "Enviar enlace" }));
    expect(await screen.findByRole("alert")).toHaveTextContent("60 segundos");
  });

  it("el login enlaza a la recuperación", () => {
    renderAt("/login");
    expect(screen.getByRole("link", { name: "¿Olvidaste tu contraseña?" })).toHaveAttribute(
      "href",
      "/recuperar",
    );
  });
});

describe("ResetPasswordPage", () => {
  async function fill(password: string, confirmation = password) {
    const user = userEvent.setup();
    await user.type(screen.getByLabelText("Nueva contraseña"), password);
    await user.type(screen.getByLabelText("Repite la contraseña"), confirmation);
    return user;
  }

  it("es accesible", async () => {
    const { container } = renderAt("/restablecer#token=abc");
    expect(await axeViolations(container)).toEqual([]);
  });

  it("sin token explica que el enlace está incompleto", () => {
    renderAt("/restablecer");
    expect(screen.getByRole("alert")).toHaveTextContent("enlace completo");
  });

  it("envía el token del fragmento y confirma el cambio", async () => {
    fetchMock.mockResolvedValue(json(204, null));
    renderAt("/restablecer#token=tok-123");
    const user = await fill(GOOD);
    await user.click(screen.getByRole("button", { name: "Guardar contraseña" }));
    expect(await screen.findByRole("status")).toHaveTextContent("Cerramos todas tus sesiones");
    const [, init] = fetchMock.mock.calls[0] as [string, RequestInit];
    expect(JSON.parse(init.body as string)).toEqual({ token: "tok-123", new_password: GOOD });
  });

  it("no permite enviar si las contraseñas no coinciden", async () => {
    renderAt("/restablecer#token=t");
    await fill(GOOD, GOOD + "x");
    expect(screen.getByRole("alert")).toHaveTextContent("no coinciden");
    expect(screen.getByRole("button", { name: "Guardar contraseña" })).toBeDisabled();
  });

  it("traduce las reglas incumplidas sin mostrar la contraseña", async () => {
    fetchMock.mockResolvedValue(
      json(422, { type: "t", title: "x", status: 422, violations: ["contains_email"] }),
    );
    renderAt("/restablecer#token=t");
    const user = await fill("mi-correo-ana-largo");
    await user.click(screen.getByRole("button", { name: "Guardar contraseña" }));
    const alert = await screen.findByRole("alert");
    expect(alert).toHaveTextContent("No incluyas tu correo");
    expect(alert).not.toHaveTextContent("mi-correo-ana-largo");
  });

  it("explica que el enlace venció ante 400", async () => {
    fetchMock.mockResolvedValue(json(400, { type: "t", title: "x", status: 400 }));
    renderAt("/restablecer#token=t");
    const user = await fill(GOOD);
    await user.click(screen.getByRole("button", { name: "Guardar contraseña" }));
    expect(await screen.findByRole("alert")).toHaveTextContent("ya venció");
  });
});
