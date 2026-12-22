import { afterEach, expect, it, vi } from "vitest";
import { screen } from "@testing-library/react";

afterEach(() => vi.unstubAllGlobals());

it("monta o aplicativo real no elemento de entrada do HTML", async () => {
  window.history.replaceState(null, "", "/#pedidos");
  vi.stubGlobal("scrollTo", vi.fn());
  const rootElement = document.createElement("div");
  rootElement.id = "root";
  document.body.appendChild(rootElement);
  await import("../src/main");
  expect(await screen.findByRole("heading", { name: "Esteira de acessos" })).toBeTruthy();
  expect(rootElement.querySelector("main")).toBeTruthy();
});
