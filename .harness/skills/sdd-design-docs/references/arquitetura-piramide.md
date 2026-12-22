# arquitetura-piramide

> Referência interna: posicionar o HLD na piramide de documentos de design - qual nivel de abstracao ele ocupa, o que cabe nele e o que desce para os niveis abaixo.

## Por que existe a piramide

Documentos de design existem para transformar uma **necessidade difusa** em **direcao tecnica compartilhada**, reduzindo ambiguidade. Existe um nivel estrategico (alto nivel, para decisao) e um nivel de quem implementa (concreto, executavel). A qualidade de um documento e a **adequacao entre profundidade x audiencia x objetivo** - nao "quanto mais detalhe, melhor".

O HLD ocupa a **faixa do meio**: acima do PRD (negocio) e acima do FDD/LLD (implementacao). E o **terreno arquitetural onde as features precisam caber**.

## Os niveis (do negocio ao codigo)

| Nivel       | Documento            | Publico           | Responde                                                         | Nao responde                  |
| ----------- | -------------------- | ----------------- | ---------------------------------------------------------------- | ----------------------------- |
| Negocio     | PRD                  | executivo / PM    | O QUE e POR QUE (valor, features, criterios)                     | como tecnico                  |
| Arquitetura | **HLD (esta skill)** | arquiteto / lider | COMO no sistema (componentes, comunicacao, tecnologias, padroes) | endpoints, contratos, codigo  |
| Feature     | FDD                  | dev / squad       | como a feature se realiza (fluxo detalhado, contratos)           | topologia global do sistema   |
| Baixo nivel | LLD                  | dev que codifica  | assinaturas, schemas, algoritmos                                 | visao de sistema              |
| Decisao     | ADR                  | time tecnico      | por que decidimos X (contexto/opcoes/consequencia)               | narrativa completa da solucao |

O HLD **decompoe depois** em FDD/LLD. Ele **nao e especificacao executavel** - guia; a especificacao concreta (endpoints, contratos, schemas) fica para os niveis abaixo.

## O que fica no HLD (e o que sobe/desce)

- **Sobe para o PRD:** narrativa de negocio, valor, personas, metricas de produto. O HLD **nao repete** isso; foca no "como tecnico". Se o objetivo tecnico do HLD sobrepoe o recorte do PRD, tudo bem citar de forma enxuta, sem reconta-lo.
- **Fica no HLD:** objetivo tecnico, arquitetura geral (topologia/tecnologias/padroes), componentes e responsabilidades, fluxo ponta a ponta, modelo de dados em alto nivel, interfaces **nominais**, transversais (escala/seguranca/observabilidade), riscos.
- **Desce para FDD/LLD:** contrato completo de API, schema de banco executavel, assinaturas reais, algoritmos, codigo. Se a coleta comeca a produzir isso, e sinal de que passou do limite do HLD.

## Representacao tipica: C4 nivel 2 (Container)

O HLD se representa bem no **C4 container**: servicos, APIs, bancos, filas - os blocos executaveis/implantaveis e suas relacoes. "Container" aqui **nao e Docker**: e qualquer unidade que executa codigo ou guarda estado e pode ser implantada separadamente. O nivel de contexto (C1) e detalhe demais para o publico executivo e detalhe de menos para o dev; o container (C2) e o ponto de equilibrio da audiencia do HLD.

## Limite duro

O HLD para onde comeca a especificacao. Sinal de que passou do limite:

- Voce esta escrevendo o corpo completo de um endpoint, o schema executavel de uma tabela ou a assinatura real de uma classe.
- Voce esta detalhando um algoritmo em vez de nomear uma estrategia.

Nesses casos: mostre a **interface nominal** (nome + assinatura conceitual, sem contrato completo) e encaminhe o detalhe para FDD/LLD.

## Always / Never

**Always:** manter o HLD no nivel de sistema (C4 container); adequar profundidade x audiencia x objetivo; mostrar interfaces nominais e modelo de dados em alto nivel; tratar o HLD como insumo que decompoe em FDD/LLD.

**Never:** repetir a narrativa do PRD; descer a contrato/schema/codigo (isso e FDD/LLD); tratar o HLD como especificacao executavel; inflar detalhe achando que "mais detalhe = melhor".
