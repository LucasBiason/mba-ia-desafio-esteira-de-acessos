# Piramide de arquitetura (o que pode / o que nao pode por camada)

> Mini-skill (uma responsabilidade): registrar no PRD a piramide de arquitetura do sistema — as camadas, a regra de dependencia e o que cada camada pode/nao pode. Leia na Fase 3 quando o sistema justifica definicao arquitetural. As specs herdam isto; a profundidade de codigo fica no guideline `clean-arch`.

## Por que no PRD

A arquitetura e decisao que **antecede** as features (feedforward): define o terreno em que toda feature sera implementada. Registrada cedo, evita que cada spec reinvente camadas e evita architectural drift. O PRD fixa a piramide; o design-doc de arquitetura (`sdd-design-docs-architecture`) a detalha; o guideline `clean-arch` a operacionaliza em codigo.

## A piramide (camadas e regra de dependencia)

```text
   [ Apresentacao / Adapters ]     <- entrada/saida (HTTP, UI, CLI, mensageria)
   [ Aplicacao / Use Cases   ]     <- orquestra o dominio; um caso de uso por acao
   [ Dominio                 ]     <- entidades, value objects, regras de negocio (nucleo)
   [ Infra                   ]     <- DB, filas, storage, servicos externos (mundo externo)
```

**Regra de dependencia (inviolavel):** a dependencia aponta para **dentro** (em direcao ao Dominio). O **Dominio nao importa Infra** nem Apresentacao. Adapters/Infra dependem do Dominio, nunca o contrario. Composition root (wiring) so no `main`.

## O que pode / o que nao pode (registrar no PRD)

- **Pode:** Use Case chamar Dominio e portas (interfaces); Adapter chamar Use Case; Infra implementar portas do Dominio.
- **Nao pode:** Dominio importar framework/DB/HTTP; regra de negocio em controller/handler; `process.env` fora do ponto de configuracao (`env.ts`/settings); `new` de infra fora do composition root.

## Como entra no PRD

- Uma subsecao (dentro do bloco tecnico do PRD ou como decisao candidata a ADR) declarando: o estilo (camadas / clean / hexagonal / modular), a regra de dependencia e as fronteiras.
- Marca **decisao arquitetural candidata a ADR** (o sdd-prd invoca `sdd-design-docs` quando a escolha de arquitetura merece registro).
- No **brownfield-instalando**, a piramide e **inferida do codigo existente** (nao imposta): documenta o padrao vigente e sinaliza onde ele e violado (drift), sem forcar refatoracao no PRD.

## Fronteira

Aqui e **o que pode/nao pode** (contrato arquitetural). O **como implementar** (estrutura de pastas, sufixos, formatos de artefato, self-audit) fica no guideline `clean-arch`; o detalhamento visual (diagrama de camadas/C4) fica em `sdd-design-docs-architecture` via `diagram-generation`.
