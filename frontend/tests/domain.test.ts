import { expect, it } from "vitest";
import { accountResources, describe, scenarios } from "../src/domain";
import { orderPath } from "../src/api";

it("mantém sete cenários independentes do enunciado", () => {
  expect(new Set(scenarios.map(scenario => scenario.name)).size).toBe(7);
  for (const { text, name } of scenarios) expect(text).toContain(name);
});

it("apresenta cargo, acentos e campo ainda ausente", () => {
  expect(describe("engenheiro-de-software")).toBe("Engenheiro de software");
  expect(describe("senior")).toBe("Sênior");
  expect(describe()).toBe("Não informado");
});

it("preserva contagens de registros e atribuições para evidenciar duplicações", () => {
  expect(accountResources({
    email: true, times_github: ["risco"], canais: [{ canal: "geral", registros: 2 }],
    papeis_nuvem: [{ papel: "leitura", atribuicoes: 3 }],
  })).toEqual([
    { sistema: "email", recurso: "conta" }, { sistema: "github", recurso: "risco" },
    { sistema: "chat", recurso: "geral", quantidade: 2 }, { sistema: "nuvem", recurso: "leitura", quantidade: 3 },
  ]);
});

it("só permite identificadores sem segmentos ou parâmetros extras", () => {
  expect(orderPath("abcd-123")).toBe("/api/pedidos/abcd-123");
  for (const value of ["", "/", "..", "../admin", "abc?dados=x", "url#x"]) {
    expect(() => orderPath(value)).toThrow(/ID/);
  }
});

it("representa uma pessoa sem conta ou outros recursos", () => {
  expect(accountResources({email: false, times_github: [], canais: [], papeis_nuvem: []})).toEqual([]);
  expect(describe("junior")).toBe("Júnior");
});
