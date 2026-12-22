---
spec_template: 1
feature: F02
ceremony: full
prd_source: docs/prd/functional/F02-painel-operacional.md
---

# F02 — Painel operacional

## 1. Visão técnica

O [painel local](../../prd/functional/F02-painel-operacional.md) usa React e Synapse UI em `frontend/`. Consome a [API de F01](../F01-esteira-de-acessos/spec.md#5-contratos-de-interface) e os simuladores fornecidos. Por decisão de produto, a demonstração é independente da avaliação oficial. A segunda onda depende da API conforme o [mapa do PRD](../../prd/index.md#pacotes-e-dependências). A [integração X01](../../prd/index.md#integração-entre-funcionalidades) vincula a consulta e a decisão no navegador à sessão real.

O operador precisa responder a três perguntas distintas. **O que foi solicitado?** O pedido guarda o perfil e o resultado dessa execução. **Por que aconteceu?** A trilha conserva a sequência de decisões e chamadas. **O que existe agora?** A busca por e-mail lê o estado atual dos simuladores. Um desligamento ou uma restauração posterior pode mudar a terceira resposta sem alterar as duas primeiras.

| Entrada do operador | Caminho | Próxima ação |
| --- | --- | --- |
| Admissão ou desligamento em texto | Pedidos → Novo pedido | Editar o exemplo ou escrever, enviar uma vez e guardar o ID |
| Identificador de uma sessão | Pedidos → Consultar por ID | Revisar a situação e a pendência devolvida naquele momento |
| E-mail de uma pessoa fictícia | Simuladores → consulta de conta | Conferir vínculos e a quantidade de registros por canal e papel |
| Ensaio de indisponibilidade | Simuladores → Injeção de falhas | Aplicar a configuração antes do pedido e verificar o efeito pela trilha |

## 2. Impacto arquitetural

```mermaid
flowchart LR
    Operador --> Painel[React e Synapse UI]
    Painel -->|/api| Proxy[Proxy local]
    Painel -->|/simuladores| Proxy
    Proxy -->|/pedidos| API[F01]
    Proxy -->|/admin| Sistemas[Simuladores]
    API --> MCP[Diretório MCP]
    API --> Sistemas
```

A API mantém a decisão de acesso. O proxy restringe os caminhos e remove os prefixos. A credencial do provedor fica no processo da API para evitar exposição ao navegador (F02-SEC01). O reset exige confirmação para evitar perda acidental das fixtures (F02-SEC02). Como o exercício não oferece autenticação, manter os serviços locais e usar apenas pessoas fictícias.

### Caminho de uma aprovação após reinício

A sequência descreve X01 para quem opera ou testa o painel. O [controlador React](../../../frontend/src/hooks/useOrder.ts) envia a decisão associada à consulta mais recente. O [contrato de F01](../F01-esteira-de-acessos/spec.md#5-contratos-de-interface) define como o servidor trata uma resposta desatualizada.

```mermaid
sequenceDiagram
    actor O as Operador
    participant P as Painel
    participant A as API via proxy
    participant S as Simuladores via proxy
    O->>P: Consultar o ID de Tiago após reiniciar a API
    P->>A: GET /api/pedidos/{id}
    A-->>P: Oito comuns e pendência de aprovação
    P->>A: GET /api/pedidos/{id}/trilha
    A-->>P: Histórico da sessão
    O->>P: Aprovar os dois recursos identificados
    P->>A: POST /api/pedidos/{id}/respostas
    alt Pendência vigente
        A-->>P: 200 com pedido concluído
        P->>A: GET /api/pedidos/{id}/trilha
        A-->>P: Decisão seguida das chamadas de concessão
        O->>P: Consultar o e-mail em Simuladores
        P->>S: GET /simuladores/admin/estado
        S-->>P: Time infraestrutura e papel deploy-producao
    else Outra ação já consumiu a pendência
        A-->>P: 409
        P-->>O: Orientar a atualização do pedido
    end
```

O navegador chega aos dois serviços pelo proxy. As consultas ao diretório, a interpretação pelo Gemini e as escritas de acesso pertencem ao backend. A aprovação mostrada no painel simula a ação da gestora indicada pelo diretório. O laboratório não autentica a identidade de quem clica.

## 3. Decisões técnicas

A separação do frontend e do QA na raiz atende ao escopo autorizado e preserva os comandos uv. O proxy de mesma origem separa a distribuição web do contrato Python. [ADR-0004](../../adr/ADR-0004-isolar-painel-na-mesma-origem.md) Compose é opcional. Retirar o painel não exige migração nem alteração de F01. Após perda de conexão, consultar o estado antes de repetir uma escrita.

### Distribuição e transporte

- No desenvolvimento e na prévia do Vite, [vite.config.ts](../../../frontend/vite.config.ts) escuta em `127.0.0.1`, usa porta estrita e desativa CORS. Os destinos padrão de API e sistemas são as portas 8000 e 8100. O proxy admite origens HTTP sem usuário, senha, caminho adicional, consulta ou fragmento.
- Na composição local, [infra/compose.yaml](../../../infra/compose.yaml) serve o cliente pelo Nginx em porta local 18086 por padrão. [nginx.conf.template](../../../frontend/nginx.conf.template) encaminha os destinos internos `backend:8000` e `sistemas:8100`, desliga a repetição no próximo upstream e aplica `Cache-Control: no-store`. A política de conteúdo limita a origem padrão ao próprio site e impede enquadramento.
- Os dois proxies removem `Cookie` e `Authorization`. Os caminhos de negócio ficam restritos a pedidos, resposta, trilha, estado, falhas e reset. O navegador não recebe uma rota para o diretório nem uma passagem genérica a URLs arbitrárias.
- [api.ts](../../../frontend/src/api.ts) usa `fetch` relativo, omite credenciais, rejeita redirecionamentos e dispensa cache. Um POST sem confirmação pode ter produzido efeito. Não há repetição automática de escrita pelo cliente.

### Por que consultar novamente

O painel mantém um único pedido em destaque. A lista de recentes agiliza a navegação na aba e pode ficar desatualizada. Selecionar um ID faz uma consulta à API. Essa distinção importa quando outro cliente responde à mesma pendência ou o servidor reinicia. O bloqueio do botão protege apenas a interação corrente. O servidor decide se a pendência ainda é válida.

## 4. Visão de componentes

| Componente | Entrada e responsabilidade | Saída ou falha |
| --- | --- | --- |
| Pedidos em `/#pedidos` | Texto, exemplos, ID e respostas de RH ou gestor | Envelope, pendência ativa e trilha ou mensagem de erro |
| Simuladores em `/#simuladores` | E-mail, cenários de falha e confirmação de reset | Estado por pessoa e retorno da operação |
| Componentes Synapse UI | Campos, ações, foco e mensagens | Interação acessível em telas largas e estreitas |
| Proxy local | Encaminhar somente rotas previstas para destinos configurados | JSON do serviço ou falha de transporte |

### Arquivos e transições

Os caminhos a seguir partem de [frontend/src](../../../frontend/src/).

| Arquivo | Evento ou dependência | Efeito no painel |
| --- | --- | --- |
| `App.tsx` e `components/Header.tsx` | Alteração do fragmento da URL | `#simuladores` monta a área de testes e oculta Pedidos. Voltar a `#pedidos` preserva o controlador. Uma mudança de área, pedido ou pendência reposiciona a página no topo |
| `components/OrderForm.tsx` e `domain.ts` | Exemplo selecionado, texto livre ou ID digitado | A escolha entre Carla, Rodrigo, Beatriz, Tiago, Renata, Marcos e Priscila só preenche o campo. O envio e a consulta são ações separadas |
| `hooks/useOrder.ts` | Abertura, consulta ou resposta | Adquire a trava local antes de aguardar a rede. Em sucesso troca o pedido e os recentes. Em erro mantém a seleção e expõe o alerta. Sempre libera a trava |
| `components/OrderDetail.tsx` e `components/AccessList.tsx` | Envelope de F01 | Mostram ID, perfil, situação e recursos por sistema. Permitem atualizar o pedido ou iniciar outro |
| `components/PendingAction.tsx` | Variante da pendência | Exibe o campo de RH ou o gestor com os recursos e as ações de aprovar e recusar |
| `components/AuditTrail.tsx` | Mudança do pedido ou atualização da trilha | Cancela leituras antigas com `AbortController`. Mostra o resumo de cada evento e permite expandir o detalhe. O horário é apresentado em `America/Sao_Paulo` |
| `components/AccountSearch.tsx` e `components/Simulators.tsx` | Busca por e-mail, configuração ou restauração | Mostram o estado atual, separam a consulta dos controles de escrita e recarregam as falhas após restaurar |

### Interface e acessibilidade

[globals.css](../../../frontend/src/styles/globals.css) concentra os tokens do Synapse UI. `--brand` e `--foreground` definem o azul escuro do texto, `--primary` destaca a ação principal e `--card` delimita as áreas. `--success`, `--warning` e `--destructive` acompanham texto de situação ou de alerta. Os componentes `Field`, `Button`, `Alert` e `Panel` ficam em `components/ui/`. Os controles usam altura padrão de 2,75 rem e raio de 0,7 rem. O raio dos cartões é de 1,25 rem.

A primeira navegação por teclado revela **Pular para o conteúdo**, que move o foco ao elemento `main`. O contorno de `:focus-visible` usa `--ring`, 2 px de largura e afastamento de 3 px. Campos têm rótulos, exemplos indicam seleção por `aria-pressed` e operações em andamento usam `aria-busy` e mensagens de estado. O diálogo nativo de restauração identifica título e descrição. A preferência por movimento reduzido desliga animação de espera e transições.

A área de trabalho passa a uma coluna até 58 rem. Abaixo de 42 rem, navegação e formulários se reorganizam e a ilustração deixa de ocupar espaço. Até 32 rem, os grupos de sistemas se empilham. Verificar o percurso de foco nos dois tamanhos e medir o documento a 390 × 844 com um pedido aberto.

## 5. Contratos de interface

| Interação de mesma origem | Entrada | Resposta esperada |
| --- | --- | --- |
| POST /api/pedidos | texto não vazio | 201 com o pedido, 422 para corpo inválido |
| GET /api/pedidos/{id} e GET /api/pedidos/{id}/trilha | ID do pedido | 200 com pedido ou lista de eventos, 404 se ausente |
| POST /api/pedidos/{id}/respostas | pendencia_id atual e resposta com texto ou aprovado booleano | 200 com pedido, 404 para pedido ausente, 409 para pendência vencida, 422 para resposta incompatível |
| GET /simuladores/admin/estado | email na consulta | 200 com conta, times, canais e papéis |
| GET e POST /simuladores/admin/falhas | Leitura sem corpo ou objeto com os sistemas a alterar | 200 com a configuração dos quatro sistemas |
| POST /simuladores/admin/reset | Objeto vazio após confirmação | 200 com a situação da restauração |

### Corpos de escrita

A abertura envia `{"texto":"Desligamento do Marcos Vieira."}`. O formulário limita o texto a 8.000 caracteres, remove espaços das pontas no envio e exige conteúdo. O campo de consulta admite até 128 caracteres. `orderPath` aceita somente letras ASCII, números, sublinhado e hífen. A consulta de e-mail usa `URLSearchParams`.

Em `respostas`, `pendencia_id` recebe o `id` da pendência ativa. Apenas uma variante deve ser enviada por ação. Os identificadores abaixo são ilustrativos.

```json
{"pendencia_id":"pendencia-rh","resposta":{"texto":"Dados"}}
```

```json
{"pendencia_id":"pendencia-gestor","resposta":{"aprovado":false}}
```

Na configuração manual, o formulário altera um sistema por vez. Os modos `indisponivel`, `grava_e_falha` e `lento` admitem de 1 a 20 escritas pelo painel. O último acrescenta `ms` de 0 a 15.000. O modo `nenhum` elimina a falha. Os atalhos enviam os quatro sistemas de uma só vez. O de Renata envia o seguinte corpo.

```json
{
  "email": {"modo":"nenhum"},
  "github": {"modo":"nenhum"},
  "chat": {"modo":"indisponivel","vezes":3},
  "nuvem": {"modo":"grava_e_falha","vezes":1}
}
```

O atalho de Priscila restringe a indisponibilidade às duas primeiras escritas de e-mail. **Desativar falhas** envia `nenhum` nos quatro sistemas, preservando as contas.

### Como reagir ao erro

| Sinal | Retorno apresentado | Próximo passo seguro |
| --- | --- | --- |
| ID fora do formato | Solicitação de ID válido antes do envio | Corrigir o campo |
| 404 em pedidos | Pedido não encontrado | Conferir o ID e repetir a leitura |
| 409 na resposta | Pendência já respondida ou alterada | Atualizar o pedido antes de decidir novamente |
| 422 | Dados recusados pela API | Corrigir os campos ou a variante enviada |
| Queda ou outro erro na leitura | Serviço indisponível | Conferir os serviços e atualizar a consulta afetada |
| Queda ou outro erro na escrita | Resultado sem confirmação | Consultar pelo ID conhecido ou conferir a conta. Se a abertura perdeu a resposta, pode faltar o ID para recuperar a sessão |
| JSON não interpretável | Resposta inválida | Verificar o destino e a configuração do proxy |
| Envelope com `situacao=falhou` | Pedido identificado com falha de execução | Ler a trilha e conferir efeitos já registrados antes de abrir outro pedido |

## 6. Modelo de dados

A tela começa sem pedido selecionado. A resposta vincula `pedido_id`, `situacao`, `pedido`, `pendencia` e `acessos`. Os recursos aparecem em criados ou revogados. A situação pode ser aguardando_resposta, concluido ou falhou. Apenas a pendência atual aceita resposta. A trilha mostra horário, etapa e detalhe. Consultar outro ID troca o contexto exibido. O simulador informa o estado atual por e-mail, que pode mudar depois do pedido. O reset não apaga sessões SQLite da API.

### Fonte de cada informação

| Dado | Origem e duração | Interpretação |
| --- | --- | --- |
| `order`, `error`, `loading` | Estado React da aba | Um pedido selecionado, alerta e descrição da operação. “Novo pedido” limpa a seleção sem apagar a sessão |
| `recent` | Até oito pedidos em memória, sem repetir ID | A consulta mais recente vai para o início. Recarregar a página perde a lista |
| `pendencia` | Sessão da API | `null`, `dado_faltante` com campo e mensagem ou `aprovacao` com gestor e lista reservada. Cada pergunta tem identidade própria |
| `acessos` e `RecordEntry[]` | Resultado e histórico do pedido | Listas `criados` e `revogados`. Eventos têm `horario`, `etapa` e `detalhe`. Uma leitura de trilha pode falhar independentemente do painel de acessos |
| `Account` | Consulta ao simulador no instante da busca | `email` booleano, `times_github`, `canais` com `registros` e `papeis_nuvem` com `atribuicoes`. Quantidades acima de um tornam duplicações visíveis |
| `Failures` | Estado dos quatro sistemas | Configuração lida ao abrir Simuladores e após mudanças. Atualizar para refletir tentativas consumidas |

### Fronteira da restauração

A tela desabilita a alteração de falhas e a restauração enquanto o controlador processa um pedido ou o painel de simulação está ocupado. Cancelar fecha o diálogo sem requisição. Confirmar envia um POST de reset, recria o componente de busca por conta e recarrega a configuração. O simulador repõe as fixtures e limpa seu registro e suas falhas.

A sessão SQLite, inclusive uma pendência antiga, continua acessível. Se o lote comum já havia sido concedido antes do reset, sua aprovação posterior pode liberar só os recursos reservados sobre um cenário restaurado. **Após restaurar, usar os IDs antigos apenas para consulta e abrir um pedido novo.** Essa orientação operacional não é uma trava na API.

## 7. Estratégia de testes

Usar `npm --prefix frontend run checks` para verificações locais. As oito jornadas em `tests/e2e/cases/esteira.spec.mjs` exercitam a integração real. O cenário `tests/e2e/cases/complementos.spec.mjs` cobre teclado, seleção de exemplos e restauração com sessão preservada. Complementar com as inspeções de rede do [contrato](contract.md). Publicar as capturas e resultados revisados na [documentação de testes](../../../tests/evidencias/index.html), preservando a revisão avaliada. Os resultados brutos pertencem a `tests/evidencias/execucoes/`. Os casos permanecem em `tests/e2e/` e os testes próprios de cada serviço ficam com o serviço. A pasta `testes/` contém verificadores protegidos pelo enunciado original.

### Níveis de verificação

1. Em `frontend/tests/App.test.tsx` e `domain.test.ts`, conferir a interação e a transformação dos dados com respostas controladas. A suíte local isola os componentes de falhas do provedor.
2. Para o ensaio integrado, seguir os [pré-requisitos do contrato](contract.md#pré-requisitos). Rodar `npm --prefix tests/e2e test` em instância descartável. A suíte serial compartilha estado entre jornadas. O comando de reinício deve preservar o volume e reiniciar somente a API.
3. Relacionar os eventos de rede ao ID do pedido e ao e-mail da fixture. Conferir o estado antes e depois do caso e o registro dos simuladores. A inspeção de credenciais inclui o build e os destinos de rede. Uma captura isolada comprova a apresentação visual, sem demonstrar a ausência de chamadas indevidas.

### Leitura das nove jornadas

| Ordem | Caso em `tests/e2e/cases/` | O que distingue o resultado correto |
| --- | --- | --- |
| 1 | Carla em `esteira.spec.mjs` | Oito comuns e sobreposição de escritas nos quatro sistemas |
| 2 | Rodrigo | Perguntas distintas para time ausente e inválido. Primeiro efeito somente após Dados |
| 3 | Beatriz | A recusa mantém oito comuns e evita as duas concessões sensíveis |
| 4 | Tiago | A mesma pendência sobrevive ao reinício. Após aprovação, a repetição recebe 409 sem efeito adicional |
| 5 | Renata | O erro após gravação não cria uma segunda atribuição. Conferir também as três indisponibilidades do chat |
| 6 | Marcos e Priscila | Conferir terceiros entre os desligamentos e o estado final de ambos após as falhas de e-mail |
| 7 | Trilha, estado e erros | Decisão anterior às duas escritas protegidas, 404 para pedidos ausentes e 422 para texto vazio |
| 8 | Consulta móvel | Alerta de 404, retomada após falha de rede e largura compatível com a janela |
| 9 | `complementos.spec.mjs` | Seleção sem POST, teclado em duas larguras, cancelamento e confirmação do reset com histórico preservado |

X01 cruza as jornadas 4 e 7. Comparar o ID e o histórico da transferência de controle ao gestor, depois conferir os recursos do destinatário. Uma resposta construída por um teste de componente não satisfaz essa integração.

| Critério | Teste | Evidência esperada |
| --- | --- | --- |
| F02-AC01 | Alternar exemplos e editar texto livre | Sete textos editáveis, um POST após enviar |
| F02-AC02 | Criar e consultar Carla | Mesmo ID, situação e recursos da API |
| F02-AC03 | Corrigir Rodrigo em duas respostas | Novo ID de pendência e estado vazio até Dados |
| F02-AC04 | Recusar Beatriz e retomar Tiago em X01 | Só Tiago recebe os dois sensíveis |
| F02-AC05 | Conferir trilha e estado de Tiago | Decisão anterior à concessão e papel presente |
| F02-AC06 | Admitir Renata com falhas e desativá-las | Três 503, um 504 e nenhum efeito duplicado |
| F02-AC07 | Desligar Marcos e Priscila em sequência | Revogações corretas mesmo com dois 503 do e-mail |
| F02-AC08 | Aguardar, consultar ID ausente e perder conexão | Espera perceptível, alerta de pedido não encontrado no 404 e nenhuma escrita repetida |
| F02-AC09 | Navegar por teclado em dois tamanhos | Foco e controles visíveis, sem rolagem horizontal a 390 × 844 |
| F02-SEC01 | Inspecionar artefato e destinos de rede | Sem credenciais no cliente nem chamadas diretas ao provedor |
| F02-SEC02 | Cancelar e confirmar restauração | Zero chamadas ao cancelar, uma ao confirmar e sessão preservada |
