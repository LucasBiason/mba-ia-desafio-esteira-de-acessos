# decisao-retroativa — promover decisao implicita da IA a decisao tecnica RETROATIVA

> Referência interna: quando a IA tomou uma decisao NAO-deterministica durante a
> implementacao (sem revisao pre-implementacao), esta reference define como DOCUMENTA-LA depois como
> decisao tecnica marcada **RETROATIVA**, trazendo-a de volta ao controle humano. O artefato e
> PREPARADO pela skill; a decisao (aceitar/reescrever/rejeitar) e do HUMANO-arquiteto. Ler QUANDO uma
> triagem (loop de correcao, retro, revisao de codigo) detectar "decisao arquitetural implicita
> tomada pela IA" que precisa virar registro rastreavel. Complementa `decisions-output.md` (a decisao
> retroativa nasce como uma nova TD na Secao 3 / em `docs/decisions/`) e o gate dos 3 Es
> (`decision-check.md` / `quando-adr.md`), que decide se essa TD retroativa tambem vira ADR.

## O problema (por que existe)

Sem revisao pre-implementacao, a IA re-infere logica do codigo e toma decisoes tecnicas sozinha:
derivar o nickname do prefixo do e-mail, adicionar um sufixo alfanumerico na colisao, um `throw`
generico sem tipo de erro de dominio. Essas escolhas ficaram SO no codigo. O problema: nas proximas
decisoes a IA vai re-inferir do codigo em vez de seguir uma decisao fechada — o humano perdeu o
controle da arquitetura. A correcao NAO e re-decidir do zero: e TRAZER a decisao de volta ao registro
humano, marcando-a como retroativa (decidida durante a implementacao, documentada apos o fato), para
guiar de forma DETERMINISTICA as decisoes seguintes.

**Principio inegociavel (a licao da secao):** o humano e o revisor/arquiteto; a IA e a executora.
Esta reference NAO automatiza a decisao. A IA PREPARA a entrada retroativa (rascunho) e REGISTRA o
veredito humano; ela nao "aprova" a propria escolha nem grava a decisao em silencio. Documentar uma
escolha implicita da IA como decisao fechada sem o aval do arquiteto seria conluio (o gerador
aprovando o proprio vies).

## Quando disparar (gatilho)

A entrada retroativa e PREPARADA quando uma triagem detecta uma **decisao arquitetural implicita
tomada pela IA** durante a implementacao. Fontes tipicas do gatilho:

- Revisao de codigo pos-implementacao (a IA escolheu uma logica que ninguem pediu; ex.: nickname).
- Loop de correcao estrutural (a triagem do `sdd-fix-runner` reabriu a fase por causa dessa escolha).
- Achado do teste humano manual (comportamento que so o codigo definia, sem contrato).

Nao dispara para escolha trivial/cosmetica sem ramificacao (ver a faixa NAO-e-ADR em `quando-adr.md`);
uma decisao implicita irrelevante nao merece registro retroativo.

## Marcas obrigatorias da decisao retroativa

Uma decisao retroativa e uma decisao tecnica normal (nasce como TD na Secao 3 do `spec.md` /
`docs/decisions/`, contrato em `decisions-output.md`) com DUAS marcas adicionais que a distinguem:

1. **`retroativa: true`** — sinaliza que a decisao foi tomada DURANTE a implementacao pela IA e
   documentada APOS o fato (nao foi fechada pelo humano antes de implementar).
2. **`nota de retroatividade`** — uma frase que registra o historico: "decidida durante a
   implementacao pela IA, documentada apos o fato". Preserva o "o que aconteceu" (mantem o historico).

### Nivel ALTO — NAO amarrar a classe/modulo (regra critica)

A decisao retroativa e documentada em **alto nivel**: descreve a decisao tecnica, NAO onde ela esta no
codigo. **Nunca** escrever "esta na classe `X`" / "no modulo `Y`" / "no metodo `sanitizeNickname`". O
documento de decisoes e mais alto nivel que a implementacao; amarra-lo ao codigo-fonte o prende a um
arquivo que pode mudar, e a decisao apodrece junto. Se a triagem trouxer um ponteiro de onde a IA fez
a escolha (util para localizar), esse ponteiro serve para a PREPARACAO/revisao humana e e **removido**
antes de gravar a decisao — a entrada final registra so a decisao tecnica, nao a localizacao.

## Fluxo (a IA PREPARA, o HUMANO decide)

