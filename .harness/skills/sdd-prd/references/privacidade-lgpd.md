# Sub-skill — Privacidade (LGPD) na entrevista do PRD

> LGPD (Lei 13.709/2018) exige **privacy by design** (art. 46 — medidas desde a concepcao). Se o sistema trata dados de pessoas naturais no Brasil, capture na entrevista. Conceitos (art. 5): dado pessoal, dado sensivel (raca/etnia, religiao, opiniao politica, sindicato, saude, vida sexual, genetico, biometrico), titular, controlador, operador, encarregado (DPO), anonimizacao.

**Gatilho:** o sistema trata dados de pessoas naturais (cadastro, e-mail, CPF, comportamento, etc.).

## Perguntas de entrevista

**Mapeamento (art. 5, 6-III)** — que dados pessoais coleta/armazena? Algum sensivel (art. 5-II)? Cada campo e necessario (minimizacao)? Trata dados de criancas/adolescentes (art. 14)?
**Finalidade e base legal (art. 6-I, 7, 11)** — finalidade de cada tratamento? Base legal (consentimento, execucao de contrato, obrigacao legal, legitimo interesse... art. 7 lista 10; art. 11 p/ sensiveis)? Se consentimento: como coletar, registrar e **revogar** (art. 8, 18-IX)?
**Direitos do titular (art. 18)** — como atender: confirmacao, acesso, correcao, anonimizacao/bloqueio/eliminacao, portabilidade, eliminacao (dados por consentimento), info de compartilhamento, revogacao? Havera canal/fluxo e prazo?
**Retencao/descarte (art. 15, 16)** — por quanto tempo cada dado? Gatilho de eliminacao/anonimizacao ao fim?
**Compartilhamento/transferencia (art. 33)** — compartilha com terceiros/operadores? Ha transferencia internacional? Salvaguarda?
**Governanca (art. 37, 41, 46, 48)** — ha encarregado/DPO (art. 41)? Registro de tratamento/ROPA (art. 37)? Plano de incidente (art. 48 — comunicar ANPD/titulares em prazo)?

## Checklist

- [ ] Inventario de dados pessoais/sensiveis (art. 5) · [ ] Minimizacao (art. 6-III) · [ ] Base legal por tratamento (art. 7/11)
- [ ] Consentimento com registro e revogacao (art. 8, 18-IX) · [ ] Funcionalidades dos direitos do titular (art. 18) + prazo/canal
- [ ] Retencao e descarte/anonimizacao (art. 15/16) · [ ] Contratos p/ operadores/compartilhamento (art. 33/39)
- [ ] Base p/ transferencia internacional (art. 33) · [ ] Encarregado/DPO (art. 41) · [ ] ROPA (art. 37) · [ ] Plano de incidente (art. 48) · [ ] Privacy by design (art. 46)

## O que emitir (fronteira funcional x NFR)

A LGPD parte em dois destinos. **Direitos do titular (art. 18) = FUNCIONAL; retencao/governanca/privacy-by-design = NFR.**

**FUNCIONAL — `functional/F##-<slug>.md` (ex.: `F## — Data Subject Rights`):**

- Os direitos do titular (art. 18) — confirmacao, acesso, correcao, anonimizacao/bloqueio/eliminacao, portabilidade, revogacao de consentimento — viram feature com cenários e critérios de aceite próprios (ex.: "titular consegue exportar seus dados", "titular consegue revogar consentimento e o dado deixa de ser tratado").
- Essa feature declara `Conforms to: NFR##` apontando o NFR de privacidade.

**NFR — `non-functional/NFR##-privacidade.md`:** use the NFR template and
record the relevant features in `Applies to:`. Describe applicable data,
purposes, retention and agreed protection measures. Record observable
criteria and a method that specifies fields, environment and evidence.
Link applicable decisions and legal sources after confirming them for the
actual project. Keep user-facing data rights in the feature template.
