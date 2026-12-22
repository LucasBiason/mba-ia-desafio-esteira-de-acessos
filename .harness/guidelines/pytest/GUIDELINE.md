---
name: guideline-pytest
stack: pytest
tipo: guideline
based_on: "pytest official conventions (Context7 /websites/pytest_en_stable, pytest-mock, pytest-cov) + FIRST principles"
---

# GUIDELINE - pytest

How-to tecnico para escrever, organizar e validar testes com pytest nesta engine.
Consumido por implement-feature (para escrever testes do jeito certo) e por
evaluate (para validar que os testes atendem os padroes). Codigo E permitido
aqui (diferente das specs). ASCII sem acento; sem emoji.

Base de convencoes: pytest 8.x/9.x, pytest-mock, pytest-cov (branch coverage).

---

## Visao geral / Quando aplicar

Aplique este guideline sempre que a tarefa envolver:

- Escrever testes de unidade, integracao ou funcionais em Python.
- Estruturar fixtures, parametrizacao, mocks ou dubles de teste.
- Configurar cobertura (pytest-cov) e o gate de cobertura minima.
- Validar (evaluate) uma suite existente contra os principios FIRST.

NAO aplique para: testes de contrato/API E2E puramente em Postman/Newman,
testes de carga (usar ferramenta dedicada), ou linters/formatadores (fora do
escopo de teste).

Meta de qualidade da engine: **cobertura minima 90%**, casos de erro/borda
sempre cobertos, testes seguindo FIRST.

### Principios FIRST (norteiam toda a suite)

| Letra | Principio       | O que significa na pratica                                                               |
| ----- | --------------- | ---------------------------------------------------------------------------------------- |
| F     | Fast            | Testes rapidos. Sem I/O real, sem sleep, sem rede. Mock o que for lento.                 |
| I     | Isolated        | Independentes entre si. Nenhum teste depende da ordem ou do estado de outro.             |
| R     | Repeatable      | Mesmo resultado em qualquer maquina/execucao. Sem depender de relogio/rede/random livre. |
| S     | Self-validating | O teste passa ou falha sozinho via assert. Sem inspecao manual de output.                |
| T     | Timely          | Escritos junto com o codigo (ou antes). Cobrem o comportamento, nao a implementacao.     |

---

## Convencoes

### Layout e descoberta

- Diretorio `tests/` na raiz do projeto (fora do pacote de aplicacao) ou
  `src/`-layout com `tests/` irmao de `src/`. Preferir `tests/` externo.
- Arquivos: `test_*.py` (ou `*_test.py`). Funcoes: `test_*`. Classes: `Test*`
  (sem `__init__`).
- `conftest.py` guarda fixtures compartilhadas; ele e descoberto automaticamente
  por diretorio (mais proximo do teste tem prioridade). Nao precisa de import.
- Um `conftest.py` por escopo de compartilhamento; nao concentre tudo na raiz.

### Nomes e estrutura AAA

- Nome do teste descreve o comportamento:
  `test_<unidade>_<condicao>_<resultado_esperado>`.
  Ex.: `test_withdraw_insufficient_balance_raises_error`.
- Corpo em tres blocos (Arrange / Act / Assert), separados por linha em branco.
- Um comportamento por teste. Multiplos asserts sao OK se validam o mesmo fato.

### Configuracao central (pyproject.toml)

Configuracao vive no `pyproject.toml` do projeto (nao em arquivos soltos):

```toml
[tool.pytest.ini_options]
minversion = "8.0"
testpaths = ["tests"]
addopts = "-ra --strict-markers --strict-config"
markers = [
    "slow: testes que demoram (deselecionar com -m 'not slow')",
    "integration: testes que tocam recursos externos (dublados)",
]

[tool.coverage.run]
branch = true
source = ["src"]           # ajustar ao pacote real (parametro do projeto)

[tool.coverage.report]
show_missing = true
skip_covered = true
fail_under = 90
exclude_also = [
    "if TYPE_CHECKING:",
    "raise NotImplementedError",
    "\\.\\.\\.",             # protocolos/stubs
]
```

- `--strict-markers` + `markers=[...]`: marker nao declarado vira erro (evita typo silencioso).
- `--strict-config`: erro em chave de config invalida.
- `branch = true`: cobertura de ramos (if/else), nao so de linhas.

---

## Padroes

Exemplos curtos e idiomaticos. Copie a forma, adapte ao dominio.

### 1. Fixtures - preparo e teardown

