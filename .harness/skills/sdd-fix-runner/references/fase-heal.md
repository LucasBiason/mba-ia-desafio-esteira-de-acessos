# Protocolo Heal — Reconciliacao Spec vs. Codigo

> Metodo de autocorrecao governada: ao analisar uma falha reportada pelo `evaluator`, o `sdd-fix-runner` deve diagnosticar a CAUSA-RAIZ real antes de alterar codigo.

---

## 1. As Tres Hipoteses da Falha

Nem toda falha observada em teste decorre de defeito no codigo de aplicacao. O `sdd-fix-runner` categoriza a falha em uma de tres naturezas:

```text
               +----------------------------------+
               |  Falha reportada no eval-report  |
               +-----------------+----------------+
                                 |
         +-----------------------+-----------------------+
         |                       |                       |
[ A. Codigo Errado ]    [ B. Spec/Teste Errado ]    [ C. Ambiguo ]
         |                       |                       |
Conserta o codigo e    Atualiza o teste/spec   PARA IMEDIATAMENTE
preserva a intencao    ao contrato real        e pergunta ao dev
```

### Hipotese A: O Codigo esta Errado

- **Cenario:** A especificacao e o teste representam fielmente a intencao de negocio do PRD, mas o codigo de aplicacao contem bug, omissao ou regressao.
- **Acao:** Corrige o arquivo de aplicacao em `src/`, roda os testes locais pertinentes e registra o diff e os resultados para a entrega autorizada.

### Hipotese B: A Especificacao ou o Teste estao Errados

- **Cenario:** A regra de negocio mudou ou o teste exige uma condicao contraditoria/obsoleta que nao faz sentido com o estado atual da aplicacao.
- **Ação:** confirme a fonte aprovada. Um teste que contradiz o requisito pode ser corrigido sem enfraquecer o aceite. Se o requisito/contrato precisa mudar, obtenha a decisão de produto e reabra `sdd-spec` antes de alterar expectativa ou implementação; o estado atual do código não define sozinho o contrato.

### Hipotese C: Cenário Ambíguo (Incerteza Real)

- **Cenario:** Nao e possivel determinar com certeza se o comportamento esperado e X ou Y a partir dos documentos do projeto.
- **Acao Inviolavel:** **PARE.** Nao adivinhe. Nao assuma um comportamento que pode gerar divida tecnica. Acione o desenvolvedor diretamente com pergunta objetiva expondo o trade-off.

### Rota D: Correcao Estrutural / Multi-SI (re-plano)

- **Cenario:** O codigo esta errado (Hipotese A), mas a correcao se ESTENDE — toca arquitetura/modularidade, muda contrato de interface, exige nova decisão técnica ou altera responsabilidades de múltiplos SIs. Adicionar o teste de regressão do defeito, por si só, continua sendo correção delimitada. Fix minimo nao cobre.
- **Acao:** NAO aplicar fix minimo. Levar a triagem `TRIVIAL vs. ESTRUTURAL` ao humano (`correcao-estrutural-vs-minima`) e, no veredito ESTRUTURAL, devolver o sinal `re-plano-necessario` para reabrir o plan-phase (`sdd-spec`) com novos SIs mesclados + `spec.md`/`contract.md`/catalogo atualizados. E o CAMINHO NORMAL de correcao estrutural, nao excecao.

---

## 2. Circuit Breaker de Tres Tentativas (3-Fixes Rule)

> **Regra de Ouro do MiniBrain:**
> "Se 3 tentativas consecutivas de correcao falharem no mesmo ciclo, pare de tentar consertos pontuais e questione a arquitetura ou a especificacao da feature."

Quando o contador de retries atingir 3:

O contador é do episódio de correção, não de uma hipótese. Registre cada tentativa, hipótese e resultado no relatório; a retomada lê esse histórico. Mudar de hipótese ou sessão não reinicia o contador. Um novo episódio exige decisão da revisão humana ou plano corrigido que resolva o bloqueio, com referência registrada.

1. O `sdd-fix-runner` interrompe o loop de correcao.
2. Emite alerta de **DISJUNTOR DISPARADO**:
   ```text
   [CIRCUIT BREAKER DISPARADO] Feature F<ID> falhou em 3 tentativas de correcao.
   Diagnostico: A falha recorrente exige revisar as hipóteses de modelagem, infraestrutura e contrato; o contador não demonstra sozinho uma causa estrutural.
   Acao: Escale para revisao humana com o diff, a fonte de aceite e o relatorio das tres tentativas.
   Se houver revisao de codigo, forneca esses artefatos a sdd-codereview; ela recebe diff/branch/PR e contexto SDD.
   ```
3. Registre o bloqueio e a evidência no relatório da correção, preservando o progresso e as decisões de integração existentes.