1. **Detectar** (triagem): identificar a decisao implicita da IA e as opcoes reais que existiam
   (a que o codigo tomou + as alternativas plausiveis). Coletar o ponteiro de codigo APENAS para
   apoiar a revisao humana (sera descartado do artefato final).
2. **Preparar rascunho** (IA): montar a entrada retroativa no formato TD de `decisions-output.md`,
   ja com `retroativa: true` + nota de retroatividade, em alto nivel (sem classe/modulo). A opcao
   escolhida = a que o codigo tomou; registrar as demais como opcoes avaliadas.
3. **GATE HUMANO (arquiteto):** apresentar o rascunho e AGUARDAR o veredito explicito. O humano pode:
   - **aceitar** a decisao como esta (a escolha da IA vira decisao fechada, marcada retroativa);
   - **reescrever** (a escolha da IA nao e a que ele quer -> a decisao muda; isso pode gerar uma
     correcao de codigo, roteada como qualquer outra decisao);
   - **rejeitar** (nao merece registro -> descartar; nada e gravado).
     A skill NUNCA grava sem esse veredito. Sem confirmacao humana, o rascunho fica pendente.
4. **Registrar o resultado humano:** gravar a TD retroativa na Secao 3 do `spec.md` /
   `docs/decisions/` com o veredito. Remover qualquer ponteiro de codigo antes de gravar.
5. **Gate dos 3 Es (etapa 2 do sdd-design-docs):** rodar `decision-check.md` sobre a TD retroativa aceita.
   Se passa os 3 Es (Estrutural + Evidente + Estavel) -> materializa ADR pelo processo da fase 2 (numeração, escrita e vínculos),
   com `status-lifecycle` se substituir/depreca outro. Se nao passa -> fica so em
   `docs/decisions/` + nota no spec, nao vira ADR (mesma regra de `quando-adr.md`). A marca
   `retroativa` NAO dispensa o gate: uma decisao retroativa trivial/reversivel nao vira ADR.

O gate humano do passo 3 corresponde à escolha ainda não confirmada no diagrama principal. Reutilize uma aprovação explícita já registrada; para decisão implícita não aprovada, apresente o rascunho e aguarde o veredito antes de registrá-la como aceita.

## Esqueleto da entrada (TD retroativa)

Segue o contrato de `decisions-output.md`, com as duas marcas extras:

```markdown
## TD-<N>.<i> <titulo da decisao, imperativo curto>

- **Status:** decidido
- **retroativa:** true
- **Nota de retroatividade:** decidida durante a implementacao pela IA, documentada apos o fato.
- **Contexto:** o problema e as forcas (por que havia decisao a tomar). Alto nivel, sem citar
  classe/modulo/metodo.
- **Opcoes:**
  - **A — <a escolhida pelo codigo>:** funcionamento; pros; contras.
  - **B — <alternativa plausivel>:** funcionamento; pros; contras.
  - **C — <alternativa plausivel>:** funcionamento; pros; contras. <!-- opcional -->
- **Recomendacao / Decisao:** opcao A (a que o codigo tomou), aceita pelo humano-arquiteto em
  <data>; OU reescrita para <opcao> por decisao do humano.
- **candidato a ADR — fase de decisões da sdd-design-docs** <!-- so quando passar os 3 Es -->
```

Ao materializar o ADR (se passar o gate), o ADR herda as opcoes A/B/C como _Considered Options_,
registra a escolha em _Decision Outcome_, e cita em _More Information_ a origem retroativa
(`Origem: decisao retroativa, TD-<N>.<i>; decidida na implementacao, documentada apos o fato`). O ADR
tambem fica em alto nivel: nunca amarra a decisao a classe/modulo.

## Fronteira (nao confundir)

- **Decisao retroativa != rule de retro.** Uma friccao de PROCESSO recorrente (comando no host, asset
  ausente do dist) vira rule/Working Principle via `sdd-delivery`. Uma DECISAO tecnica implicita da IA
  (nickname, sufixo) vira TD retroativa aqui — e, se passar os 3 Es, ADR. Sao artefatos distintos.
- **Decisao retroativa != decisao normal.** A unica diferenca sao as marcas `retroativa`/nota: a
  decisao normal foi fechada pelo humano ANTES de implementar; a retroativa foi tomada pela IA e
  trazida de volta ao controle humano DEPOIS. O gate dos 3 Es e o ciclo de status sao identicos.
- **Nao editar ADR aceito.** Se a decisao retroativa CONTRARIA um ADR ja `accepted`, nao editar o
  antigo: criar um ADR novo que o `supersede` (ver `status-lifecycle.md`).
