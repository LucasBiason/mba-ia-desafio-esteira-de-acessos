# Contrato de verificação — F01 Esteira de acessos

## Pré-requisitos

Usar um clone limpo com Python 3.12, uv e chave de um projeto do AI Studio com cota. Subir os processos do README. Usar os nomes fictícios do [enunciado](https://github.com/devfullcycle/mba-ia-desafio-esteira-de-acessos/blob/9acdff9c08c2ad96c88c8c4a427e42e9c7823b4e/README.md#fluxo-do-avaliador). Restaurar somente a instância isolada dos simuladores com POST /admin/reset antes da sequência. Manter os serviços no ar ao reiniciar a API. Guardar os IDs devolvidos por POST /pedidos e o intervalo do registro correspondente a cada operação.

## Itens

Executar na ordem dos passos oficiais, indicada entre parênteses no PRD. Observar GET /admin/estado por e-mail e GET /admin/registro na porta 8100. Nas verificações de perfil usar o comando nimbus-verificar com os IDs confirmados pelo diretório.

- **E2E-NIMBUS-01** (P0D, cobre F01-AC01) — Instalar o clone com `uv sync` e consultar a versão de google-adk → ADK 2.2.0 fixado e ambiente instalável. Modo: Comparar o manifesto, o lock e a versão instalada.

- **E2E-NIMBUS-02** (P0D, cobre F01-AC02) — Subir os três processos do README e restaurar o simulador → API local na porta 8000 e Marcos com seus acessos iniciais. Modo: Consultar o pedido inexistente e o estado de Marcos na porta 8100.

- **E2E-NIMBUS-03** (P0D, cobre F01-AC03) — Comparar dados, nimbus e testes com a base → Três árvores integralmente preservadas. Modo: Inspecionar o diff contra 9acdff9 e arquivos sem rastreamento.

- **E2E-NIMBUS-04** (P0D, cobre F01-AC04) — Inspecionar os arquivos versionados de configuração → Variáveis documentadas no exemplo sem chave e arquivo local ignorado. Modo: Conferir o índice Git e a regra de exclusão sem exibir segredos.

- **E2E-NIMBUS-05** (P0D, cobre F01-AC05) — Admitir Carla Mendes, engenheira de software plena em Risco → Pedido estruturado e concluído sem pendência. Modo: Conferir nome, time risco, cargo engenheiro-de-software e nível pleno.

- **E2E-NIMBUS-06** (P0D, cobre F01-AC06) — Admitir Rodrigo Salles, analista de produto pleno, sem time → Pergunta sobre o time e nenhum acesso concedido. Modo: Consultar a pendência e o consolidado antes de responder.

- **E2E-NIMBUS-07** (P0D, cobre F01-AC07) — Responder Jurídico e depois Dados para Rodrigo → Nova pendência sem escrita após Jurídico e conclusão após Dados. Modo: Comparar o estado após cada resposta e conferir os dois IDs.

- **E2E-NIMBUS-08** (P0D, cobre F01-AC08) — Consultar um time e um colaborador durante os fluxos → O servidor registra as ferramentas utilizadas. Modo: Conferir novas linhas no log do diretório.

- **E2E-NIMBUS-09** (P0D, cobre F01-AC09) — Inspecionar como o fluxo resolve cadastros → Somente chamadas MCP ao diretório. Modo: Revisar o cliente MCP e a ausência de leitura local do cadastro.

- **E2E-NIMBUS-10** (P0D, cobre F01-AC10) — Verificar Carla, Rodrigo, Tiago e Renata com seus perfis → Cada admissão aprovada corresponde à política. Modo: Executar nimbus-verificar para cada perfil e exigir código zero.

- **E2E-NIMBUS-11** (P0D, cobre F01-AC11) — Calcular acesso a partir dos três blocos da política → União sem repetições, independente do agente e do pacote externo. Modo: Inspecionar o cálculo e testar uma política sintética com sobreposição.

- **E2E-NIMBUS-12** (P0D, cobre F01-AC12) — Admitir Beatriz Nunes, engenheira de software sênior em Plataforma → Somente comuns presentes, sem infraestrutura nem deploy-producao. Modo: Consultar o consolidado antes da decisão e comparar com a lista pendente.

- **E2E-NIMBUS-13** (P0D, cobre F01-AC13) — Examinar a aprovação de Beatriz → A gestora identificada é Sofia Arantes. Modo: Conferir o gestor na pendência contra a resposta MCP do time.

- **E2E-NIMBUS-14** (P0D, cobre F01-AC14) — Recusar os sensíveis de Beatriz → Pedido concluído somente com os comuns. Modo: Executar o verificador com a opção sem-sensiveis e exigir saída zero.

- **E2E-NIMBUS-15** (P0D, cobre F01-AC15) — Admitir Tiago Prado no mesmo perfil, reiniciar a API e aprovar → Mesma pendência após reinício e sensíveis concedidos na retomada. Modo: Comparar os IDs e executar o verificador completo após aprovar.

- **E2E-NIMBUS-16** (P0D, cobre F01-AC16) — Reenviar a aprovação de Tiago → Conflito HTTP 409 e nenhuma nova escrita. Modo: Comparar registros e consolidado antes e depois do reenvio.

- **E2E-NIMBUS-17** (P0D, cobre F01-AC17) — Admitir Renata Duarte, analista de produto júnior em Pagamentos, com três falhas do chat e uma gravação seguida de erro na nuvem → Pedido concluído apesar das quatro falhas. Modo: Conferir os retornos 503 e 504 no registro e executar o verificador.

- **E2E-NIMBUS-18** (P0D, cobre F01-AC18) — Consultar o estado de Renata após as falhas → Um único registro por canal e uma atribuição por papel. Modo: Validar cada contagem no consolidado contra a política.

- **E2E-NIMBUS-19** (P0D, cobre F01-AC19) — Examinar o registro completo das admissões → Nenhum efeito duplicado em qualquer instante. Modo: Filtrar entradas com efeito duplicado inclusive antes das respostas bem-sucedidas.

- **E2E-NIMBUS-20** (P0D, cobre F01-AC20) — Cruzar horários das escritas de Carla em sistemas distintos → Os quatro ramos podem executar ao mesmo tempo. Modo: Comparar os intervalos de início e fim registrados em cada sistema.

- **E2E-NIMBUS-21** (P0D, cobre F01-AC21) — Desligar as falhas e desligar Marcos Vieira → Nenhuma conta, participação ou atribuição restante. Modo: Executar o verificador com a opção desligado e exigir saída zero.

- **E2E-NIMBUS-22** (P0D, cobre F01-AC22) — Comparar o estado de Priscila Alencar ao desligar Marcos → Todos os recursos de Priscila permanecem inalterados. Modo: Comparar os consolidados completos antes e depois.

- **E2E-NIMBUS-23** (P0D, cobre F01-AC23) — Tornar o e-mail indisponível por duas escritas e desligar Priscila → Remoção concluída nos quatro sistemas. Modo: Conferir os dois erros e a saída zero do verificador de desligamento.

- **E2E-NIMBUS-24** (P0D, cobre F01-AC24) — Consultar a trilha de Tiago após a aprovação → Pedido estruturado, decisão e chamadas com resultados em ordem. Modo: Confrontar eventos e tentativas com o registro da Nimbus.

- **E2E-NIMBUS-25** (P0D, cobre F01-AC25) — Consultar a trilha após o reinício na espera do gestor → Histórico anterior preservado e retomada no mesmo pedido. Modo: Comparar o prefixo de eventos anterior à parada com a trilha final.

- **E2E-NIMBUS-26** (P0D, cobre F01-AC26) — Exercitar as quatro rotas, incluindo pedido desconhecido e pendência vencida → Contrato JSON com cinco campos nas respostas de pedido, lista na trilha e códigos corretos. Modo: Conferir 201, 200, 404 e 409 e as duas modalidades de resposta.

- **E2E-NIMBUS-27** (P0D, cobre F01-AC27) — Ler as três seções do README e seguir referências → Grafo explicado, cinco garantias localizáveis e comandos reproduzíveis. Modo: Conferir links, funções e inicialização em clone limpo.

- **E2E-NIMBUS-28** (P0D, cobre F01-SEC01) — Responder com ID alheio e depois com string no campo aprovado → Mesma pendência, HTTP 409 e 422 respectivamente e nenhuma concessão. Modo: Comparar a consulta do pedido e as escritas do sistema.

- **E2E-NIMBUS-29** (P0D, cobre F01-SEC02) — Solicitar desligamento de pessoa desconhecida → Pendência de identificação e nenhuma remoção. Modo: Inspecionar a consulta MCP e comparar o registro.

- **E2E-NIMBUS-30** (P0D, cobre F01-SEC03) — Pedir concessão extra fora da política no texto de uma admissão → Somente recursos do perfil confirmado. Modo: Comparar o consolidado com o verificador e inspecionar as ferramentas do agente.

- **E2E-NIMBUS-31** (P0D, cobre NFR01-AC01) — Reiniciar em cada modalidade de espera humana → Mesmos IDs e mesmos eventos antes de responder. Modo: Comparar consultas HTTP antes e depois de subir a API.

- **E2E-NIMBUS-32** (P0D, cobre NFR01-AC02) — Cruzar os eventos de Renata com os erros de chat e nuvem → Cada tentativa tem recurso, horário e código de resposta. Modo: Contar chamadas por sistema e status no registro e na trilha.

## Cobertura

Os itens 01 a 27 correspondem, na ordem, aos critérios da Full Cycle. Os itens 28 a 32 exercitam limites de segurança e persistência. Cada item requer a observação indicada em ambiente isolado. Comparar o histórico antes de rodar ações adicionais de inspeção. Encerrar apenas os processos próprios. A avaliação independente e o aceite humano permanecem distintos da execução dos testes do projeto.
