# Step 1 — Resolve Input

> Mini-skill (uma responsabilidade): parsear o input free-form do implement-feature e localizar os arquivos da feature-alvo (spec + plan + contract quando houver) e uma fonte de referencia (o PRD). **Nao ha escrita de codigo aqui** — e resolucao. Se algo nao resolve, aborta com mensagem clara.

## O que o input pode conter

Input free-form. A skill descobre o que foi passado — qualquer combinacao funciona:

- **Identificador de feature:** `F09`, `Video Upload`, ou similar.
- **Pasta da feature:** `docs/specs/F09-in-video-transcription-search/`, `./F09/`, etc.
- **Arquivo dentro da pasta da feature:** `docs/specs/F09-in-video-transcription-search/spec.md`.
- **Path de PRD:** `@docs/prd/index.md`, `docs/prd/index.md`, `@PRD.md`.
- **Instrucoes extras** em linguagem natural anexadas em qualquer lugar (tratadas como overrides no Step 3).

## O que a skill precisa localizar

Localize a spec publicada, o plano, a fonte de aceite da cerimônia e o PRD.

1. **`spec.md` e `plan.md`** da feature-alvo (obrigatorios):
   - Input aponta para **pasta** -> olha dentro.
   - Input aponta para **arquivo** -> olha na pasta-pai.
   - Input aponta para **ID ou nome** -> busca sob `docs/specs/` (fallback legado `docs/`) por pasta `<ID>-*` ou cujo nome kebab-cased bata com o nome dado.
2. **`contract.md`** ao lado de `spec.md` quando a cerimônia for full. Em lean, use a seção 7 da spec. Em documentos legados sem cerimônia declarada, use o contrato se estiver presente.
3. **O PRD:**
   - Passado explicitamente -> usa.
   - Senao auto-descobre: `docs/prd/index.md` (layout v2) -> `docs/PRD.md` -> `PRD.md` -> qualquer `*.md` top-level cujo conteudo pareca product spec.
   - Se nenhum -> aborta. Se varios plausiveis -> aborta e lista.

## Extracao

- **Feature reference:** o primeiro token que resolve para uma pasta contendo `spec.md` + `plan.md`. Casa com: padroes de ID `F\d+`, paths de pasta, paths de arquivo (pasta-pai = alvo), nomes de feature (kebab-case + fuzzy match a nomes de pasta sob `docs/`).
- **PRD reference:** um path `*.md` explicito prefixado por `@` ou escrito literalmente; se parece um PRD (conteudo de product spec no topo), aceita. Senao auto-descobre.
- **Extra instructions:** qualquer texto restante que nao seja path/ID/nome — tratado como overrides em linguagem natural (Step 3).

## Falhas de resolucao (abortar)

- Sem `spec.md` ou `plan.md` na pasta resolvida -> aborta: **"spec.md/plan.md missing in `<folder>`."**
- Sem PRD encontrado -> aborta: **"No PRD found. Pass the path explicitly."**
- Multiplos PRDs plausiveis -> aborta e **lista candidatos**.
- Feature reference ambigua (multiplas pastas casam) -> aborta e **lista candidatos**.

Uma especificação atual sai de `docs/specs/`. Se o alvo ainda estiver em `docs/drafts/` ou se faltar o contrato de uma spec full, devolva a pendência à `sdd-spec` antes de escrever código.

## Saida

Feature-alvo (pasta com spec + plan; contract se houver) localizada, PRD localizado, extra instructions separadas. Alimenta o Step 2.
