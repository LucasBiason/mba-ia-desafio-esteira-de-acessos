# Resultados por feature e parecer externo

Resolva um diretório de run fora do repositório consumidor no contexto autorizado da sessão. Nele ficam `evaluation.json`, `eval-report-<timestamp>.md`, capturas, transcrições e roteiro humano. Nunca usar `docs/evaluations`, `docs/qa`, a pasta da spec, `.harness` ou outro diretório do consumidor, nem quando ignorado. O YAML não concede acesso externo global: vincule apenas o destino autorizado e disponível no cliente. Sem destino permitido, informe o bloqueio no chat/stdout.

Manifesto, corpo de PR, provas e decisão humana não podem apontar para Vault, `.netrc`, `.env*`, chaves ou outros caminhos protegidos, inclusive por symlink. O verificador confere o caminho informado e o resolvido antes de ler conteúdo. Provas e decisões humanas permanecem fora do consumidor mesmo quando o diretório do manifesto é ancestral dele.

## Manifesto v1

`evaluation.json` é a única matriz estruturada. O argumento `--root` deve apontar para a raiz Git real do consumidor; um subdiretório não pode reduzir a fronteira externa. Registre a revisão Git completa avaliada, que deve existir no histórico ancestral do HEAD. Um commit de entrega posterior é compatível se o conteúdo avaliado não mudou; use SHA-256 dos bytes brutos do blob `revision:path` **e** do arquivo atual para a fonte de aceite e cada arquivo de implementação avaliado. Ambos devem coincidir com o hash registrado; uma revisão ancestral com conteúdo diferente ou arquivo não versionado é rejeitada. Para provas externas, registre SHA-256 dos bytes efetivamente capturados. Não normalizar LF/CRLF ou encoding silenciosamente: checkout transformado por EOL deve ser avaliado em uma cópia canônica dos blobs, sem modificar o original para fazer o gate passar. Cada referência `path` é relativa à raiz do projeto para fonte/arquivos, ou ao diretório do manifesto para evidências. Não incluir dados pessoais, segredos ou valores de sessão. Use dados sintéticos.

```json
{
  "schema_version": 1,
  "revision": "SHA Git completo realmente avaliado",
  "run_status": "clean",
  "features": [{
    "id": "F01",
    "title": "Cadastro",
    "scope": "Cadastro válido e rejeição de duplicidade no formulário público.",
    "ceremony": "lean",
    "acceptance_source": {"path": "docs/specs/F01/spec.md", "sha256": "SHA-256 real"},
    "files": [{"path": "src/cadastro.js", "sha256": "SHA-256 real"}],
    "runtime": true,
    "results": [{
      "criterion": "F01-AC01",
      "test": "Texto exato da coluna Teste na matriz lean",
      "status": "passed",
      "observed": "Ao enviar o registro sintético, o endpoint retornou 201 e a listagem mostrou o novo nome.",
      "evidence": [{"path": "proof/F01-AC01-http.txt", "sha256": "SHA-256 real"}]
    }],
    "human": {"status": "human-pending", "reason": "Roteiro preparado; aguardando execução e decisão do humano."}
  }]
}
```

O exemplo é um formato, sem resultados reutilizáveis. Em full, `test` é o ID P0D publicado (`API|UI|E2E-CAPACIDADE-NN`). Em lean, é o texto exato da segunda coluna da seção 7. Se um critério tem vários testes, emita uma linha para cada par critério/teste; um item P0D que cobre dois critérios produz dois vínculos com a mesma prova quando aplicável. Preserve os IDs reais completos, incluindo `F01-SEC01`, `F01-SEC02`, `NFR01-AC01` e a forma `NFR-001-AC01`. Critérios de segurança e NFR não podem desaparecer da cobertura. Liste todas as features efetivamente incluídas na entrega; não transformar o PR inteiro numa feature fictícia.

| Estado do caso | Significado | Campos exigidos |
| --- | --- | --- |
| `passed` | Asserção comprovada nos cenários executados | `observed` e arquivo de evidência existente com SHA-256 |
| `failed` | Defeito de produto observado | `observed` e evidência concreta da falha |
| `not-run` | Caso não executado | `observed`, `reason` com causa/retomada e `evidence: []` se não há prova |
| `blocked` | Dependência ou ambiente impediu o caso | `observed`, `reason` com causa raiz/retomada e provas parciais disponíveis |

