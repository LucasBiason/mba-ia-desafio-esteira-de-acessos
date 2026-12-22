# Formato do contrato full

Abra `../../templates/contract.md` antes de escrever. Ele é a fonte do formato
exigido pelo lint atual. Preencha o mesmo rascunho da spec; publicação e
aprovação seguem a fase 4 de `sdd-spec`.

## Estrutura obrigatória

```markdown
# Contrato de verificação — F01 — Nome da feature

## Pré-requisitos

Ambiente real, preparação com dados sintéticos, como observar e limpar o caso.

### Estado persistente

- base-do-caso — estado necessário. Usado por: E2E-CADASTRO-01.

### Entradas estáticas

- entrada-valida — valores sintéticos declarados. Usado por: E2E-CADASTRO-01.

## Itens

### Ponta a ponta

- **E2E-CADASTRO-01** (P0D, cobre F01-AC01) — Enviar o cadastro válido pela interface -> o registro aparece com os campos esperados. Modo: navegador real com Playwright.

## Cobertura

| Critério | Itens P0D | Evidência a coletar |
| --- | --- | --- |
| F01-AC01 | E2E-CADASTRO-01 | Resultado observado após a ação |

1/1 critérios cobertos por itens P0D.
```

Preserve os títulos `Pré-requisitos`, `Itens` e `Cobertura`. Estado persistente
e entradas estáticas são subseções opcionais dos pré-requisitos: omita apenas
quando o caso não precisar delas. Todo handle citado deve existir e declarar
seus consumidores; use `Usado por:` ou `Used by:` com IDs reais de itens.

Agrupe os itens nas superfícies presentes: API HTTP, Interface ou Ponta a ponta.
Use IDs `API|UI|E2E-<CAPACIDADE>-NN` estáveis, os mesmos IDs completos do PRD e
o marcador `P0D` em pelo menos um item por critério obrigatório. `deferred`
serve só para verificação adicional fora do aceite, sem remover cobertura.

Cada item tem ação concreta, ` -> ` ou ` → ` para resultado observável e modo
de verificação compatível com a stack. O contrato registra o que verificar;
não inclui implementação. A seção Cobertura conta critérios distintos,
relaciona itens e prevê a evidência; ainda não declara execução ou aprovação.