Fixture entrega dependencia por injecao (nome do parametro = nome da fixture).
Use `yield` para teardown; o codigo apos o `yield` roda na ordem inversa (LIFO).

```python
import pytest


@pytest.fixture
def db_connection():
    conn = FakeConnection()     # sem I/O real: duble rapido
    conn.open()
    yield conn                  # teste roda aqui
    conn.close()                # teardown garantido mesmo se o teste falhar


def test_query_returns_rows(db_connection):
    result = db_connection.execute("SELECT 1")
    assert result == [(1,)]
```

Escopo controla reuso e custo: `function` (default, mais isolado), `class`,
`module`, `package`, `session`. Use escopo maior so para recurso caro e
imutavel entre testes.

```python
@pytest.fixture(scope="module")
def app_config():
    return load_config("test")   # lido uma vez por modulo
```

### 2. Fixture-factory (quando o teste precisa de N variacoes)

Retorne uma funcao interna e limpe os recursos criados no teardown. Evita
proliferar fixtures quase-iguais.

```python
@pytest.fixture
def make_user():
    created = []

    def _make(name, active=True):
        user = User(name=name, active=active)
        created.append(user)
        return user

    yield _make
    for user in created:
        user.delete()


def test_active_users_filter(make_user):
    make_user("alice", active=True)
    make_user("bob", active=False)
    assert count_active() == 1
```

### 3. Parametrize - varrer casos com um so teste

Uma tabela de entradas/saidas em vez de N testes copiados. Use `ids` legiveis.

```python
@pytest.mark.parametrize(
    "value, expected",
    [
        (0, "zero"),
        (1, "positivo"),
        (-1, "negativo"),
    ],
    ids=["zero", "positivo", "negativo"],
)
def test_classify(value, expected):
    assert classify(value) == expected
```

`pytest.param` permite id + marker por caso (ex.: marcar um caso como xfail):

```python
@pytest.mark.parametrize(
    "expr, expected",
    [
        ("2+2", 4),
        pytest.param("1/0", None, marks=pytest.mark.xfail(raises=ZeroDivisionError)),
    ],
)
def test_eval(expr, expected):
    assert evaluate(expr) == expected
```

### 4. Casos de erro e borda

Erro esperado com `pytest.raises`; valide a mensagem com `match` (regex):

```python
def test_withdraw_over_balance_raises():
    account = Account(balance=100)
    with pytest.raises(InsufficientFunds, match="saldo insuficiente"):
        account.withdraw(150)
```

Parametrizar sucesso E erro na mesma tabela usando `nullcontext`:

```python
from contextlib import nullcontext
import pytest


@pytest.mark.parametrize(
    "divisor, expectation",
    [
        (2, nullcontext(3)),
        (0, pytest.raises(ZeroDivisionError)),
    ],
)
def test_divide(divisor, expectation):
    with expectation as expected:
        assert divide(6, divisor) == expected
```

Bordas obrigatorias a cobrir: vazio/None, zero, limite minimo e maximo,
colecao de um elemento, valores negativos, unicode/string vazia, timeout/erro
do colaborador dublado.

### 5. Mocks com pytest-mock (`mocker`)

Prefira a fixture `mocker` a `unittest.mock.patch` manual: o unpatch e
automatico no fim do teste (isolamento). Regra de ouro: **faca patch onde o
objeto e USADO, nao onde e definido**.

```python
# codigo em app/service.py:  from app import gateway; gateway.charge(...)
def test_checkout_charges_gateway(mocker):
    charge = mocker.patch("app.service.gateway.charge", return_value="ok")
    checkout(order_id=42)
    charge.assert_called_once_with(order_id=42)
```

`autospec=True` para que o mock respeite a assinatura real (pega chamada errada):

```python
def test_uses_client(mocker):
    client = mocker.patch("app.service.HttpClient", autospec=True)
    run()
    client.return_value.get.assert_called_once_with("/health")
```

`spy` quando quiser observar SEM substituir o comportamento real:

```python
def test_spy_keeps_behavior(mocker):
    calc = Calculator()
    spy = mocker.spy(calc, "add")
    assert calc.add(2, 3) == 5      # real executa
    spy.assert_called_once_with(2, 3)
    assert spy.spy_return == 5
```

Simular falha do colaborador com `side_effect`:

```python
def test_retry_on_timeout(mocker):
    fetch = mocker.patch("app.service.fetch", side_effect=[TimeoutError, "ok"])
    assert resilient_fetch() == "ok"
    assert fetch.call_count == 2
```

### 6. Cobertura (pytest-cov)

