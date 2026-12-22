# Examinar complexidade no diff

A simplificação é uma dimensão da revisão de código. Procure duplicação, abstração sem uso, estado derivável, camada sem responsabilidade e caminho morto introduzidos pela mudança.

1. Localize o trecho e os chamadores afetados. Confirme o contrato que precisam preservar.
2. Explique o custo concreto e apresente uma mudança menor que preserve o comportamento requerido.
3. Relacione o achado ao diff e ao risco. Preferência de estilo pode ser uma sugestão opcional.
4. Mantenha o parecer de revisão em leitura. A correção autorizada segue `sdd-fix-runner` quando pertence à falha reportada, ou um SI próprio quando muda o escopo.
5. Após alteração, confira os testes e o contrato afetados.

A revisão pode usar agentes de leitura para reuso, qualidade e eficiência quando isso ajudar. O relatório identifica a evidência e a relevância de cada achado.
