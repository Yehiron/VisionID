import { screen } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import { axeViolations } from "../../test/axe";
import { renderAt } from "../../test/render";

const fetchMock = vi.fn();

beforeEach(() => vi.stubGlobal("fetch", fetchMock));
afterEach(() => {
  fetchMock.mockReset();
  vi.unstubAllGlobals();
});

describe("HomePage", () => {
  it("sin sesión redirige al login", async () => {
    fetchMock.mockResolvedValue(new Response("{}", { status: 401 }));
    renderAt("/");
    expect(await screen.findByRole("heading", { name: "Iniciar sesión" })).toBeInTheDocument();
  });

  it("sin rol muestra un mensaje claro", async () => {
    fetchMock.mockResolvedValue(new Response("{}", { status: 403 }));
    renderAt("/");
    expect(await screen.findByRole("alert")).toHaveTextContent("no tiene un rol asignado");
  });

  it("muestra los roles con nombres legibles y es accesible", async () => {
    fetchMock.mockResolvedValue(
      new Response(
        JSON.stringify({
          id: "1",
          email: "c@demo.test",
          display_name: "Coordinación Demo",
          organization_id: "o",
          roles: ["coordinacion"],
        }),
        { status: 200 },
      ),
    );
    const { container } = renderAt("/");
    expect(await screen.findByText("Bienestar / Coordinación")).toBeInTheDocument();
    expect(await axeViolations(container)).toEqual([]);
  });
});
