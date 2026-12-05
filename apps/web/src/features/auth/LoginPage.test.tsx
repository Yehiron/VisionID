import { screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import { axeViolations } from "../../test/axe";
import { renderAt } from "../../test/render";

const fetchMock = vi.fn();

function problem(status: number, headers: Record<string, string> = {}) {
  return new Response(JSON.stringify({ type: "t", title: "x", status }), {
    status,
    headers: { "Content-Type": "application/problem+json", ...headers },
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

async function fillAndSubmit(password = "clave") {
  const user = userEvent.setup();
  await user.type(screen.getByLabelText("Correo"), "aprendiz@demo.test");
  await user.type(screen.getByLabelText("Contraseña"), password);
  await user.click(screen.getByRole("button", { name: "Ingresar" }));
}

describe("LoginPage", () => {
  it("es accesible (axe WCAG A/AA)", async () => {
    const { container } = renderAt("/login");
    expect(await axeViolations(container)).toEqual([]);
  });

  it("los campos tienen etiquetas y autocompletado correcto", () => {
    renderAt("/login");
    expect(screen.getByLabelText("Correo")).toHaveAttribute("autocomplete", "username");
    expect(screen.getByLabelText("Contraseña")).toHaveAttribute(
      "autocomplete",
      "current-password",
    );
  });

  it("muestra un mensaje neutral y limpia la contraseña ante 401", async () => {
    fetchMock.mockResolvedValue(problem(401));
    renderAt("/login");
    await fillAndSubmit();
    expect(await screen.findByRole("alert")).toHaveTextContent("Correo o contraseña incorrectos");
    expect(screen.getByLabelText("Contraseña")).toHaveValue("");
  });

  it("indica cuánto esperar ante 429", async () => {
    fetchMock.mockResolvedValue(problem(429, { "Retry-After": "60" }));
    renderAt("/login");
    await fillAndSubmit();
    expect(await screen.findByRole("alert")).toHaveTextContent("60 segundos");
  });

  it("al iniciar sesión muestra el panel del usuario", async () => {
    const me = {
      id: "1",
      email: "aprendiz@demo.test",
      display_name: "Aprendiz Demo",
      organization_id: "o",
      roles: ["aprendiz"],
    };
    fetchMock.mockResolvedValue(new Response(JSON.stringify(me), { status: 200 }));
    renderAt("/login");
    await fillAndSubmit();
    await waitFor(() =>
      expect(screen.getByRole("heading", { name: "Hola, Aprendiz Demo" })).toBeInTheDocument(),
    );
    expect(screen.getByText("Aprendiz")).toBeInTheDocument();
  });
});
