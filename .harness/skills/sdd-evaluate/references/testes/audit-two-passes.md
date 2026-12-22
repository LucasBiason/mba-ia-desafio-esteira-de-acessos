# AUDIT — remover excesso + revelar ausencia (mesmo projeto)

> Sub-skill de `test-guide`. Carregar no Modo AUDIT. Auditar uma suite tem DOIS lados no mesmo trabalho:
> podar o que nao vale E apontar os buracos. Report e HIPOTESE para o dev decidir, nunca ordem de delecao.

## Fase 1 — inferir e CONFIRMAR (antes de contar)

"unit / integration / e2e" significam coisas diferentes entre times. Antes de qualquer contagem:

1. Ler `package.json`/`pyproject`/`jest.config`/`pytest.ini`, scripts de CI, estrutura de pastas (`test/`, `*.spec`, `*.e2e-spec`, `*.integration-spec`).
2. Inferir o que ESTE repo chama de cada camada (ex.: aqui "integration" = usa banco real e limpa).
3. **Confirmar com o usuario** a definicao inferida. So depois contar. (Contar sobre definicao errada = report inutil.)

## Fase 2 — contar e classificar

- **Contar por glob, SEM sampling** (`find`/`glob` de todos os arquivos de teste; nunca "olhei alguns").
- Classificar cada teste com **subagentes paralelos** (worth/not-worth + camada + mock health), consolidar.

## Formato do report (hipotese, nao ordem)

```md
## Auditoria de testes — <projeto> (HIPOTESE p/ o dev decidir)

### Deletaveis (candidatos, remocao conservadora)

- <arquivo:teste> — motivo (framework/redundante/render-smoke/over-mock)

### Worst offenders (maior custo, menor valor)

- <arquivo> — N mocks, camada errada, ...

### Projecao de reducao

- de X testes -> ~Y (−Z%), mantendo cobertura dos fluxos worth

### Edge cases FALTANDO (o outro lado)

- <caso worth sem teste> — sad path/colisao/concorrencia

### Estimativa de esforco
```

## Regras de seguranca do AUDIT

- **Remocao conservadora:** na duvida, MANTEM. O report sugere; o dev aprova.
- **Nao deletar sem confirmar** a definicao de camada (Fase 1) — senao apaga o que so parecia redundante.
- Revelar ausencia e tao importante quanto podar excesso: um relatorio que so deleta esconde a metade do risco.
