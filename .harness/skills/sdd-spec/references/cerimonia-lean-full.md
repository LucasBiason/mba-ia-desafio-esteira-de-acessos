> Mini-skill (uma responsabilidade): definir o **eixo de cerimonia** `lean` x `full`, ortogonal aos 3 modos do repo (single-feature / Batch Mode; e, no sdd-prd, greenfield / brownfield-instalando / brownfield-ja-SDD). Ler no Step 4 ao gravar o frontmatter do `spec.md`, e sempre que a linha `Cerimonia` do PRD estiver ausente/ambigua e for preciso calibrar. O sdd-prd CLASSIFICA (por feature, na Requirements Index); o sdd-spec GRAVA `ceremony:` e ROTEIA a saida.

# Eixo de Cerimonia — lean x full (ortogonal aos 3 modos)

## Por que um eixo separado

Os **3 modos** do repo dizem COMO a spec e produzida (single-feature interativo vs Batch Mode auto-accept; no PRD, greenfield vs brownfield). A **cerimonia** diz QUANTO de verificacao a feature exige na entrega. Sao independentes: uma feature em Batch Mode pode ser `lean` ou `full`; uma feature greenfield tambem. Nao confundir o eixo (peso de verificacao) com o modo (forma de producao).

Regra de fonte de verdade: a **feature herda** a cerimonia do PRD (coluna `Cerimonia` da Requirements Index Functional — ver `sdd-prd/references/fase-3-construcao-prd.md`). Se o PRD nao trouxer a coluna (PRD legado ou feature adicionada a mao), o sdd-spec **calibra** pela tabela de sinais abaixo e registra a classificação proposta. Uma lacuna de risco ou escopo volta ao usuário pelo orquestrador também em lote.

## Como classificar (sdd-prd) — sinais

Classificar por feature. **Default = `lean`.** Promover para `full` quando QUALQUER gatilho abaixo bater:

| Eixo de sinal         | `lean` (default)                                  | `full` (promove)                                                           |
| --------------------- | ------------------------------------------------- | -------------------------------------------------------------------------- |
| **Tamanho/escopo**    | tarefa isolada/bounded, poucos arquivos, 1 wave   | modulo complexo, scaffold, corta multiplas camadas/waves                   |
| **Risco**             | reversivel, sem perda de dado, sem authz sensivel | auth/authz, pagamento, upload/delete, operacao irreversivel ou concorrente |
| **Dominio critico**   | display/navegacao/CRUD simples                    | dominio critico (seguranca, dinheiro, dado de pessoa natural — LGPD)       |
| **Wave**              | fora do caminho critico; nao e Foundation         | Foundation Feature, ou feature de que muitas outras dependem               |
| **Evidência de avaliação** | matriz da seção 7 e SIs em sessão independente | contrato P0D em sessão independente; screenshots quando há UI |

Heuristica de bolso: `lean` e o piso barato; **um** gatilho de risco/dominio critico/Foundation ja justifica `full`. Na duvida entre os dois em dominio critico, escolher `full` (o custo de um contract.md e menor que o de uma falha nao verificada).

`Needs Input`: quando a promocao depende de decisao de negocio que a IA nao infere (ex.: "este upload e critico o bastante para avaliacao externa?"), marcar a feature como `full? (Needs Input)` na Requirements Index e resolver na entrevista, nunca chutar.

## Como gravar e rotear (sdd-spec)

No **Step 4**, ao montar o frontmatter do `spec.md`, gravar a chave `ceremony`:

```yaml
---
feature: F##
ceremony: lean # ou 'full'
---
```

O valor decide o **roteamento da saida** (ver tambem `contract-writer.md` e `step-4-generate-documents.md`):

### Modo `lean` — critérios embutidos

- **NAO** gera `contract.md` separado.
- A seção 7 e os SIs contêm critérios e testes verificáveis. `sdd-implement` executa seus checks técnicos e entrega a `sdd-evaluate` em sessão independente, sem histórico do construtor.
- A cerimônia dispensa o arquivo apartado, mantendo avaliação independente e aceite humano do runtime aplicável. A spec não executa nem presume esses vereditos.
- Saida em disco: `spec.md` + `plan.md` (+ `library-refs.md` quando ha libs). Sem `contract.md`.

### Modo `full` — cerimonia completa

- Gera `contract.md` pelo processo interno em `contract-writer.md` (itens atomicos + ACs P0D).
- Após a implementação, `sdd-evaluate` consome o contrato em sessão independente, sem histórico do construtor, com screenshots Playwright quando há UI. A spec prepara a evidência; não despacha avaliação de runtime inexistente.
- Participa da **wave de avaliacao** (a feature so fecha apos o eval-report independente).
- Saida em disco: `spec.md` + `plan.md` + `contract.md` (+ `library-refs.md` quando ha libs).

> Regra dura: `ceremony: full` **sempre** implica `contract.md` presente; `ceremony: lean` **nunca** gera `contract.md`. O `spec-lint` pode cruzar esses dois invariantes (frontmatter x arquivos gerados) como checagem de consistencia.

## Entrada `docs/decisions/` (comum aos dois modos)

Independente da cerimonia, tanto o sdd-prd quanto o sdd-spec **leem `docs/decisions/`** (as decisoes tecnicas versionadas produzidas pela research; ver o roadmap, gaps 2.2 e 5.x) como entrada de contexto. A cerimonia nao muda essa leitura — muda apenas o peso da verificacao na saida. Em `full`, as decisoes relevantes tambem alimentam os itens do `contract.md`; em `lean`, alimentam os criterios embutidos da Secao 7.

## Anti-padroes

- Tratar a cerimonia como sinonimo de Batch Mode (nao e — Batch pode conter features `lean` e `full`).
- Gerar `contract.md` em feature `lean` "por seguranca" (infla a entrega e contradiz o eixo; se precisa de contrato, a feature era `full`).
- Rebaixar dominio critico para `lean` so por ser pequeno (tamanho pequeno NAO cancela risco alto).
- Herdar `ceremony` sem conferir os sinais quando o PRD e legado/sem a coluna — nesse caso, calibrar e gravar.
