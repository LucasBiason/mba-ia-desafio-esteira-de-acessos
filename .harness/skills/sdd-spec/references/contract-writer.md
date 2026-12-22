# Preparar o contrato de verificação full

Esta é uma etapa interna da geração em `sdd-spec`, não uma skill autônoma.
O contrato integra o mesmo rascunho de `spec.md` e `plan.md`, é revisado antes
da aprovação e só é publicado com os arquivos aprovados. Não exige uma spec
já publicada nem uma segunda entrevista ou aprovação do mesmo conteúdo.

## Fontes e gate de prontidão

Leia a feature em `docs/prd/functional/`, os critérios de segurança e os NFRs
associados, a seção 9 do índice para integrações e o rascunho da spec.
Cada critério publicado precisa de um item P0D com ação e resultado observável.
Não invente critério, endpoint, tela, fixture ou decisão para fechar cobertura.
Se faltar fonte ou comportamento verificável, retorne à fase responsável e
mantenha o pacote pendente. Uma lacuna de produto precisa ser resolvida no PRD.

## Processo e referências

| Trabalho | Referência a ler | Saída |
| --- | --- | --- |
| Relacionar fonte e item | `contract-writer/derivar-do-spec.md` | Itens candidatos por superfície com IDs do PRD |
| Numerar e cobrir | `contract-writer/item-ids-cobertura.md` | IDs estáveis e cobertura P0D integral |
| Preencher o formato atual | `contract-writer/contract-format.md` e `../templates/contract.md` | Contrato no rascunho com Pré-requisitos, Itens e Cobertura |
| Tratar ausência de superfície ou fonte | `contract-writer/edge-cases.md` | Pendência ou verificação apropriada ao escopo |
| Preparar o handoff | `contract-writer/integracao-harness.md` | Fontes e pré-requisitos para avaliação posterior |

O template versionado é a fonte do formato. Preserve seus títulos e os IDs
funcionais, de segurança e de NFR. Itens adicionais `deferred` não substituem
nenhum critério obrigatório. Cada item tem uma operação, uma asserção e o modo
realista de verificação; mantenha preparação, dados sintéticos, limpeza e
handles consumidos nos pré-requisitos. Use a guideline de teste da stack
adotada para HTTP e a de Playwright para navegador, quando instaladas.

## Validação, aprovação e handoff

O lint estrito da fase 4 verifica o pacote completo. Apresente fontes,
pré-requisitos, itens e cobertura antes de pedir aprovação do conteúdo.
Confirmação da preparação de lote não aprova os contratos produzidos.
Em regeneração, preserve IDs e apresente o delta para revisão, incluindo
qualquer alteração manual válida que precise ser reconciliada com a origem.

A produção do contrato não executa seus itens nem registra aprovação de
runtime. Após implementação, `sdd-evaluate` coleta evidência em sessão
independente do construtor. Em `lean`, não há contrato apartado: a mesma
avaliação independente usa a seção 7 e os SIs. O aceite humano do runtime
aplicável permanece uma etapa distinta da aprovação desta especificação.
