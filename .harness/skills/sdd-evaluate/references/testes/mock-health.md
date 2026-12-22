# Mock health — <= 3 mocks por teste

> Sub-skill de `test-guide`. Carregar ao ver mocks. Excesso de mock e sinal de design acoplado E de teste
> que nao prova nada (fase do ciclo M06: 425 linhas mockando tudo = teste inutil).

## Regra

- **<= 3 mocks por teste.** Acima disso, e sinal de alerta (nao proibicao absoluta, mas exige justificativa).
- **Mockar so a fronteira externa** (rede, relogio, filesystem, servico de terceiro), NAO os colaboradores de dominio.
- **Preferir dependencia real** a mock quando o custo permitir (banco de teste real > repo mockado).

## Por que over-mock e ruim

1. **Nao testa o que importa.** Se voce mocka o `JWTService`, o teste do login nao prova que o token e gerado com a assinatura certa — so prova que a funcao foi chamada.
2. **Acopla o teste a implementacao.** Refatorar quebra o teste sem bug real (fragil).
3. **Falsa seguranca.** Suite verde grande, cobertura alta, zero protecao contra bug de dominio.

## Diagnostico no AUDIT

| Sinal                                                               | Acao                                              |
| :------------------------------------------------------------------ | :------------------------------------------------ |
| > 3 mocks e todos de dominio                                        | reescrever com deps reais ou dividir o alvo (SRP) |
| mock do proprio SUT (system under test)                             | remover — nao se mocka o que se testa             |
| mock so para "passar" (retorno fixo sem assercao de interacao real) | teste inutil -> candidato a delecao               |
| assert so em "foi chamado" (verify), sem checar efeito              | fraco -> checar o resultado observavel            |

## Excecao legitima

- Teste de erro que exige simular falha da dependencia externa (timeout de rede, banco fora): mock e a forma certa.
- Determinismo de tempo/aleatoriedade: mockar `now()`/random e valido (fronteira nao-deterministica).
