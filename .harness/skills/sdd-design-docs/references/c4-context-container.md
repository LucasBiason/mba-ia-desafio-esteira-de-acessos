# c4-context-container

> Referência interna: montar o C1 (System Context) e o C2 (Container) fiel ao design doc, com atores, sistemas externos, System Boundary e relacoes bem nomeadas.

Esta reference cobre O QUE e cada nivel e COMO monta-lo. A decisao de SE gerar fica em `quando-gerar`; o encaixe no fluxo e a renderizacao ficam em `integracao-sdd`.

---

## 1. O modelo C4 em duas camadas altas

O C4 organiza a arquitetura em niveis progressivos de zoom, cada um respondendo a uma pergunta. Esta skill trabalha somente os dois primeiros:

| Nivel | Pergunta que responde                                 | Elementos                                  |
| ----- | ----------------------------------------------------- | ------------------------------------------ |
| C1    | Qual o papel do sistema? Quem usa? Com o que integra? | atores, sistema central, sistemas externos |
| C2    | Quais os blocos executaveis? Como se comunicam?       | containers (blocos), protocolos, boundary  |

Leitura progressiva: o C2 da zoom no C1 e aprofunda, nao substitui. E como ampliar um mapa (pais -> cidade).

---

## 2. C1 - System Context

### 2.1 Definicao

O C1 e a **visao externa**: o sistema aparece como uma unica caixa no centro e, ao redor, quem o usa e com quais sistemas ele se integra. E o nivel mais alto, ideal para **alinhamento entre times** (dev, produto, seguranca), porque nao carrega detalhe tecnico interno.

### 2.2 Elementos

- **Person** - atores humanos que interagem (ex.: usuario final, integrador/desenvolvedor).
- **System** - o sistema central, a caixa unica no meio.
- **System_Ext** - outros sistemas diretamente integrados, fora da responsabilidade do sistema em foco. Persistência própria aparece no detalhamento C2, sem virar sistema externo por ser um banco.
- **System Boundary** - borda tracejada que separa "o que e o sistema" de "o que apenas interage com ele". Tudo dentro e responsabilidade do sistema; tudo fora e dependencia/ator.
- **Rel** - relacao nomeada entre elementos.

### 2.3 Relacoes: verbo + proposito

No C1, cada seta carrega **verbo + proposito da interacao**, sem protocolo (protocolo e detalhe de C2). Exemplos de rotulo:

- "invoca endpoints protegidos"
- "integra e configura"
- "le/atualiza estado"
- "exporta metricas e traces"

### 2.4 Anotacao de proposito

Quando o "sistema" central e uma biblioteca embutida (in-process) e nao um servico autonomo, anote isso no rotulo da caixa central (ex.: "SDK in-process"). Deixa claro que aquela caixa nao e um servico externo, evitando confusao de leitura.

### 2.5 Receita do C1

1. Coloque o sistema no centro como caixa unica (`System`).
2. Liste os atores que interagem (`Person`).
3. Liste os sistemas externos integrados (`System_Ext`).
4. Desenhe o `System_Boundary` ao redor do que e o sistema.
5. Conecte com `Rel`, cada uma com verbo + proposito, no sentido que o documento descreve.

### 2.6 Esqueleto textual (fonte para renderizacao)

```plantuml
@startuml C1
!include <C4/C4_Context>
Person(ator1, "Usuario Final", "Invoca as funcoes expostas")
Person(ator2, "Integrador", "Integra e configura o sistema")
System_Boundary(b, "Sistema") {
  System(core, "Sistema Central", "Proposito em uma linha")
}
System_Ext(estado, "Storage Compartilhado", "Mantem estado")
System_Ext(obs, "Observabilidade", "Coleta metricas e traces")
Rel(ator1, core, "Invoca funcoes")
Rel(ator2, core, "Integra/configura")
Rel(core, estado, "Le/atualiza estado")
Rel(core, obs, "Exporta metricas/traces")
@enduml
```

> Os nomes acima sao placeholders neutros. Substitua pelos elementos reais do design doc, sem inventar.

---

## 3. C2 - Container

### 3.1 Definicao

O C2 detalha aplicações e armazenamentos do sistema, suas responsabilidades, tecnologias e comunicação. Mostra a estrutura lógica; réplicas, hosts e topologia por ambiente pertencem a diagramas de implantação quando necessários.

### 3.2 Container C4 != Docker

