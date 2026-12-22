# Fase 1 — preflight e plano de documentação

## Insumos e levantamento

1. Leia `docs/prd/index.md` e os capítulos necessários ao objetivo técnico. Localize features, atores, regras, NFRs, restrições e decisões já confirmadas. Sem PRD ou escopo, registre a lacuna e retome `sdd-prd`.
2. Inventarie `docs/design/`, `docs/adr/`, `docs/decisions/` e as specs relacionadas. Preserve arquivos e decisões existentes; distinga documentos atuais de rascunhos.
3. No legado, examine apenas manifests, módulos, configurações não secretas e testes relevantes. Registre os caminhos relativos e o que cada fonte comprova. Uma tecnologia encontrada no código é evidência de uso, não aprovação automática da escolha.
4. Identifique público e pergunta de cada documento: visão geral, integrações, unidades executáveis, domínio ou decisão estrutural. Use `quando-gerar.md` para justificar os artefatos e a profundidade.
5. Traga segurança, disponibilidade, escala e observabilidade antes de desenhar componentes. Não invente metas numéricas: preserve as aprovadas ou registre o que falta decidir.

## Entrevista e plano

Não repita respostas disponíveis no PRD ou na sessão. Pergunte apenas o que bloqueia decisões; apresente opções fundamentadas e rotule hipóteses. Se o usuário já autorizou o plano ou a execução, registre essa autorização e avance. Para uma escolha nova, confirme o ponto em aberto, sem pedir novamente aprovação do trabalho inteiro.

O plano registra: objetivo, fontes, documentos a criar/atualizar, decisões a analisar na fase 2, diagramas pertinentes na fase 3 e lacunas. Para cada artefato não aplicável, explique o motivo. Uma atualização pontual deve preservar o restante da arquitetura.

## Saída e passagem

Resumo do levantamento e plano confirmado ou já autorizado. Passe à fase 2 com a lista de decisões e fontes. Pendência de negócio volta ao PRD; divergência técnica é analisada na fase de decisões. Nenhum documento pode afirmar que uma pendência foi resolvida sem evidência.
