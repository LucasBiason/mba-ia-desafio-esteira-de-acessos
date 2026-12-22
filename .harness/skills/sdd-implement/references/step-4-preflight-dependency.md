# Step 4 — Pre-flight Dependency Check

> Mini-skill (uma responsabilidade): antes de qualquer implementacao, verificar se as dependencias da feature-alvo ja estao no codebase. Se falta alguma, **aborta antes de escrever qualquer codigo**.

## Como localizar as dependencias

- Localiza o conteudo de dependencia no PRD **semanticamente** (headings tipicos: "Dependency Graph", "Dependencies"; formato tipico: tabela ou lista pareando cada feature com seus pre-requisitos).
- **NAO** por numero fixo de secao.

## Verificacao

Para cada dependencia listada da feature-alvo, verifica se ela aparece **implementada** no codebase:

- Localize os arquivos descritos no Component Overview e confirme a superfície consumida pelo SI: assinatura/rota/schema e prova pertinente de teste ou runtime da revisão atual. Existência de arquivos ou um marcador `done`, sozinhos, não comprovam implementação. Se a evidência estiver ausente ou incompatível, mantenha a dependência pendente.

## Decisao

- **Qualquer dependencia faltando** -> **aborta antes de qualquer implementacao**. Report: **"F<target> depends on F<N>, which is not implemented yet."**
- **Todas as dependencias presentes** -> prossegue para o Step 5.

## Quando o PRD nao tem conteudo de dependencia

- Se o PRD nao tem conteudo de dependencia -> **pula este step** e segue para o Step 5.

## Saida

Dependencias verificadas. Ou aborta (dependencia faltando), ou libera o Step 5.
