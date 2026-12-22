# status-lifecycle — ciclo de status e regra de supersessao

> Referência interna: gerir o ciclo de status do ADR e a regra de supersessao. Referência de detalhe do processo ADR na fase 2 de sdd-design-docs, lida **quando** a decisao substitui, depreca ou rejeita outra. Vocabulario de status do MADR + principio de imutabilidade/supersessao.

## Estados

```
                 +--------------> rejected   (descartado antes de aceitar)
                 |
   proposed -----+
                 |
                 +--------------> accepted ---+--> deprecated
                                              |    (nao mais recomendado, sem
                                              |     substituto direto)
                                              |
                                              +--> superseded by ADR-XXXX
                                                   (substituido por decisao nova)
```

| Status                   | Significado                                                                 |
| ------------------------ | --------------------------------------------------------------------------- |
| `proposed`               | Redigido, em discussao. Ainda editavel livremente.                          |
| `accepted`               | Decisao vigente e em efeito. **Imutavel** a partir daqui.                   |
| `rejected`               | Proposta avaliada e descartada (nao chegou a valer). Mantida como registro. |
| `deprecated`             | Ja nao e a recomendacao, mas nao ha substituto formal.                      |
| `superseded by ADR-XXXX` | Substituido por um ADR mais novo.                                           |

## Regra de supersessao (registro aceito nunca se edita; cria-se um novo)

1. Um ADR `accepted` **nunca e editado** na sua decisao. Ele e historico: registra o que _foi_ decidido — continua relevante saber que aquela FOI a decisao, mesmo que ja nao seja a decisao vigente.
2. Para mudar de rumo, **cria-se um novo ADR** (`ADR-XXXX`) que:
   - referencia o antigo em _More Information_ -> `Supersedes ADR-YYYY`;
   - contem no seu _Context_ por que a decisao anterior deixou de valer.
3. O ADR antigo recebe **a unica alteracao permitida pos-`accepted`**: mudar o `status` para `superseded by ADR-XXXX` (e a `date`). Corpo/decisao permanecem intactos.
4. **Nunca apagar** um ADR. `rejected`/`deprecated`/`superseded` continuam versionados.
5. Numeracao `NNNN` e **sequencial e imutavel** — nunca reaproveitar numero de ADR removido (nao ha remocao). Ver `numbering-and-index.md`.

> Espelha o principio de imutabilidade ja adotado no projeto: um artefato aplicado/aceito nao se edita — a mudanca gera um artefato novo.

## Regra pratica por transicao

- **Proposta de substituição:** novo ADR permanece `proposed` e identifica a substituição pretendida. Enquanto a nova escolha aguarda confirmação, o antigo permanece `accepted`, inclusive no índice; a proposta não muda a arquitetura vigente.
- **Substituição confirmada:** depois da confirmação explícita, o novo ADR passa a `accepted` com `Supersedes ADR-YYYY`; só então o antigo passa a `superseded by ADR-XXXX` e o índice acompanha as duas transições.
- **Decisao abandonada sem substituto:** ADR antigo passa a `deprecated`; nenhum ADR novo obrigatorio.
- **Proposta descartada antes de valer:** ADR fica `rejected`; mantem-se como registro (por que NAO foi feito tambem e conhecimento).
- **Consistência com a origem:** a substituição reflete uma nova escolha confirmada na fonte real: PRD, arquitetura, entrevista registrada ou seção 3 de uma spec. Atualize os vínculos e os documentos afetados. Quando houver spec relacionada, sincronize a seção 3 via `sdd-spec`; não exija nem invente uma spec inexistente para registrar uma decisão arquitetural.

## Saida

`status` e `date` preenchidos no front-matter do novo ADR; campos `Supersedes`/`Superseded by` cruzados entre os dois arquivos; status do ADR antigo atualizado (unica edicao permitida). Refletir a mudanca de status na coluna Status do indice (`numbering-and-index.md`).
