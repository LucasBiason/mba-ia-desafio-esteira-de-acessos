# Gabarito do documento de arquitetura

Use esta estrutura na fase 4, preservando a rastreabilidade. Para documento completo, preencha as dez seções; declare não aplicabilidade com motivo específico quando necessário. Para atualização pontual, preserve o documento existente e altere somente as seções afetadas. Não publique `{campos}`, tabelas vazias ou decisões inventadas.

```markdown
# Arquitetura — {nome do sistema}

> Estado: {rascunho ou validado, com evidência da revisão}
> Escopo: {sistema ou mudança coberta}
> Fontes: {links relativos do PRD, requisitos e documentos consultados}

## 1. Objetivo e limites
{Problema técnico, público, requisitos que orientam a arquitetura e o que fica fora.}

## 2. Arquitetura geral
{Abordagem e tecnologias confirmadas. C1/C2 ou links para suas fontes. Fronteiras e dependências externas.}

## 3. Componentes e responsabilidades
| Componente | Responsabilidade | Fronteira e dependências | Fonte |
| --- | --- | --- | --- |
{Uma linha por componente real e justificado.}

## 4. Fluxos de requisições e dados
{Fluxos principais, direção das chamadas, protocolos confirmados e falhas relevantes. Diagramas pertinentes.}

## 5. Modelo de dados conceitual
{Entidades, identidades, cardinalidades e agregados. ER ou link para data-model.md quando justificado.}

## 6. Interfaces e integrações
{Responsabilidades, consumidores e protocolos em alto nível. Links das specs com contratos completos.}

## 7. Escala e disponibilidade
{Metas aprovadas, impacto nas decisões e limites conhecidos. Sem números inventados.}

## 8. Segurança e privacidade
{Fronteiras de confiança, identidade, acesso, dados sensíveis e controles alinhados aos requisitos.}

## 9. Observabilidade e operação
{Sinais necessários, diagnóstico, saúde, recuperação e quem opera; somente o que está confirmado.}

## 10. Decisões, riscos e validação
| Decisão | Origem | Estado | ADR ou justificativa sem ADR |
| --- | --- | --- | --- |
{Decisões avaliadas e links válidos, sem duplicar o conteúdo integral dos ADRs.}

| Risco ou pendência | Impacto | Mitigação ou próxima decisão | Evidência |
| --- | --- | --- | --- |
{Riscos e lacunas concretos; se nenhum foi identificado, registrar o alcance da análise.}

### Verificações realizadas
{Coerência texto/diagramas, links, renderização e revisão conjunta: resultado real de cada verificação.}

### Handoff para especificação
{Features cobertas, documentos e ADRs aplicáveis, limites e questões ainda abertas.}
```
