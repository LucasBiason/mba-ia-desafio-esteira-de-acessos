# Test Guide — Diretriz de Engenharia e Criterio de Valor de Testes

> Diretriz transversal do MiniBrain para governanca de testes com IA. O objetivo central nao e inflar numeros de cobertura, mas garantir protecao real de comportamento, prevenir falsas sensacoes de seguranca e orientar o agente no desenho e na auditoria da suite de testes.

---

## 1. Principios Fundamentais e Regras de Ouro

- **Quantidade nao e cobertura:** Milhares de testes faceis e triviais podem alcancar 90% de cobertura de linhas e ainda assim deixar desprotegidos os exatos cenarios que quebram a aplicacao em producao (sad paths, race conditions, falhas de autorizacao).
- **Um teste enganoso e pior do que a ausencia explicita de teste:** A ausencia deixa a lacuna visivel para os engenheiros; o teste enganoso ou mal modelado esconde a lacuna sob uma barra verde falsa.
- **Se o nome do teste exige um "e", duas responsabilidades foram misturadas:** Um teste deve testar um unico conceito observavel. Nomes compostos indicam testes frageis com multiplos pontos de falha nao correlacionados.
- **Mock Health — No maximo tres mocks por teste:** Se um teste unitario exige mais de 3 mocks (ex.: router, context, api, store, hooks), ele esta modelando dependencias demais e comportamento de menos. O teste vira um espelho da implementacao interna e so prova que os mocks sao coerentes entre si. Nesse caso: refatore a unidade ou reclassifique o teste para integracao com dependencias reais.
- **Cobertura alta sem sad path testado e confianca ilusoria:** Toda funcionalidade critica deve ter testes explicitos de falha (payload invalido, token expirado, violacao de constraint UNIQUE, indisponibilidade externa).
- **A suite herdada e o contrato de equivalencia comportamental:** Em refatoracoes, modernizacoes ou reescritas, a suite existente governa o agente. "Faca estes testes passarem sem violar os anteriores" e a restricao executavel mais potente contra regressoes.
- **A remocao de testes e conservadora:** Em auditorias, um teste apontado pela IA como redundante e apenas uma HIPOTESE. A decisao final de delecao e sempre do engenheiro humano.

---

## 2. Criterio de Valor: Worth Testing vs. Not-Worth Testing

Antes de gerar qualquer teste, o agente deve classificar o alvo segundo a matriz de valor:

| Categoria | O que testar (Worth Testing) | O que NAO testar (Not-Worth Testing) |
| :--- | :--- | :--- |
| **Dominio e Negocio** | Logica de negocio com ramificacoes, maquinas de estado, formulas financeiras, regras de transicao e invariantes. | Getters, setters, DTOs e classes anemicas sem comportamento. |
| **Seguranca e Acesso** | Autenticacao, autorizacao (RBAC/ABAC), rate limiting, sanitizacao contra XSS/SQLi, expiracao de sessoes. | Configuracoes padrao do framework que ja possuem testes no vendor. |
| **Integridade de Dados** | Constraints de banco, transacoes atomicas, rollbacks em falha, migrations e serializacoes criticas. | Validacoes nativas declarativas de bibliotecas (ex.: se o Zod/Pydantic valida string, nao teste o Zod). |
| **Fluxos Criticos** | Operacoes centrais de negocio (checkout, cobranca, emissao de documento, pipeline de processamento). | Smoke tests de renderizacao de componentes UI sem assercoes funcionais. |
| **Resiliencia e Concorrencia** | Race conditions, retries, deadlocks, tratamento de timeouts e circuit breakers em servicos externos. | Comportamentos nativos de render de UI ou estilos CSS (cores, margins, padding). |

---

## 3. Piramide de Testes Pragmatica

A piramide orienta o equilibrio de custo, velocidade e fidelidade:

```
        / \
       /   \        E2E (Poucos, fluxos criticos do usuario,
      / E2E \       headless, screenshots Playwright, caros)
     /-------\
    /         \     INTEGRATION (Partes reais conectadas,
   / Integrat. \    Postgres efemero, MailPit, serializacao)
  /-------------\
 /               \  UNIT (Muitos, logica pura de dominio,
/     Unit        \ rapidos, isolados, mock health <= 3)
-------------------
```

### 3.1 — Nivel Unitario (Unit)
- Focado na logica pura de negocio e branches de decisao.
- Execucao em milissegundos, isolado de I/O externo.
- Respeita o limite operacional de **no maximo 3 mocks**.

### 3.2 — Nivel de Integracao (Integration)
- Valida o contrato e a comunicacao entre fronteiras reais.
- Prefere **dependencias reais** sempre que viavel:
  - Banco de dados de teste efemero (Postgres em container/sqlite com extensao compativel).
  - Servidor de e-mail efemero (ex.: **MailPit**) para verificar envio e payload de mensagens em vez de mockar o transporte.
  - Testes com banco compartilhado devem usar serializacao ou flag correspondente (ex.: `runInBand`) para evitar race conditions entre testes paralelos.

### 3.3 — Nivel de Ponta a Ponta (E2E)
- Validacao dos fluxos de valor da persona de ponta a ponta.
- Guiado por casos de uso e papeis (roles), nao por scripts gravados rigidos.
- Executado via Playwright CLI ou runner headless por padrao; headed apenas para diagnostico interativo.
- Captura obrigatoria de screenshots e logs de console nas falhas (alimentando o veredito do `evaluator`).

---

## 4. Modos de Operacao da Governanca de Testes

### 4.1 — Writing Mode (Geracao de Testes)
1. **Classificacao Previa:** Identifique o que e "worth testing" antes de tocar em qualquer arquivo de teste.
2. **Atomicidade:** 1 conceito observavel por teste. O nome deve refletir o cenario e o resultado esperado sem conectivos de multiplicidade.
3. **Assercoes Tipadas e Determinadas:** NUNCA escreva assercoes genericas como "espera lancar erro". Afirme a classe exata do erro, o codigo de status HTTP ou a constraint violada.
4. **Mock Health Check:** Se ultrapassar 3 mocks, pare e reavalie a arquitetura da unidade ou o nivel do teste.

### 4.2 — Audit Mode (Auditoria de Suite Existente)
A auditoria atua em dois vetores complementares:
1. **Passe 1 — Remocao de Excesso (Eliminacao de Testes Enganosos):**
   - Identifica testes que apenas revalidam o framework ou bibliotecas terceiras.
   - Localiza testes unitarios com over-mock (>3 mocks) que geram falsa seguranca.
   - Emite relatorio de arquivos/testes candidatos a remocao (sujeitos a aprovacao humana).
2. **Passe 2 — Revelacao de Ausencia (Protecao de Lacunas Reais):**
   - Mapeia endpoints, regras de negocio e rotas desprovidas de sad paths.
   - Identifica fluxos concorrentes ou operacoes financeiras/destrutivas sem testes de integridade.
   - Gera backlog priorizado de novos testes necessarios.

---

## 5. Rastreabilidade e Suíte como Contrato

- Toda especificacao de feature (`spec.md`) deve referenciar explicitamente em sua **Secao 7 (Testing Strategy)** quais cenarios da matriz de valor estao sendo cobertos.
- No modo de cerimonia `full`, o `contract.md` formaliza os testes como criterios P0D inegociaveis para o `evaluator`.
