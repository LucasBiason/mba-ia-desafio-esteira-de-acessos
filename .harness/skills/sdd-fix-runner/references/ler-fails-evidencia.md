# Resolver uma falha reportada

Receba o relato do usuário, um item do relatório de avaliação ou um achado de revisão. Identifique o comportamento esperado, o observado e o critério afetado.

- Localize as mensagens, respostas HTTP, screenshots ou estados que demonstram o problema.
- Quando faltar reprodução, monte um caso pequeno com dados fictícios e observe o resultado.
- Leia os arquivos e chamadores envolvidos para formular uma causa verificável.
- Distinga erro de aplicação, erro na expectativa e falha do ambiente.
- Registre dados sensíveis somente pela ocorrência e pela localização, com o conteúdo suprimido.

Entregue à triagem o item, a evidência, a hipótese e os arquivos afetados. Uma hipótese sem confirmação continua identificada como tal.

Vincule o episódio ao caminho real do checkout, branch/HEAD, diff pertinente e hashes de spec, plano e fonte de aceite (contrato full ou matriz lean). Para cada ocorrência, registre o critério, o comando/ação, o código de saída, o resultado e a revisão/artefato observado. Evidência antiga ou de outro checkout precisa ser reproduzida antes de sustentar a correção. Em retomada, leia as tentativas desse mesmo episódio; não confie só no contador informado no chat.
