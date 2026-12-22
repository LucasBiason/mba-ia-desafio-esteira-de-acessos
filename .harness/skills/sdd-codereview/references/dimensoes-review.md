# Dimensoes de revisao (o checklist tecnico)

> Mini-skill (uma responsabilidade): as dimensoes que a revisao varre no diff atras de **bug de correcao**. Leia na etapa 3. Cada dev constroi o proprio checklist; estas sao as dimensoes recorrentes. Seguranca tem reference propria (`seguranca-owasp-stride.md`). O codigo concreto de cada padrao vive nos **guidelines de stack** (python/fastapi/react/typescript/clean-arch), nao aqui.

## 1. Escopo (roda primeiro, no gate)

- O PR resolve **so a spec**? Refatoracao / melhoria fora de escopo -> outro recorte autorizado / PR (nao aprovar carona).
- PR **pequeno e reversivel** revisa melhor e reverte facil. PR gigante e sinal de alerta (pedir para dividir).

## 2. Legibilidade

- Bato o olho e entendo o que faz **sem ler a spec / descricao**? Se nao, ja e achado.
- Nomes descritivos (variavel / funcao / classe). Funcoes pequenas e focadas. Sem codigo morto / comentado.
- Criterio de ouro: **facil de ler e debugar** (o plantao das 6h entende?), NAO "moderno". One-liner rebuscado que ninguem debuga perde para o loop previsivel. "Nao existe codigo perfeito, existe codigo melhor."

## 3. Arquitetura

- Segue os principios do projeto (vertical slice por use case; clean / hexagonal sem expor o miolo aos adapters)? Cruze com o guideline `clean-arch` para a dependency rule concreta.
- Saber arquitetura ajuda a revisar: sem isso nao da para ver o acoplamento errado.
- Camada / abstracao nova = **dominio critico** -> escala humano (ver `ia-no-review.md`).

## 4. Reuso / repeticao

- Ha repeticao desnecessaria? As vezes algo ja existe em outro canto do projeto e ninguem juntou -> candidato a pasta compartilhada / codigo generico.
- DRY com juizo: nao abstrair cedo demais tambem (duas ocorrencias nem sempre pedem abstracao).
- Se o problema for **complexidade ou camada a mais**, siga a fase interna `simplificacao.md` e registre impacto e sugestão no parecer. A revisão permanece em leitura; uma alteração segue pela correção ou SI autorizado.

## 5. Tratamento de erros e excecoes

- Erros capturados na fronteira certa; mensagens uteis; fallback quando faz sentido; logging de erro.
- O caso classico de **bug**: caminho feliz passa, o "nao encontrado" / null estoura em producao (500 cru). Ex.: um lookup devolve null e o acesso ao campo estoura; campo null no banco quebra a normalizacao de string. Tratar o nao-encontrado ANTES.

## 6. Banco de dados (ATENCAO REDOBRADA — o que mais escapa da IA)

O ponto onde mais se pega gap e o que a IA menos enxerga (depende de contexto de volume / dados que ela nao tem):

- `SELECT` em **coluna nao indexada** de tabela enorme.
- Consulta **dentro de loop** (o N+1 classico).
- Dois `UPDATE` sem **transaction**.
- Carregar a **entidade inteira** so para usar um campo que ja estava disponivel (ex.: um ID que ja vinha no token — o SELECT era desnecessario e roda milhares de vezes por dia).

Aqui a **experiencia conta**; e a dimensao a revisar com mais rigor manual, nao delegar cega a IA. Cruze com o guideline `python` / `fastapi` para o ORM / query concreto.

## 7. Performance (alem do banco)

- Algoritmo eficiente; recurso liberado; caching onde faz sentido; sem trabalho repetido em hot path.
- Trabalho repetido evitável em loop quente é **bug de eficiência** reportável; uma sugestão de elegância sem impacto é opcional e usa a fase interna `simplificacao.md`.

## 8. Testes

- Existe teste para o novo comportamento? Passando? Cobertura adequada (meta do projeto: alta, 90%+)? Teste legivel?
- Caso de erro / borda coberto, nao so o caminho feliz. Um bug so pego por teste faltante e achado importante.

## 9. Documentacao

- Funcao publica documentada; complexidade nao-obvia explicada; README atualizado quando muda contrato / comando (nunca editar AGENTS.md/CLAUDE.md por conta do review).

## Design patterns

- Dá para simplificar com um pattern conhecido? Sugira sem impor, seguindo `simplificacao.md` e o contrato dos chamadores. Um pattern sem benefício concreto não bloqueia o review.
