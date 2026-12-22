# Gestão da janela de contexto durante a implementação

Use os limites e a telemetria realmente oferecidos pelo modelo e pelo cliente. Esta referência organiza a continuidade do loop por SI; não altera os testes, a autorização de commit ou os critérios de conclusão.

## Sinais observáveis

- Quando o cliente informa uso de contexto, registre a medição e a ação tomada no estado externo do SI. Sem essa informação, declare telemetria indisponível; não estime percentuais como se fossem medidos.
- Um limiar percentual só orienta quando foi explicitamente definido para o perfil em uso e há medição disponível. Não há neste contrato um percentual universal de degradação, um tamanho fixo de system prompt ou uma garantia de quanto a compactação libera.
- Considere também sinais concretos: perder o critério em execução, reler os mesmos arquivos sem progresso ou misturar hipóteses antigas com o resultado atual. Investigue esses sinais sem presumir que provam um limite do modelo.
- Contexto não é resultado de teste. Uma pausa ou compactação não consome o budget de retry nem transforma uma verificação pendente em passou.

## Continuidade por SI

Mantenha um SI em execução por vez, na ordem do plano. Leia somente a documentação e os arquivos necessários à ação atual; descarte do foco o código que pode ser reaberto. Preserve espaço para investigar e verificar a mudança, sem agrupar SIs por presumir uma janela grande.

Atualize incrementalmente o registro externo confirmado: checkout, revisão, hashes dos documentos, SI corrente, arquivos alterados, comandos, resultados observados, tentativas e pendências. Antes de uma compactação ou interrupção, guarde também o SI `in-progress`; não o marque concluído para produzir um checkpoint.

Sem destino externo acessível, informe no chat o estado e a persistência pendente. Não crie resumo, handoff ou evidência no repositório, mesmo ignorado, nem prometa recuperação durável por arquivo.

## Compactação e retomada

Use somente mecanismos disponíveis no cliente e no escopo autorizado. Se o cliente permitir orientar uma compactação, a instrução pode ser:

```text
Preserve checkout/revisão, documentos e hashes, SI corrente, testes observados,
pendências, contadores de tentativas e autorizações já dadas. Resuma os SIs
comprovados. Código-fonte pode ser relido; não carregue cópias inteiras no resumo.
```

Prefira um ponto estável entre ações ou SIs quando puder escolher. A autocompactação pode ocorrer por decisão do cliente; ela não encerra o trabalho nem apaga as restrições. Após retomar, confira o registro externo contra os arquivos e a revisão atuais pelo Step 5.1, sem repetir SIs comprovados ou inferir aprovação dos pendentes.

Uma sessão nova ou bifurcação só é criada conforme pedido e recursos do cliente. Quando o estado indicar que isso ajudaria, comunique a proposta e a referência externa necessária à continuidade; não suponha transferência automática de contexto nem reinicie a execução por conta própria. Sem uma retomada confiável, preserve a pendência e os fatos já observados.

## Relação com review e checkpoints

A implementação pode conferir seu diff antes do checkpoint autorizado, mas isso não é o parecer independente de `sdd-codereview`. Não execute aprovação própria nem carregue uma revisão completa a cada SI por causa da gestão de contexto. Checkpoints contêm apenas os arquivos elegíveis da implementação; registros e provas permanecem externos.

Ao fechar o SI, registre a telemetria disponível e a ação realmente executada (`nenhuma`, compactação observada ou retomada), sem inventar uso do contexto. Esses dados podem orientar o tamanho de SIs futuros; não reescrevem o plano ou os gates atuais.
