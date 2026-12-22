# Edge cases do contract-writer

> Mini-skill (uma responsabilidade): resolver as ambiguidades que aparecem ao gerar o contrato. Leia
> isto so ao bater numa das situacoes abaixo. Regra transversal: na duvida entre **materializar** e
> **devolver ao sdd-spec**, devolve — o contrato nunca inventa comportamento para tapar buraco.

## 1. Feature backend-only (sem UI)

- So a superficie `HTTP API`; **omitir** os sub-headers `UI` e `E2E` (nao criar vazio).
- Prerequisites nao incluem "browser real"; Persistent state e seed de dados, sem sessao de tela.
- Itens verificados via guideline `pytest` (request/response). Cobertura P0D fecha so com itens de
  API. Valido — nem toda feature tem front.

## 2. Feature so de UI / estatica (sem API propria)

- So `UI` (+ `E2E` se houver fluxo multi-passo). Omitir `HTTP API`.
- Ex.: landing page. Prerequisites = app web rodando; sem migracao de banco propria. Itens
  verificados via guideline `playwright`.
- Cuidado: se a "landing" consome API de outra feature, isso e Cross-Feature -> vira item `E2E`, e a
  dependencia entra em Prerequisites (o servico da outra feature de pe), nao um item API desta
  feature.

## 3. Spec incompleto (falta endpoint / tela / fluxo)

- Um item candidato nao tem fonte no spec (ex.: a AC pede "reenviar email de confirmacao" mas a
  Secao 5 (API Contracts) do spec nao tem esse endpoint).
- NAO invente o endpoint no contrato. PARE aquele item e **devolva ao sdd-spec**: a Secao 5 (API
  Contracts) do spec precisa do contrato de API antes de o contract-writer poder verifica-lo. Reporte
  qual AC ficou descoberta e por que.

## 4. PRD sem acceptance criteria para a feature (Secao 9 do PRD vazia/ausente)

- Sem AC, nao ha o que cobrir nem como declarar P0D. PARE no gate e **devolva ao sdd-prd** — a
  Secao 9 do PRD e pre-requisito do contrato. Nao derivar "aceite" do spec sozinho (o spec e o COMO;
  o aceite e criterio de produto, mora no PRD).

## 5. Handle orfao / handle nao declarado

- **Orfao** (seed/fixture que nenhum item usa): remove do contrato. Se voce acha que deveria ser
  usado, provavelmente falta um item -> verifique se ha AC/endpoint que o justifique (se sim, deriva
  o item; se nao, remove o handle).
- **Nao declarado** (item cita "alice logada" mas nao ha handle `alice` em Persistent state):
  declare o handle com seus campos (da Secao 6 (Data Model) do spec) e a clausula `Used by:`. Item nao pode
  referenciar estado que o contrato nao estabelece.

## 6. AC gradual (design/UX/qualidade) marcada como aceite

- Uma AC do tipo "a tela deve ser bonita / intuitiva / performatica" nao vira item binario de
  contrato. Isso e **rubric** (nota + reasoning), disciplina separada (ver `integracao-harness.md`).
- Se a AC for obrigatória e não houver resultado observável, resolva sua formulação com o usuário no PRD antes de publicar. Não a exclua silenciosamente da cobertura P0D. Uma revisão qualitativa pode complementar os critérios verificáveis.

## 7. AC P0D que so da para verificar manualmente

- Se um criterio P0D nao e automatizavel (ex.: depende de servico externo pago sem sandbox), marque
  o item com `Verification mode: manual` e sinalize no sumario. Nao finja cobertura automatica que
  nao existe (isso e falha silenciosa — o evaluator vai confiar no contrato).
- Prefira negociar com o `sdd-spec` um substituto verificavel (mock/stub declarado em
  Prerequisites) antes de aceitar item manual.

## 8. contract.md ja existe (regeneracao)

- O contrato é derivado de spec/PRD. Ao regenerar, preserve IDs e evidências válidas, confronte alterações manuais com a origem e prepare um delta revisável; não sobrescreva o canônico antes da aprovação do conteúdo.
- Antes de sobrescrever num fluxo interativo, avise que edicoes manuais serao perdidas e confirme.
- IDs de item **estaveis** entre regeneracoes quando a capability nao muda — nao renumerar so porque
  regerou (o eval-report antigo referencia por ID).

## 9. Batch com feature reprovada no gate

- No modo batch, uma feature sem spec/AC reprova o gate e **nao gera contrato** — mas isso **nao
  cancela** as demais. Reporte a reprovada no plano consolidado e siga com as validas. Ver
  `derivar-do-spec.md` (modo batch).

## 10. Feature interna sem API ou tela

- Identifique o efeito observável de cada critério: saída de CLI/job, estado persistido ou integração real. Um item E2E pode usar esse procedimento sem navegador.
- Em `full`, o contrato continua obrigatório. Se não houver efeito verificável, exponha o critério vago e resolva-o na origem antes de publicar; não gere contrato vazio nem omita critérios. Uma mudança para `lean` exige recalibrar a cerimônia pelo risco e registrar a decisão.
