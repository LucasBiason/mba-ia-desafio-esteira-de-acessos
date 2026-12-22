# IA no code review — disciplina, cuidados e responsabilidade

> Mini-skill (uma responsabilidade): como usar IA no review sem cair nas armadilhas dela. Leia nas etapas 2 (gates) e 6 (escalar / responsabilidade). A tese: a IA amplia a **capacidade**, nao transfere a **responsabilidade**.

## Onde a IA ajuda (bem usada)

- Bug de logica e **border cases** com contexto do repo.
- Questionar a abordagem e revisar **contra a regra de negocio** quando recebe a spec / contract.
- **Rodar / abrir os arquivos alterados antes de comentar** (confirma o achado -> menos falso positivo).
- Entregar o PR **priorizado** num relatorio.
- O obvio e barato: SQL injection, secret hardcoded, codigo morto, race condition, N+1.

## Gates deterministicos primeiro (etapa 2)

Antes de qualquer julgamento caro, rodar o que e binario e barato:

- Localize os comandos reais e confira a prova da mesma revisão: invocação, saída, código de retorno e artefato. Classifique cada gate como `pass`, `fail`, `pending` ou `não aplicável` com motivo. Build/typecheck ausente em uma stack que não o exige é não aplicável; ferramenta indisponível ou teste obrigatório não executado é pendente.
- A revisão de leitura pode consumir evidência reproduzível de outro processo para a mesma revisão. Se precisar repetir build/testes que gravam arquivos, use uma cópia efêmera externa confirmada e autorizada; não instale, formate ou altere o checkout revisado para obter um gate verde. Sem acesso, registre o portão pendente.
- Falhou ou ficou pendente qualquer gate obrigatório -> **wait for author**: devolve sem gastar a revisao dimensional. So codigo que passa nos gates merece o julgamento caro.
- Gates sao objetivos (nao opiniao); a revisao dimensional / IA e para o que os gates nao pegam (design, banco, contexto de negocio, border case).

## Os 7 cuidados (nao-negociaveis)

1. **Vies de sofisticar** — a IA tende a adicionar camadas que ninguem pediu. Peca o **mais simples** e desconfie de abstracao nao solicitada. Use a fase interna de simplificação para avaliar a redução de complexidade com evidência (ver `dimensoes-review.md`, design patterns).
2. **Confiante demais** — a IA soa certa mesmo errada. Todo achado e **hipotese, nao veredito**; confirmar abrindo o arquivo antes de afirmar.
3. **Nao sabe o que nao esta no contexto** — sem PRD / ADR / spec / contract ela "revisa no vacuo". Dar o contexto SDD explicito.
4. **Nao conhece regra nao escrita** — regra que so vive na cabeca do time deve estar documentada no contexto do projeto para a IA consultar (a skill nao edita AGENTS.md/CLAUDE.md por conta propria; recomenda ao humano).
5. **Contexto demais tambem atrapalha** — janela entupida -> compactacao -> alucinacao. Escopar ao diff + contexto pertinente, nao o repo cru.
6. **Quem assina e voce** — ler o codigo da IA antes de aprovar. Aprovar sem ler e o mesmo "rapidao, aprova pra mim".
7. **Nao aprende sozinha** — erro que a IA repete deve virar **regra escrita** no contexto do projeto; senao voce corrige na mao para sempre.

## Escalada de dominio critico (etapa 6)

O agente revisor **nao decide sozinho** em: nova arquitetura, camadas / abstracoes, fluxo de produto, dependencia nova, e tudo de **seguranca / auth / permissao / pagamento / PII**. Nesses, sinaliza o achado e **escala para humano**. CRUD trivial e mudanca mecanica (criterio claro, risco baixo) o agente resolve.

Motivo (principio de evaluation): o agente gerador e "otimista patologico" e nao substitui julgamento humano no que e caro de errar. A IA faz a triagem (resolve o volume); o humano decide o critico.

## Custo (consideracao real)

- Review por IA gasta token / request de verdade. Repo com back + front juntos encarece (a IA vasculha onde o endpoint e usado — ex.: detectar que mudar o status HTTP de retorno quebra o front que espera o codigo antigo).
- Preferir **modo sob demanda** (revisa o PR X) a automatico irrestrito; controlar a janela para nao queimar token a toa.

## Fluxo de aprendizado (fecha o loop)

Erro recorrente -> vira regra escrita no contexto do projeto (guideline / rule). O review melhora o **harness**, nao so o PR da vez. Esse e o ganho composto: cada regra escrita e um erro que a IA nao repete.

## Dependência acrescentada

Cruze manifesto e lockfile: nome, versão solicitada, versão resolvida, origem/integridade, dependências transitivas e scripts de instalação, sem executá-los. Divergência ou lock ausente é lacuna rastreável; não invente versão resolvida. Use evidência de procedência e segurança já disponível e registre sua data. Sem autorização de rede, pesquisa atual fica pendente. Uma dependência nova sempre segue ao gate humano de criticidade; ausência de achados não autoriza aprovação automática.
