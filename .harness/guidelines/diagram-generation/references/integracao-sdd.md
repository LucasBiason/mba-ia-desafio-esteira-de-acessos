# Integração com o fluxo SDD — consumo e localização dos diagramas

Referência da guideline `diagram-generation`. Orienta as skills responsáveis sobre gate de valor, nível C4, tipo, sintaxe, legibilidade, fontes e localização. Não é uma skill invocável nem cria uma etapa independente.

## Quem consulta

| Artefato | Processo responsável | Orientação aplicada |
| --- | --- | --- |
| `docs/specs/<feature>/spec.md` | Geração da `sdd-spec`, seção 2 de impacto arquitetural. | Gate de valor, tipo, componentes afetados, fluxo e legibilidade. |
| `docs/adr/ADR-NNNN-<slug>.md` | Processo ADR interno da fase 2 de `sdd-design-docs`, quando a figura esclarece a decisão. | Contexto, fronteira ou antes/depois, sem substituir contexto, opções e consequências do MADR. |
| `docs/design/architecture.md` e documentos complementares | Fase 3 de diagramas e consolidação na fase 4 de `sdd-design-docs`. | C1/C2, modelo conceitual e fluxos pertinentes ao plano. |

A esteira principal é `sdd-prd → sdd-spec → sdd-implement → sdd-evaluate → sdd-delivery`. Design Docs apoia a documentação arquitetural quando necessária; nela, preflight precede análise ADR, diagramas e documento pelo gabarito. Nenhuma skill separada de escrita ADR ou família de geradores de Design Docs é exigida.

A regra curta de aspas e escape pode permanecer nas instruções de quem produz Mermaid simples. As orientações profundas de valor, nível e legibilidade ficam nesta guideline, consultadas sob demanda. Não é preciso carregar todas as referências para desenhar uma figura pequena.

## Fidelidade e omissão justificada

A lista textual de componentes, participantes, estados ou entidades e suas relações vem antes do diagrama. Cada elemento deve ter fonte no artefato; opções de ADR devem vir das alternativas realmente avaliadas. Sem insumo suficiente, registre a lacuna na skill responsável em vez de inventar um fluxo.

Aplique `quando-diagramar.md` antes de escolher o tipo. Uma tabela de entidade única sem relacionamentos normalmente comunica melhor que ER; omita o ER com motivo explícito. Tabela não justifica inventar outra entidade. A omissão aprovada pelo gate de valor não é falta de diagrama nem falha de completude.

## Onde os diagramas vivem

O padrão é Mermaid inline no Markdown do próprio artefato, versionado com o texto. Extraia para `docs/diagrams/` somente quando a figura for compartilhada, exigir manutenção própria por complexidade ou exportação, ou sua responsabilidade de sistema justificar arquivo separado.

Ao extrair, o documento mantém um link relativo e uma frase de contexto; não duplique o mesmo Mermaid inline e em outro arquivo. Um export SVG ou PNG só pode ser referido como gerado se a ferramenta correspondente realmente o produziu.

```text
docs/
  specs/
    <feature>/
      spec.md                       # figura da feature inline por padrão
  design/
    architecture.md                 # C1/C2 inline ou links conforme o plano
    data-model.md                   # apenas se o domínio justificar documento próprio
  adr/
    ADR-NNNN-<slug>.md               # figura de apoio opcional
  diagrams/
    <escopo>-<assunto>-<tipo>.mmd
    <escopo>-<assunto>-<tipo>.svg     # export opcional a partir do .mmd
```

## Nomes e acessibilidade

Arquivo compartilhado: `<escopo>-<assunto>-<tipo>.mmd`, minúsculas e hífens. Escopo `system` para visão global ou ID da feature quando compartilhada; tipos como `context`, `container`, `component`, `dataflow`, `sequence`, `deployment` e `er`. Exemplos: `system-reservas-context.mmd` e `f03-upload-sequence.mmd`. O export preserva o nome base para rastrear sua fonte.

Figura inline: título e legenda com propósito e escopo, como `Contexto — Cadastro`. Preserve uma descrição textual acessível; o diagrama é uma vista da informação existente, sem detalhes novos escondidos somente na imagem.

## Verificação e revisão

1. Confira nomes, fronteiras, setas e cardinalidades contra as fontes e decisões confirmadas. O diagrama não aprova uma escolha pendente nem altera o estado de um ADR.
2. Verifique sintaxe com ferramenta disponível e registre o resultado real. Sem renderizador, reporte revisão textual apenas; não afirme renderização ou inspeção visual inexistentes.
3. Erro de parser pede correção de sintaxe; excesso de elementos pede reduzir ou separar a vista. Só volte à `sdd-spec` ou à fase correspondente de Design Docs se a causa for lacuna ou divergência no próprio contrato/arquitetura, não por qualquer erro gráfico.
4. Apresente a figura na revisão do artefato responsável. Reutilize autorização e escolhas já confirmadas; a guideline não acrescenta pedido de aprovação independente. Se houver decisão nova em aberto, mantenha-a identificada e siga o processo responsável para resolvê-la.
