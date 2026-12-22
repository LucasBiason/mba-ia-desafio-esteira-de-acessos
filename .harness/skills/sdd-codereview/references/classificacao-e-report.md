# Classificacao dos achados, tom do comentario e formato do relatorio

> Mini-skill (uma responsabilidade): classificar cada achado, escrever o comentario que ensina (nao constrange) e montar o relatorio priorizado com veredito. Leia na etapa 5.

## Classificacao em 3 niveis (destrava o PR sem perder qualidade)

| Nivel      | Cor      | Significado                                       | Acao no merge                                    |
| ---------- | -------- | ------------------------------------------------- | ------------------------------------------------ |
| Bloqueante | vermelho | bug que quebra, vuln de seguranca, perda de dado  | **nao sobe** sem corrigir                        |
| Importante | amarelo  | code smell, perf, falta de teste, lacuna não obrigatória | corrige, ou vira **debito / to-do** se ha pressa |
| Opcional   | verde    | estilo, melhoria, doc, perfumaria                 | **criterio do autor** (sem briga)                |

- PR só com importantes / opcionais pode ser aprovado com sugestões quando nenhum critério obrigatório, gate ou decisão humana ficou pendente. Violação comprovada de contrato ou de aceite obrigatório é bloqueante, mesmo que tenha baixo custo de correção.
- Preferencia pessoal e estetica -> opcional (verde), nunca bloqueante. Bloquear por gosto e anti-padrao.
- Bug de correcao real (o que esta skill caca) tende a **bloqueante** ou **importante**; "poderia ficar mais limpo" e opcional e integra a fase de simplificação desta revisão.

## Tom do comentario (o lado humano — vale para IA tambem)

O que **ajuda** (ensina, desperta o raciocinio do autor):

- Especifico: aponta o **trecho exato** + **por que quebra em producao** + **sugestao com exemplo** (custa segundos).
- Tom de pergunta: _"Se o registro nao existir, o lookup devolve null e o acesso ao campo estoura. Acho melhor tratar o nao-encontrado antes. Poderia ajustar, por favor?"_
- Mira no **codigo, nao na pessoa**. Codigo ruim != dev ruim (prazo, cansaco, regra nova).
- Linka o padrao / guideline / doc do projeto quando existir (discussao fica tecnica, nao preferencia).

O que **NAO** ajuda (nunca escrever assim):

- "Esta errado isso, obviamente vai estourar." / "Voce testou?" / "Refaz, assim nao da." / sarcasmo / "Voce sempre esquece de tratar erro."
- Nitpicking excessivo; discutir 1h por nome de variavel; elogio em comentario **aberto** que trava o PR (elogio vai no chat).

## Formato do relatorio

```markdown
## Code Review: <feature / PR>

### Sumario

- Arquivos: X modificados | Linhas: +Y / -Z
- Contexto: <spec / contract / ADR / PRD usados na revisao>
- Gates deterministicos: build [pass/fail/pending/não aplicável] · testes [pass/fail/pending/não aplicável] · lint [pass/fail/pending/não aplicável] · secret-scan [pass/fail/pending]
- Achados: A bloqueantes · B importantes · C opcionais
- Escalado ao humano: <dominios criticos, se houver>

### Bloqueantes (vermelho — nao sobe)

1. **arquivo:linha** — <problema, por que quebra em producao>
   - Sugestao: <exemplo>
   - Cobre: <AC / contrato afetado, se aplicavel>

### Importantes (amarelo — corrige ou vira debito)

2. **arquivo:linha** — <...>

### Opcionais (verde — criterio do autor)

3. **arquivo:linha** — <...>

### Pontos positivos

- <reconhecer o que esta bem feito>

### Veredito

- [ ] Aprovado
- [ ] Aprovado com sugestoes
- [ ] Precisa de correcoes (wait for author)
```

## Regras do relatorio

- **Priorizado**: bloqueantes primeiro; o leitor age de cima para baixo.
- Cada achado **confirmado** (arquivo aberto) antes de entrar — nao listar hipotese nao verificada como fato.
- Todo achado com **arquivo:linha** clicavel + sugestao acionavel.
- Reconhecer o positivo (nao so problema) — mas fora do fluxo de comentario que bloqueia.
- Veredito explicito; se ha bloqueante ou dominio critico pendente de humano, nao e "aprovado".
- Nao vazar segredo / PII / SQL de erro real do sistema no report (rotulo neutro; nada de `.vault`).
