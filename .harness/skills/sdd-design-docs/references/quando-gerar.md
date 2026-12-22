# quando-gerar

> Referência interna: decidir SE vale gerar o HLD e ate onde parar - a heuristica ganho x custo e o limite entre HLD e FDD/LLD.

## Nao se documenta tudo

A regra pratica: **documentar quando o ganho de alinhamento supera o custo** de produzir e manter o documento. Documento que ninguem le ou que desatualiza vira ruido. Em arquitetura o efeito e mais critico: uma decisao mal alinhada se propaga como retrabalho e inconsistencia entre times.

## Heuristica ganho x custo

```text
ganho_alinhamento = (n_times_envolvidos * risco_da_decisao * vida_util_do_doc)
custo             = (esforco_para_escrever + esforco_para_manter)

if ganho_alinhamento > custo:
    gerar_HLD()   # ex.: sistema novo multi-time, plataforma com dependencias externas, decisao estrutural
else:
    pular()       # ex.: modulo trivial, script isolado, mudanca localizada e obvia
```

Sinais de que **vale** gerar o HLD:

- Sistema novo ou evolucao com **varios componentes** e comunicacao entre eles.
- Mais de um time/pessoa precisa se alinhar no "terreno" antes de cravar features.
- Ha **transversais relevantes** (seguranca, escala, disponibilidade) que moldam a solucao.
- Existem **dependencias externas** (bancos, brokers, coletores, terceiros) e decisoes de deploy/infra.

Sinais de que **nao vale** (ou basta algo menor):

- Mudanca localizada numa feature: um FDD resolve.
- Detalhe de implementacao obvio: o codigo/LLD e autoexplicativo.
- Doc que desatualizaria rapido sem ninguem manter.

## Adequar profundidade ao publico

```text
publico = executivo / PM     -> alto nivel: objetivo, valor, riscos (sem endpoints)  -> e PRD, nao HLD
publico = arquiteto / lider  -> HLD: componentes, integracoes, padroes, transversais
publico = dev que codifica   -> FDD/LLD: contratos, endpoints, assinaturas, schema
```

Se o publico real e o dev que codifica e a demanda e contrato/assinatura, o artefato certo **nao e o HLD**.

## Ate onde parar (limite HLD x FDD/LLD)

O HLD descreve o terreno e para. Checklist de parada:

- Descreveu componentes, comunicacao (verbo + protocolo), transversais cedo, modelo de dados em alto nivel, interfaces **nominais** e riscos? Entao o HLD esta completo.
- Comecou a escrever endpoint completo, schema executavel, assinatura real ou codigo? **PARE** - passou do limite; isso e FDD/LLD.
- Precisa registrar uma decisao estrutural com contexto/opcoes/consequencia? Marque como **candidato a ADR** (registre e vincule na fase 2; não incorpore o ADR inteiro no HLD).

## Brownfield: HLD retrospectivo

Quando o sistema **ja existe** sem HLD, vale gerar um HLD **retrospectivo** (engenharia reversa a partir de arquivos, dependencias e historico), documentando o terreno que ja esta em producao. Grave a varredura em um arquivo temporário no diretório externo da execução, fora de qualquer working tree (inclusive caminhos ignorados) para nao inflar a janela. Vale quando o alinhamento futuro (onboarding, evolucao segura) supera o custo de reconstruir a foto.

## Always / Never

**Always:** aplicar a heuristica ganho x custo antes de gerar; adequar profundidade ao publico; parar no limite (interfaces nominais, sem contrato/codigo); marcar decisoes estruturais como candidatos a ADR; gravar varredura pesada em um arquivo temporário no diretório externo da execução, fora de qualquer working tree (inclusive caminhos ignorados).

**Never:** documentar por documentar; produzir HLD para publico/demanda que pede contrato (isso e FDD/LLD); manter documento que ninguem le/atualiza; incorporar o documento ADR inteiro no HLD.
