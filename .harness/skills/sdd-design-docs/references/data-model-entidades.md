# data-model-entidades

> Referência interna: montar o modelo de dados conceitual/logico - entidades,
> atributos conceituais, agregados, relacionamentos, cardinalidade e chaves. Nada de banco fisico.

## Objetivo

Produzir a tabela de verdade do dominio que alimenta o `erDiagram` e o corpo do
`docs/design/data-model.md`. Este e o modelo que **transcende UMA feature**: descreve o dominio inteiro
em nivel conceitual/logico. O "como implementar a feature X" fica no spec/FDD daquela feature; o "como a
tabela e criada" fica na stack/LLD.

## 1. O que e uma entidade aqui

Entidade = coisa do dominio com **identidade** propria e ciclo de vida. Regra minima por entidade:

- **Nome** no singular, em termo de dominio (nao termo de banco).
- **Identidade conceitual** (o ID/chave logica que a distingue - nao precisa dizer se e UUID ou serial).
- **Responsabilidade** em uma frase (o que ela representa no dominio).
- **Atributos conceituais** relevantes (so os que importam para entender o modelo, nao a coluna toda).

Distinga da forma do codigo: um **class diagram** mostra classes/metodos/comportamento (forma e
responsabilidade do codigo); um **ER diagram** mostra **dados** (entidades, atributos, chaves,
relacionamentos). Este doc e o lado ER - o modelo de dados, nao a estrutura de classes.

## 2. Value object x entidade x agregado (vocabulario ddd-tatico)

Use o guideline `ddd-tatico` para os termos; resumo operacional:

- **Value object:** identificado pelo valor, sem identidade propria (ex.: um intervalo, uma faixa, um
  par de coordenadas). Nao vira entidade solta - mora dentro da entidade/agregado dono.
- **Entidade:** tem identidade e muda ao longo do tempo mantendo a mesma identidade.
- **Agregado:** cluster de entidades + value objects tratado como uma unidade de consistencia. Tem uma
  **raiz de agregado** (aggregate root) - a unica porta de entrada. De fora, referencia-se o agregado
  **pela raiz (por ID)**, nunca o interior direto.

Marque no doc, por agregado: a raiz e o que esta dentro da fronteira. Isso guia o que pode referenciar o
que - e um dos itens do Gate.

## 3. Relacionamentos e cardinalidade (obrigatorio)

Todo relacionamento leva **cardinalidade explicita**. Notacao conceitual e a do ER:

| Relacao | Leitura            | Regra                                                               |
| ------- | ------------------ | ------------------------------------------------------------------- |
| 1:1     | um-para-um         | raro; questione se nao e a mesma entidade ou um value object.       |
| 1:N     | um-para-muitos     | o lado N carrega a referencia para o lado 1.                        |
| N:N     | muitos-para-muitos | **exige entidade associativa** quando o par tem atributos proprios. |

Entidade associativa: quando dois lados se relacionam N:N e o vinculo carrega dados proprios (ex.: uma
atribuicao que liga uma politica a um servico e guarda quando/por-quem), crie uma entidade no meio
(ex.: uma "atribuicao/assignment") com chave conceitual composta pelos IDs dos dois lados.

## 4. Tabela de entidades (formato do doc)

Monte esta tabela no corpo do doc, antes do diagrama:

```text
| Entidade   | Identidade | Responsabilidade (1 frase) | Atributos conceituais | Agregado (raiz?) |
| ---------- | ---------- | -------------------------- | --------------------- | ---------------- |
| Politica   | id         | Regra de limite aplicavel  | estrategia, limite    | Politica (raiz)  |
| Janela     | id         | Faixa de tempo da regra    | tamanho               | Politica         |
| Servico    | id         | Consumidor da regra        | nome                  | Servico (raiz)   |
| Atribuicao | (pol,serv) | Liga politica a servico    | -                     | Atribuicao(raiz) |
```

E a tabela de relacoes:

```text
| A          | Cardinalidade | B          | Verbo    |
| ---------- | ------------- | ---------- | -------- |
| Politica   | 1:N           | Atribuicao | define   |
| Servico    | 1:N           | Atribuicao | recebe   |
| Politica   | 1:1           | Janela     | usa      |
```

(O exemplo acima e ilustrativo/neutro; substitua pelo dominio real.)

## 5. Passar para o diagrama

Construa o `erDiagram` a partir das duas tabelas acima seguindo a guideline `diagram-generation`, que
gera o bloco `erDiagram` Mermaid e valida a sintaxe. Confira depois que o diagrama tem exatamente as
mesmas entidades, cardinalidades e verbos - sem elemento a mais (no fabrication).

Forma do bloco que voltara (ilustrativa):

````text
```mermaid
erDiagram
    POLITICA ||--o{ ATRIBUICAO : define
    SERVICO  ||--o{ ATRIBUICAO : recebe
    POLITICA ||--|| JANELA : usa
    POLITICA { string id  string estrategia  int limite }
    JANELA   { string id  duration tamanho }
    ATRIBUICAO { string politica_id  string servico_id }
```
````

## Checklist desta referência

- [ ] Cada entidade: nome de dominio, identidade, responsabilidade em uma frase, atributos conceituais.
- [ ] Value objects nao viram entidade solta; ficam dentro do dono.
- [ ] Fronteira de agregado marcada, com raiz por agregado; referencia externa so pela raiz/ID.
- [ ] Cardinalidade em todo relacionamento; N:N com atributos vira entidade associativa.
- [ ] Tabela de entidades + tabela de relacoes prontas para `diagram-generation`.
- [ ] Zero conteudo fisico (sem tipo de coluna de banco, indice, DDL, migration).