Rodar com cobertura de ramos e relatorio de linhas faltantes:

```bash
pytest --cov=src --cov-branch --cov-report=term-missing --cov-fail-under=90
```

- `--cov=<pacote>`: mede o pacote de aplicacao (nao o de testes).
- `--cov-branch`: conta ramos (if verdadeiro E falso).
- `--cov-fail-under=90`: falha a suite abaixo do gate da engine.
- Em CI, gerar tambem XML/HTML: `--cov-report=xml:coverage.xml --cov-report=html:htmlcov`.

Excluir linhas nao-testaveis via `exclude_also` no config (ver acima) -
nunca inflar cobertura com `# pragma: no cover` amplo.

---

## Anti-padroes

Evite (o evaluate deve reprovar):

- **I/O real em teste de unidade** (rede, disco, banco, `time.sleep`): quebra
  Fast e Repeatable. Duble tudo que for externo.
- **Testes acoplados por ordem/estado global**: quebra Isolated. Nada de estado
  mutavel de modulo compartilhado sem teardown.
- **Patch no lugar errado** (`mocker.patch("lib.func")` quando o codigo importou
  `from lib import func`): o mock nunca e aplicado. Patch no ponto de uso.
- **Mock sem `autospec`/assinatura**: mock aceita qualquer chamada e mascara
  bugs de contrato.
- **Assert em detalhe de implementacao** (numero de chamadas internas nao
  observaveis) em vez do comportamento observavel.
- **`assert` sem mensagem em erro nao-obvio**, ou `try/except` engolindo a falha
  em vez de `pytest.raises`.
- **Logica no teste** (loops/ifs decidindo o esperado): usar `parametrize`.
- **`time.sleep` para sincronizar**: dublar relogio (`mocker.patch`), usar
  `freezegun` ou injetar o tempo.
- **Random/data/uuid sem seed ou sem injecao**: quebra Repeatable.
- **`# pragma: no cover` para inflar numero** sem justificativa de codigo
  inalcancavel.

---

## Testes (como validar esta suite)

Checagens que o evaluate roda sobre a suite:

- `pytest -q` passa localmente e em CI, sem flakes.
- `pytest -p no:randomly` e `pytest -p randomly` (se plugin presente) dao o
  mesmo resultado -> confirma Isolated/Repeatable.
- `pytest --collect-only` nao mostra markers desconhecidos (`--strict-markers`).
- Rodar em paralelo (`pytest -n auto` com pytest-xdist) nao muda o resultado ->
  confirma isolamento.
- Cobertura >= 90% com `--cov-branch`; casos de erro/borda presentes por
  unidade publica.

---

## Seguranca

- **Nunca** hardcode segredo, token, senha ou dado pessoal em teste/fixture.
  Use variavel de ambiente, `.env` (gitignored) ou fixture que injeta valor
  fake/parametrizado.
- Dados sensiveis fora de logs e de output de teste (nao imprimir credenciais
  em asserts ou mensagens de falha).
- Fixtures que tocam recurso externo devem ser dubladas por padrao; teste que
  exige recurso real fica sob marker (`integration`) e NAO roda por default.
- Nao aponte testes para servicos/URLs/DBs de producao. Destino de recurso e
  parametro/config de runtime, nunca embutido.
- Nao comitar artefatos de cobertura com paths absolutos privados; `.coverage`,
  `htmlcov/`, `coverage.xml` no `.gitignore`.

---

## Checklist

Antes de considerar a tarefa de teste pronta:

- [ ] Arquivos/funcoes seguem `test_*`; fixtures em `conftest.py` por escopo.
- [ ] Estrutura AAA clara; um comportamento por teste; nome descreve o caso.
- [ ] Casos de sucesso, erro (`pytest.raises` com `match`) e borda cobertos.
- [ ] Variacoes via `parametrize` com `ids` legiveis (sem loop/if no teste).
- [ ] Colaboradores externos dublados com `mocker` (patch no ponto de USO,
      `autospec` onde couber); `spy` quando comportamento real importa.
- [ ] Nenhum I/O real, sleep, rede ou random sem seed (FIRST: Fast/Repeatable).
- [ ] Testes independentes de ordem; teardown via `yield` limpa tudo (Isolated).
- [ ] Cobertura `--cov-branch` >= 90%; `--cov-fail-under=90` no config/CI.
- [ ] Sem segredo/dado pessoal em fixtures; recursos reais sob marker `integration`.
- [ ] `--strict-markers` e `--strict-config` ativos; markers declarados.
