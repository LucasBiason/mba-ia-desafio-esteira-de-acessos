# numbering-and-index — numeracao ADR-NNNN e indice docs/adr/README.md

> Referência interna: definir a numeracao sequencial global e o indice dos ADRs. Referência da numeração e do índice no processo ADR da fase 2 de sdd-design-docs. Convencao MADR: arquivo `NNNN-title-with-dashes.md`; aqui prefixado `ADR-` para leitura direta.

## Numeracao (ADR-NNNN)

- Formato: `ADR-NNNN` com `NNNN` de **4 digitos, zero-padding** (`ADR-0001`, `ADR-0012`, `ADR-0100`).
- Escopo: **global do projeto** — sequencia unica atravessando todas as features (ADRs sao transversais, vivem em `docs/adr/`, nao por feature).
- **Fonte de verdade = os arquivos**, nao o README. Derivar o proximo numero da varredura dos arquivos:

```
find docs/adr -name 'ADR-*.md' -exec basename {} \;   # extrai ADR-NNNN de cada nome
# proximo = (maior NNNN encontrado) + 1; se nenhum, comeca em 0001
```

- **Nunca** derivar o proximo numero da contagem de linhas do README (o README pode estar defasado; o diretorio nao mente).
- **Batch:** reserva um bloco sequencial numa unica varredura (maior + 1, +2, +3...), evitando colisao ao gerar varios ADRs de uma vez.
- **Imutabilidade:** um numero atribuido nunca e reusado nem reordenado, mesmo que o ADR vire `rejected`/`deprecated`/`superseded`. Nao ha remocao (ver `status-lifecycle.md`).

## Slug do arquivo

- `docs/adr/ADR-NNNN-<slug>.md`, `<slug>` = titulo em minusculas, espacos -> hifens, chars fora de `[a-z0-9-]` removidos. Ex.: `ADR-0007: Usar JWT stateless` -> `docs/adr/ADR-0007-usar-jwt-stateless.md`.

## Indice: docs/adr/README.md

Tabela fixa, ordenada por numero, edicao **incremental** (adiciona/atualiza a linha do ADR afetado; nunca reescreve o arquivo inteiro):

```markdown
# Architecture Decision Records

Registro das decisoes arquiteturais do projeto (formato MADR). Cada linha aponta
para um ADR em `docs/adr/`. Historico imutavel: decisao antiga que muda vira um
ADR novo (superseded), nunca edicao do arquivo aceito.

| Numero   | Titulo                        | Status     | Feature |
| -------- | ----------------------------- | ---------- | ------- |
| ADR-0001 | Usar sessao server-side opaca | Superseded | F02     |
| ADR-0007 | Usar JWT stateless            | Accepted   | F03     |
```

- **Colunas:** `Numero | Titulo | Status | Feature`.
- **Status no indice** (rotulo capitalizado, espelhando o front-matter MADR): `Proposed` / `Accepted` / `Rejected` / `Deprecated` / `Superseded`. Classifique **cada decisão** pela evidência de sua escolha e pelo ciclo de estados, não pelo estado global do documento de origem. Uma decisão explicitamente confirmada e com os campos MADR necessários pode ser `Accepted` mesmo dentro de uma spec ou HLD em rascunho; detalhes ainda propostos no mesmo documento não a rebaixam. Sem confirmação daquela escolha, use `Proposed`, mesmo que a spec esteja publicada. Preserve estados existentes e não promova pendências por associação; ver `edge-cases.md` e `status-lifecycle.md`.
- **Feature:** ID da feature de origem (do front-matter `feature:` do ADR); vazio se transversal a todas.
- Se o `docs/adr/README.md` nao existe, cria-lo com o cabecalho acima + a primeira linha.
- Ao supersedir/depreciar/rejeitar, atualizar a coluna Status da linha correspondente (edicao incremental).

## Saida

Numeração: próximo `ADR-NNNN` (ou bloco reservado no batch). Índice: uma linha nova (ou atualizada) no `docs/adr/README.md`, ordenada por numero, coerente com o `status` do arquivo.
