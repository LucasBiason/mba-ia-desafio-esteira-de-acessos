# Autocritica das Assercoes (Grader no Evaluator)

> Metodo de avaliacao profunda: o avaliador nao deve apenas checar se um teste passou ou deu exit 0. Ele deve auditar a propria assercao para garantir que ela realmente discrimina o comportamento correto contra um falso positivo.

---

## 1. O Risco da Assercao Nao-Discriminante (Falso Conforto)

> **Regra de Ouro do MiniBrain:**
> "Passar em todos os testes nao prova cobertura adequada; prova apenas conformidade com os testes que foram escritos."
> Um teste que apenas verifica se uma chamada "respondeu status 200" ou "nao lancou erro" pode mascarar um retorno vazio, campos ausentes ou persistencia incompleta.

---

## 2. Checklist do Grader (Auditando o Criterio)

Ao avaliar cada criterio do `contract.md`, o `evaluator` submete a assercao a 4 perguntas criticas:

1. **A assercao discrimina a regra de negocio?**
   - *Fragil:* `expect(response.status).toBe(200)`
   - *Forte:* `expect(response.status).toBe(200)` E `expect(response.body.id).toBeDefined()` E `expect(response.body.status).toBe("ACTIVE")`

2. **O teste valida a assinatura do erro no sad path?**
   - *Fragil:* `expect(() => action()).toThrow()` (qualquer erro passa, inclusive TypeError sintatico)
   - *Forte:* `expect(() => action()).toThrow(EmailAlreadyExistsException)` com validacao da mensagem e codigo de conflito 409.

3. **Ha prova de persistencia real no banco (Side Effect)?**
   - Nao basta checar o retorno da funcao. O avaliador verifica se o registro foi de fato inserido/atualizado no banco de dados efemero ou se foi apenas retornado em memoria.

4. **Claims Implicitas foram validadas?**
   - Se a funcionalidade diz "cadastra usuario e envia e-mail", validar apenas o cadastro deixa a claim de envio sem verificacao. O teste deve inspecionar o MailPit local para confirmar o e-mail recebido.

---

## 3. Avaliacao em Dois Eixos no eval-report

O veredito do avaliador passa a reportar dois eixos complementares:
- **Eixo 1 — Spec & Contract Compliance:** O software cumpre todos os requisitos do `contract.md` com evidencias provadas (PASS/FAIL).
- **Eixo 2 — Qualidade e Robustez Estrutural:** O codigo adere a arquitetura sem atalhos perigosos, over-mocking ou assercoes superficiais.
