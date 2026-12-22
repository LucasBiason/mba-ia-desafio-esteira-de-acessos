# screenshot-por-criterio

> Mini-skill (uma responsabilidade): capturar screenshot em pontos observaveis do
> fluxo e nomea-lo pelo ID do criterio do contrato (ex.:
> `UI-UPLOAD-02-rejected.png`), gravando a evidencia de forma auditavel em
> `docs/**`.

## O que esta reference cobre

Apenas a **evidencia visual por criterio**. Nao dirige o browser (isso e
`execucao-browser-real`) e nao valida contrato (isso e `prerequisito-contrato`).
Aqui o foco e transformar cada assercao observavel em um artefato nomeado e
rastreavel ate o item do contrato que ele comprova.

## Por que nomear pelo ID do criterio

A screenshot so tem valor de auditoria se der para amarra-la ao item que ela
prova. Nome generico (`screenshot1.png`, `tela.png`) quebra o rastreio. O nome
DEVE derivar do **ID do criterio** definido no contrato, para que evaluator e
implement-feature liguem evidencia <-> criterio sem ambiguidade.

## Convencao de nome

```
<ID-DO-CRITERIO>-<estado>.png
```

- `<ID-DO-CRITERIO>`: o identificador do item no contrato (ex.: `UI-UPLOAD-02`).
- `<estado>`: o resultado/estado observado no passo, em minusculas, kebab-case
  (ex.: `rejected`, `accepted`, `error`, `dashboard`, `empty`).

Exemplos:

```
UI-UPLOAD-02-rejected.png     # criterio UI-UPLOAD-02, estado: upload rejeitado
UI-LOGIN-01-dashboard.png     # criterio UI-LOGIN-01, estado: caiu no dashboard
UI-LOGIN-03-invalid.png       # criterio UI-LOGIN-03, estado: credencial invalida
UI-FORM-05-validation-error.png
```

Regras do nome:

- Somente ASCII, sem acento, sem espaco; separador `-`.
- Um artefato por **estado observavel** que o contrato pede comprovar.
- Se o mesmo criterio tem mais de um estado de interesse, use `<estado>`
  distintos (nao sobrescreva).

## Quando capturar

- No momento em que a **assercao** do passo e avaliada (estado ja estabilizado,
  depois do esperar explicito) — a foto reflete exatamente o que foi assertado.
- Tanto no caminho feliz quanto na **reprovacao**: uma falha tambem merece
  evidencia (`...-error.png` / `...-rejected.png`) para diagnostico.
- Somente nos passos que o contrato marca como observaveis; nao poluir com
  capturas de passos intermediarios irrelevantes.

## Onde gravar

- Evidencias apenas dentro de `docs/**` (arvore de evidencia do harness).
- Estrutura sugerida: agrupar por feature/rodada, mantendo o nome por ID intacto
  para busca. Nao criar pastas de teste E2E manuais fora do fluxo da skill.
- Nunca gravar em `.vault/**`, `.env*`, `SOUL.md`, `MEMORY.md`, `AGENTS.md`,
  `CLAUDE.md`, `GEMINI.md`.

## Ligacao com o relatorio

Cada linha do relatorio por item referencia o(s) arquivo(s) de screenshot pelo
nome. Assim o consumidor (evaluator / implement-feature) valida:

```
item UI-UPLOAD-02 -> nao passou -> evidencia: UI-UPLOAD-02-rejected.png
item UI-LOGIN-01   -> passou     -> evidencia: UI-LOGIN-01-dashboard.png
```

A evidencia e o que separa "verificado de fato" de "sumario plausivel": sem a
captura amarrada ao ID, o item nao esta comprovado.
