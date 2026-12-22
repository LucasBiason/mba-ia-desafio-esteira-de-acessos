# Contrato de verificação — F02 Painel operacional

## Pré-requisitos

Usar um ambiente local descartável com o frontend, F01, Gemini real, MCP e simuladores oficiais. A suíte restaura as fixtures no início. Nunca apontar para a prévia compartilhada. Definir `NIMBUS_QA_FRONTEND`, `NIMBUS_QA_API`, `NIMBUS_QA_SISTEMAS` e `NIMBUS_QA_REINICIO` com os destinos do ensaio e o comando em lista JSON que reinicia apenas a API. Confirmar o isolamento antes de definir `NIMBUS_QA_ISOLADO=1`.

Instalar as dependências de `tests/e2e/` e o Chromium do Playwright. Executar `npm --prefix tests/e2e test` com um único trabalhador. Reservar uma instância separada para verificações que alterem o estado fora da sequência.

## Itens

- **E2E-PAINEL-01** (P0D, cobre F02-AC01) — Selecionar os sete exemplos e escrever uma variante de Carla → texto editável e uma criação explícita. Modo: observar o formulário e contar POSTs antes e depois da ação.
- **E2E-PAINEL-02** (P0D, cobre F02-AC02) — Enviar Carla e consultar o ID → oito comuns e situação concluída. Modo: comparar página, JSON e verificador de Risco.
- **E2E-PAINEL-03** (P0D, cobre F02-AC03) — Informar Jurídico e depois Dados para Rodrigo → nova pendência e conclusão após a correção. Modo: comparar IDs e estado sem acessos antes da resposta válida.
- **E2E-PAINEL-04** (P0D, cobre F02-AC04) — Recusar Beatriz e retomar Tiago pelo ID após reinício da API → gestora Sofia Arantes, comuns preservados e sensíveis só para Tiago. Modo: comparar pendência e trilha antes e depois do reinício, aprovar e repetir a resposta pela API. Exigir 409 sem efeito adicional.
- **E2E-PAINEL-05** (P0D, cobre F02-AC05) — Consultar Tiago no pedido e no simulador → decisão anterior às concessões. Modo: conferir a sequência de eventos e a presença de infraestrutura e deploy-producao.
- **E2E-PAINEL-06** (P0D, cobre F02-AC06) — Aplicar falhas da Renata, admitir e desativar falhas → um registro por canal e papel. Modo: conferir três 503 no chat, um 504 na nuvem e nenhum efeito duplicado.
- **E2E-PAINEL-07** (P0D, cobre F02-AC07) — Desligar Marcos e depois Priscila com dois erros de e-mail → remoções completas. Modo: conferir revogados, comparar o estado intermediário de Priscila e exigir saída zero de ambos os verificadores de desligamento.
- **UI-PAINEL-08** (P0D, cobre F02-AC08) — Tentar reenviar durante a espera, consultar ID inexistente e interromper a conexão → sem repetição ou conclusão falsa. Modo: conferir HTTP 404 e alerta visível contendo “não encontrado”, depois recuperar a consulta após restaurar a rede.
- **UI-PAINEL-09** (P0D, cobre F02-AC09) — Usar teclado em larguras de 390 e 1440 pixels → foco, campos e decisões acessíveis. Modo: navegar sem mouse. A 390 × 844, consultar Tiago e exigir situação visível e largura do documento menor ou igual à largura da janela.
- **UI-PAINEL-10** (P0D, cobre F02-SEC01) — Examinar o cliente compilado e as chamadas → nenhuma credencial do provedor exposta. Modo: conferir destinos de negócio na mesma origem sob /api e /simuladores, sem registrar segredos.
- **UI-PAINEL-11** (P0D, cobre F02-SEC02) — Cancelar e depois confirmar o reset em laboratório exclusivo → nenhuma restauração no cancelamento e uma na confirmação. Modo: observar o POST, conferir os acessos iniciais de Marcos e reconsultar a sessão existente.

## Cobertura

As oito jornadas em `tests/e2e/cases/esteira.spec.mjs` percorrem Carla, Rodrigo, Beatriz, Tiago, Renata, os dois desligamentos, a consulta de trilha e estado e o pedido em tela móvel com retorno 404. O cenário independente em `tests/e2e/cases/complementos.spec.mjs` verifica ausência de POST ao escolher exemplos, percurso dos controles por teclado em dois tamanhos e preservação de uma sessão depois da restauração dos simuladores. X01 exige os itens 04 e 05 com serviços reais. Complementar a execução com inspeção do bundle e proxy. Guardar por critério captura, resultado HTTP e estado aplicável na documentação de testes em [tests/evidencias](../../../tests/evidencias/index.html), após conferir o conteúdo publicado. Resultados brutos ficam em `tests/evidencias/execucoes/`. Encerrar apenas os processos próprios. O aceite dos onze itens do painel é separado dos 27 critérios públicos da API.