Ponto critico: "container" no C4 **nao e um container Docker**. Representa uma aplicação ou armazenamento de dados; implantação separada não é um requisito. Um servico HTTP, um banco de dados, uma fila e uma aplicacao SPA sao, cada um, um container C4 - independentemente de rodarem ou nao em Docker.

### 3.3 Fronteira do sistema

- Dentro: aplicações e armazenamentos que compõem o sistema e estão sob sua responsabilidade. Pode haver vários containers internos.
- Fora: atores e outros sistemas com responsabilidade independente, comprovados pelas fontes.
- Banco, arquivo local ou fila não se tornam externos por persistirem dados, rodarem em outro processo ou usarem hospedagem gerenciada. Declare a fronteira e justifique a classificação.
- Biblioteca incorporada pertence à aplicação que a executa. Um arquivo de dados pode aparecer como armazenamento interno; não invente serviço remoto ou protocolo de rede para SQLite local.

### 3.4 Relacoes: verbo + protocolo

No C2, cada seta carrega **verbo + protocolo**, deixando explicito o tipo de comunicacao. Exemplos:

- "coleta metricas / HTTP pull (scrape)"
- "le/atualiza estado / TCP-TLS"
- "exporta traces / OTLP"

### 3.5 Anotacoes tecnicas

O C2 admite anotacoes tecnicas no rotulo do container principal, sempre como texto descritivo (rotulo), nunca como codigo:

- estrategia de storage (ex.: cache com scripts para atomicidade, ou memoria com locks por chave);
- estrategias de algoritmo (ex.: janela fixa, token bucket);
- cabecalhos/contratos expostos (ex.: cabecalhos padronizados de limite e de retry).

Essas anotacoes vem do documento; nao as invente.

### 3.6 Receita do C2

1. Liste os blocos executaveis do sistema (servicos, apps, bancos, filas).
2. Classifique cada aplicação e armazenamento pela fronteira de responsabilidade; separe os sistemas externos reais, sem supor que todo bloco secundário seja externo.
3. Para cada comunicacao, escreva verbo + protocolo.
4. Adicione anotacoes tecnicas relevantes do documento.
5. Valide fronteiras, estado incorporado, comunicação e sentido das setas contra o documento e suas fontes.

### 3.7 Esqueleto textual (fonte para renderizacao)

```plantuml
@startuml C2
!include <C4/C4_Container>
System_Boundary(b, "Sistema") {
  Container(svc, "Aplicacao", "Runtime confirmado", "Executa as regras do sistema")
  ContainerDb(estado, "Persistencia propria", "Tecnologia confirmada", "Mantem os dados do sistema")
}
System_Ext(metricas, "Coletor de Metricas", "Coleta metricas")
System_Ext(traces, "Coletor de Traces", "Recebe traces")
Rel(metricas, svc, "Coleta metricas", "HTTP pull")
Rel(svc, estado, "Le/atualiza dados", "Mecanismo confirmado")
Rel(svc, traces, "Exporta traces", "OTLP")
@enduml
```

> O exemplo não exige banco nem coletores. Inclua apenas elementos comprovados, mantenha a fronteira da persistência real e use o mecanismo local ou remoto documentado. O coletor ilustrado usa pull; mude o sentido se a fonte registrar outra interação.

---

## 4. Fidelidade ao documento

- O diagrama reflete o design doc/FDD, nao a intuicao de quem desenha.
- Se o documento diz que o coletor faz pull do servico, a seta vai do coletor para o servico - mesmo que "pareca" que deveria ser o oposto.
- Nao inventar atores, sistemas, blocos, protocolos ou fluxos que o documento nao descreve.
- Quando faltar informacao para nomear uma relacao, reporte a lacuna (ver `quando-gerar`), nao adivinhe.

---

## 5. Checklist de saida

C1:

- [ ] Sistema central desenhado como caixa unica.
- [ ] Todos os atores (`Person`) do documento presentes.
- [ ] Todos os sistemas externos (`System_Ext`) do documento presentes.
- [ ] System Boundary desenhado.
- [ ] Toda relacao com verbo + proposito, no sentido do documento.

C2:

- [ ] Blocos executaveis listados como containers (nao Docker por definicao).
- [ ] Aplicações e armazenamentos classificados por responsabilidade; persistência própria dentro da fronteira e sistemas externos reais fora.
- [ ] Toda relacao com verbo + protocolo.
- [ ] Anotacoes tecnicas vindas do documento (sem codigo real).
- [ ] Sentido das setas validado contra o FDD.

Referência conceitual: [containers e armazenamentos no C4](https://c4model.com/abstractions/container) e [escopo do diagrama C2](https://c4model.com/diagrams/container).