`passed` demonstra somente o cenário exercitado; cobertura da matriz não garante ausência de bugs nem substitui a revisão. Um teste planejado não pode virar evidência. Um documento de contrato não é transcrição de execução. O CLI rejeita `passed`/`failed` quando todas as provas são cópias exatas de fontes de aceite incluídas no manifesto, mesmo renomeadas fora do checkout; a fonte pode acompanhar uma captura real como contexto. Esse filtro não autentica texto arbitrário: uma prova inventada com hash consistente ainda exige revisão semântica da ação, saída e asserção observadas.

## Verificações suplementares de risco

Registre todos os cenários adicionais executados por risco do diff no campo **`supplemental_results` do topo do manifesto**, com o formato já usado pelos resultados do avaliador. Cada item aponta para uma das features incluídas, sem inventar um critério de aceite ou aumentar a contagem de cobertura da matriz:

```json
{
  "supplemental_results": [{
    "id": "RISK-INTERRUPTED-START",
    "feature": "F01",
    "status": "failed",
    "observed": "Interromper o controlador após spawn deixou um filho respondendo sem identidade persistida.",
    "evidence": [{"path": "proof/RISK-INTERRUPTED-START.jsonl", "sha256": "SHA-256 real"}],
    "severity": "P2",
    "domain": "operational safety/process ownership",
    "requires_human_decision": true
  }]
}
```

O exemplo mostra a forma de um achado; nunca copiá-lo como resultado de uma execução. `id`, `feature`, `status`, `observed` e `evidence` são obrigatórios; `reason` é obrigatório para `not-run`/`blocked`, com causa e condição de retomada. Aplicam-se os mesmos requisitos de provas existentes, não vazias e com hash correto. `severity`, `domain` e o booleano `requires_human_decision` são opcionais e ficam visíveis no PR. O ID é único por feature. Campo ausente ou lista vazia significa que nenhuma verificação suplementar foi registrada; não apagar achados conhecidos para produzir essa condição.

Resultados suplementares participam do **mesmo estado automático por feature e do run global**. Uma matriz com todos os critérios aprovados e um risco suplementar reprovado produz `fail`; risco bloqueado/não executado conserva `pending` e a causa. Não declarar `clean` com base apenas na matriz. A entrega renderiza os riscos em tabela própria sob cada feature; omitir ou alterar um deles invalida o corpo do PR. `--ready` exige todos aprovados e a condição humana aplicável; `requires_human_decision: true` exige `human-pass` explícito, mesmo sem runtime, e não pode ser substituído por skip de teste humano.

Consolide o run conforme `state-machine-status.md`: considerando matriz **e suplementares**, casos inconclusivos → `pending`; sem inconclusivos, defeito → `fail`; todos passaram → `clean`. Se o run foi cortado por condição externa, use `aborted`, inclua `interruption` com causa e mantenha explicitamente ao menos um caso da matriz ou suplementar como `not-run`/`blocked`, com razão e condição de retomada. Texto de interrupção sozinho não converte resultados conclusivos em `aborted`, nem apaga uma falha observada. Nunca apagar linhas para produzir `clean`.

## Aceite humano separado

`human-pending` permanece até a decisão explícita. Para `human-pass`/`human-fail`, `decision_evidence` aponta para o registro externo da decisão **informada pelo humano**, no mesmo formato `{ "path": "...", "sha256": "..." }`. A IA não gera essa decisão nem executa o roteiro em seu lugar. O gate abre somente após automático clean da feature, incluindo todas as verificações suplementares registradas. `skip human test` exige `runtime: false` e `reason` explicando a ausência de superfície testável. Resultado automático e humano nunca se substituem.

## Validar e consumir

```sh
python3 .harness/skills/sdd-evaluate/scripts/evaluation_manifest.py --root "$PROJECT_ROOT" --manifest "$EVIDENCE_DIR/evaluation.json" --feature F01
```

Repita `--feature` para cada feature realmente incluída. `--ready` exige automático clean e aceite humano aprovado ou skip justificado. O CLI não executa os testes nem atesta a autenticidade semântica de provas ou decisões: verifica integridade, cobertura, revisão, arquivos, estados e fronteiras de caminhos. Se a fonte legada não for reconhecida, normalize os documentos de produto pela spec, preservando IDs; não inventar uma cobertura equivalente.

O parecer externo registra sessão avaliadora independente, build, isolamento, comandos/ações, condições e limites da execução, achados críticos, retries, teardown e roteiro humano. Referencie a matriz do manifesto; não manter uma segunda cópia manual com resultados divergentes. `sdd-delivery` recebe explicitamente ambos e usa o manifesto para gerar o resumo verificável do PR. No PR, publique observações/trechos sanitizados suficientes ao revisor; anexos ou URLs reais de execução só quando já publicados com autorização. Nomes relativos de provas e hashes são identificadores, não links públicos fictícios.
