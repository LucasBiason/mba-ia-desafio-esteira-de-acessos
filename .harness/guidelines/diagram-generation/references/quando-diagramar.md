# Quando diagramar — o gate (deve / nao deve) + fronteira + checklist

> Referência da guideline: decidir **SE** algo merece um diagrama, antes de escolher o tipo. Este e o gate obrigatório da guideline. So depois de aprovado aqui e que se vai a `c4-model.md` (arquitetura) ou `mermaid-catalog.md` (tipo / sintaxe). Fundamento: parcimonia do C4 (Component / Code "so se agregar valor") + catalogo Mermaid por proposito, com densidade controlada (poucos diagramas, escolhidos por relevancia).

## Teste de valor (obrigatorio, roda primeiro)

_"Este diagrama substitui um texto confuso, uma tabela ou uma leitura de codigo — reduzindo a carga cognitiva do leitor?"_

- **Nao** -> PARE. Entregue a alternativa textual (frase, lista ou tabela). Nao gere.
- **Sim** -> siga para os filtros abaixo.

Corolario: o **documento e a fonte de verdade**; o diagrama e uma **projecao** dele. Nunca inventar node, relacao ou estado que nao esteja no texto do artefato (no fabrication).

## DEVE virar diagrama (>= 1 verdadeiro)

1. **Arquitetura / containers.** Multiplos servicos, apps ou stores e como se conectam -> **C4 Context / Container**.
2. **Fluxo com ramificacao, loop ou concorrencia.** Decisoes, caminhos paralelos, juncoes -> **flowchart**.
3. **Maquina de estados.** Entidade com estados nomeados e transicoes por evento, incluindo transicoes proibidas -> **stateDiagram-v2**.
4. **Modelo de dados com relacoes.** >= 2 entidades com cardinalidade / FKs -> **erDiagram**.
5. **Sequencia de integracao.** >= 2 participantes trocando mensagens em ordem temporal relevante (async, retry, timeout, auth) -> **sequenceDiagram**.
6. **Estrutura OO nao-obvia.** Hierarquias, interfaces, relacoes entre tipos que a leitura de codigo nao entrega de imediato -> **classDiagram** (nivel Code, com parcimonia).

## NAO DEVE virar diagrama

1. **Sequencia linear trivial.** Passos sem ramo (A->B->C) -> uma frase ou lista numerada.
2. **Algo que uma tabela expressa melhor.** Comparacoes, matrizes de config, campos de uma unica entidade, mapeamento chave->valor -> tabela Markdown.
3. **Codigo obvio.** Uma classe com dois campos, uma funcao de tres linhas, um DTO trivial -> nao desenhe o obvio (anti-padrao "Code diagram" que o proprio C4 desencoraja fora de componentes criticos).
4. **Diagrama decorativo.** Existe so para "a doc parecer completa / bonita", sem responder pergunta nenhuma -> remova.
5. **Detalhe volatil no nivel errado.** Deploy / clustering / failover **nao vao** no Container diagram; estados que sao so passos lineares **nao** viram state machine.
6. **Repeticao de outro diagrama.** Se ja existe um que cobre a informacao, nao duplique em outra notacao.

## Exemplos de fronteira (o coracao do criterio)

**F1 — Login simples.** "Usuario informa email e senha, sistema valida, entra." -> **NAO** (linear trivial; uma frase). _Vira diagrama_ com OAuth / 2FA / refresh-token e ida-e-volta entre 3 servicos -> `sequenceDiagram`.

**F2 — Status de pedido.** So uma **lista** de status -> tabela. Com **transicoes com regras** (`pago` nao volta a `pendente`; so `pago` pode ir a `enviado`) -> `stateDiagram-v2` (as transicoes proibidas carregam informacao). O diferencial de um state diagram e que o comportamento **depende do estado atual**, nao so do evento.

**F3 — Uma tabela de banco com 5 colunas.** -> **NAO** `erDiagram`; tabela Markdown. _Vira `erDiagram`_ quando surge a segunda entidade com FK e cardinalidade (Pedido 1:N Item).

**F4 — Config de ambientes (dev / staging / prod x variaveis).** -> **NAO** diagrama; **tabela** e superior (comparacao em grade).

**F5 — "Desenhe as classes do modulo de pagamento".** 1 classe com 2 metodos -> **NAO** (codigo obvio). Interface `PaymentGateway` + 3 implementacoes + strategy -> `classDiagram` (nivel Code, justificado por componente complexo / critico).

**F6 — Pipeline ETL "extrai, transforma, carrega".** Linear puro -> lista. Com branch de validacao ("se schema invalido -> dead-letter queue; senao -> load") -> `flowchart`.

**F7 — Arquitetura com API + Front + Postgres + Redis + worker.** -> **SEMPRE** diagrama -> `C4Container` (5 containers e relacoes; retorno alto, recomendado por padrao).

**F8 — "Detalhe o deploy: 3 replicas atras do load balancer".** -> **NAO** entra no Container diagram (regra C4); vai para **deployment diagram** separado.

**F9 — Fluxo com 2 chamadas assincronas concorrentes que se juntam.** -> Concorrencia / juncao -> `flowchart` (fork / join) ou `sequenceDiagram` com `par` se a ordem temporal das mensagens importa.

## Arvore de decisao (resumo acionavel)

```
Preciso comunicar algo. E melhor como diagrama?
|
+- E passo-a-passo linear sem ramo? ............ NAO -> frase / lista
+- E comparacao / grade / campos de 1 entidade?  NAO -> tabela Markdown
+- E codigo obvio (classe / funcao trivial)? .... NAO -> mostrar o codigo
+- E so decorativo? ............................. NAO -> remover
|
+- Passou nos filtros -> qual tipo?
     +- Sistemas / apps / stores e conexoes? .... C4 (Context->Container->[Component->Code])
     +- Fluxo com decisao / loop / paralelo? ..... flowchart
     +- Estados nomeados + transicoes por evento?  stateDiagram-v2
     +- Entidades + relacoes / cardinalidade? .... erDiagram
     +- >=2 participantes trocando msgs em ordem?  sequenceDiagram
     +- Estrutura OO nao-obvia (componente critico)? classDiagram (nivel Code, raro)
```

## Checklist antes de gerar

- [ ] Passou no teste de valor (substitui texto confuso / tabela / leitura de codigo).
- [ ] Nao e nenhum dos 6 casos "NAO DEVE".
- [ ] O tipo escolhido bate com o proposito (ver `mermaid-catalog.md`).
- [ ] Se e arquitetura, escolhi o nivel C4 com parcimonia (Context + Container por padrao; ver `c4-model.md`).
- [ ] Os nodes saem da lista de componentes / file paths do artefato (nao inventados).
- [ ] Tem titulo e direcao explicita; labels seguem a regra de aspas.

**Padrao de saida (parcimonia C4 + densidade controlada):** por padrao gere **Context + Container**; adicione fluxo / estado / ER / sequencia **apenas** quando um gatilho "DEVE" disparar; gere **Component** so com justificativa de valor; gere **Code / classDiagram** apenas para componente critico ou sob pedido. Preferir poucos diagramas de alto valor a muitos diagramas redundantes.
