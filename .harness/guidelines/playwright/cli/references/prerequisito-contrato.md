# prerequisito-contrato

> Mini-skill (uma responsabilidade): validar, ANTES de qualquer execucao no
> browser, que existe um contrato de verificacao com itens identificados por ID —
> o gate que separa verificacao ancorada de "navega e ve se funciona".

## O que esta reference cobre

Apenas o **gate do contrato**. Nao dirige o browser (isso e
`execucao-browser-real`) e nao produz evidencia visual (isso e
`screenshot-por-criterio`). Aqui o foco e: ha um contrato? ele tem IDs? cada item
tem acao + assercao? Se nao, a execucao NAO comeca.

## Por que o contrato e obrigatorio

"Navega e ve se funciona" e vago. O que estabiliza a verificacao e o **contrato**:
a definicao explicita do que precisa estar funcionando para a feature ser
considerada pronta. O contrato cria **alinhamento** entre quem implementa e quem
verifica — ambos trabalham sobre a mesma definicao de "pronto". Sem contrato, o
agente que verifica pode olhar coisas diferentes do que o executor pretendia, e a
avaliacao perde o sentido.

O contrato define **O QUE** verificar — nunca contem codigo real de aplicacao.
Codigo de stack (sintaxe do driver, setup) vive no guideline `playwright`.

## Formato esperado do contrato

Cada item do contrato e um passo com:

- **ID**: identificador estavel e unico (ex.: `UI-LOGIN-01`, `UI-UPLOAD-02`) —
  usado tambem para nomear a evidencia (ver `screenshot-por-criterio`).
- **descricao**: o comportamento a verificar, em linguagem de negocio.
- **acao**: a sequencia concreta (navegar para X, preencher Y, clicar Z,
  esperar W) — o QUE fazer.
- **assercao**: a condicao observavel que comprova o sucesso — o QUE validar
  depois (UMA por passo).

Exemplo de contrato (dados, sem codigo de aplicacao):

```
| ID           | descricao                                  | acao (resumo)                          | assercao                              |
| ------------ | ------------------------------------------ | -------------------------------------- | ------------------------------------- |
| UI-LOGIN-01  | abre a tela de login                       | navegar para /login                    | texto "Entrar" visivel                |
| UI-LOGIN-02  | login valido leva ao dashboard             | preencher email+senha; clicar submit   | texto "Dashboard" visivel             |
| UI-LOGIN-03  | credencial invalida mostra erro            | preencher email+senha errada; submit   | texto "Credenciais invalidas" visivel |
| UI-UPLOAD-02 | arquivo fora do formato e rejeitado        | selecionar arquivo invalido; enviar    | mensagem de rejeicao visivel          |
```

## Checklist do gate

Antes de liberar `execucao-browser-real`, confirmar:

1. Existe um contrato de verificacao associado a feature.
2. Cada item tem **ID unico** (formato estavel, ASCII sem acento).
3. Cada item tem **acao** concreta (nao "testar login", e sim os passos).
4. Cada item tem **assercao** observavel e **unica**.
5. Ha uma rota/URL base para a aplicacao (ou instrucao de como subi-la).

## Resultado do gate

- **Passou**: entregar o contrato normalizado para `execucao-browser-real`.
- **Falhou** (sem contrato, sem IDs, item sem acao/assercao): a skill **NAO
  executa** o browser. Reportar o bloqueio de forma acionavel, indicando o que
  falta para o contrato ficar executavel. Nunca improvisar criterios por conta
  propria — isso quebra o alinhamento dev/verificador.

## Visao de sistema

A verificacao funcional e parte do **processo como um todo** do harness (junto de
evaluation e rubricas), nao um teste solto por feature. O contrato e o ponto de
alinhamento que faz essa integracao acontecer: mesma definicao de "pronto" para
quem implementa (implement-feature) e quem avalia (evaluator).
