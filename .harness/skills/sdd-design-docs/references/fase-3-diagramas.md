# Fase 3 — diagramas e modelo conceitual

Os diagramas explicam a arquitetura e as decisões levantadas nas fases 1 e 2. Não substituem o texto nem autorizam novas escolhas. Consulte `.harness/guidelines/diagram-generation/GUIDELINE.md` para sintaxe, legibilidade e validação.

| Pergunta | Diagrama e referência |
| --- | --- |
| Quem usa o sistema e com quais sistemas ele se relaciona? | C1: `c4-context.md` e `c4-context-container.md`. |
| Quais aplicações, serviços e armazenamentos o compõem? | C2: mesmas referências e `camadas-fronteiras.md`. |
| Quais entidades, agregados e vínculos sustentam mais de uma feature? | Modelo conceitual e ER: `data-model.md` e `data-model-entidades.md`. |
| Por onde circulam os dados e onde são transformados ou persistidos? | Fluxo de dados/DFD na seção de fluxos do documento de arquitetura, com processos, atores e armazenamentos justificados pelas fontes. |
| Como uma decisão muda um fluxo relevante? | Sequência ou antes/depois conforme a guideline e as fontes da decisão. |

1. Selecione apenas as visões previstas no plano. Para cada figura, indique público, pergunta, escopo e fontes.
2. C1 separa atores, sistema e dependências externas, com relações nomeadas por verbo e propósito. C2 detalha unidades executáveis e protocolos confirmados. Container C4 não implica container Docker.
3. Quando houver domínio compartilhado, defina tabela de entidades, identidades, cardinalidades e limites de agregados antes de produzir ER. Modelo conceitual não é migration ou schema físico.
4. Confronte cada nó e relação com as fontes e os ADRs. Não invente protocolos, componentes ou o sentido de chamadas. Sem informação suficiente, explicite a lacuna e retorne à fase responsável.
5. Confira sintaxe pelo renderizador disponível. Se ele não estiver disponível, faça revisão textual e relate que a renderização não foi verificada; não invente sucesso de ferramenta.
6. Confira legibilidade, fronteiras, nomes, direção das setas e consistência entre vistas. Figuras e tabela de entidades devem expressar a mesma verdade.

Saída: fontes dos diagramas e resultado real da verificação, prontas para integração no documento da fase 4. Visões opcionais omitidas têm justificativa, sem diagrama de enfeite ou placeholder.
