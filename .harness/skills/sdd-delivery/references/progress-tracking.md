# Estado da entrega e sua origem

O fluxo padrão consulta a feature em `docs/prd/functional/` e o índice canônico.
Ele funciona sem `prd_progress.json`. Os registros operacionais, manifestos e
provas ficam no diretório externo autorizado da execução, vinculados ao
checkout, à revisão avaliada e aos hashes das fontes. Um status isolado não
prova implementação, integração nem aceite.

| Estado observado | Registro |
| --- | --- |
| Código implementado ou PR aberto, ainda em revisão | Preserve o estado pendente no PRD; registre PR, revisão e provas externamente. |
| Critério ou revisão reprovado | Preserve a pendência e encaminhe a falha reproduzível à correção; não marque concluído. |
| Merge, revisão e aceite comprovados | Após `validate_pr.py --ready`, atualize apenas o estado ou checklist da feature no PRD, com data real e referência pública da integração. |

Use o campo ou checklist de entrega já adotado. Se não existir, acrescente na
própria feature um registro mínimo como `Entrega: concluída`, data e PR ou commit
de integração. Preserve os IDs, o formato e os critérios publicados. Não marque
critério sem prova nem acrescente relatório, roteiro ou arquivo de acompanhamento
em `docs/`. O resultado da avaliação, comandos e justificativas detalhadas
continuam externos. Alterações do PRD seguem a autorização de versionamento
da entrega; não afirme sincronização remota antes de observá-la.

## Estado técnico JSON já adotado

Um JSON técnico existente em destino externo confirmado pode ser atualizado
opcionalmente, depois dos mesmos gates:

```sh
python3 .harness/skills/sdd-delivery/scripts/close_feature.py <json-externo-existente> --feature F01 --status done --pr <referencia-da-integracao>
```

O helper rejeita destinos protegidos ou dentro de qualquer repositório, inclusive
ignorados ou alcançados por symlink. Atualiza atomicamente uma entrada no JSON
externo já existente e preserva os demais campos; ele só confere a
presença da referência, sem verificar merge, revisão ou aceite. A skill verifica
esses fatos antes. Não crie JSON para habilitar o fechamento. Se um legado
contiver acompanhamento dentro do repositório, preserve-o sem atualizar nem
migrar silenciosamente; o fechamento padrão continua possível no PRD canônico.
Qualquer migração exige autorização própria e inventário reversível.

Ao retomar, confira os documentos e as provas externas contra a revisão real
e reutilize commit, PR e versão observados. Release continua uma decisão própria,
com changelog, tag e resultado da automação no escopo autorizado.
