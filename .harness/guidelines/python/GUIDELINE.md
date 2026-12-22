---
name: guideline-python
stack: python
tipo: guideline
based_on: "PEP 8 + PEP 484/604 typing + Context7 (/python/cpython)"
---

# GUIDELINE - Python

Guideline tecnico (how-to) para escrever e validar codigo Python idiomatico no BrainWork.
Consumido por implement-feature (fazer do jeito certo) e evaluate (validar o que foi feito).
Este arquivo NAO e uma spec: aqui codigo real de stack e permitido e desejavel.

Alvo: Python 3.11+ (sintaxe moderna: `X | Y`, generics `def f[T]`, `match`, `tomllib`).
Se o projeto fixar versao menor, respeitar o piso do projeto e degradar a sintaxe
(ex.: `Optional[T]` em vez de `T | None` so quando 3.9-).

---

## 1. Visao geral / Quando aplicar

Aplicar SEMPRE que a tarefa produzir ou revisar codigo Python: modulos de dominio,
servicos, adapters, scripts, libs internas. Guidelines de framework (FastAPI, Django,
pytest) COMPLEMENTAM este arquivo com regras especificas; em conflito, o guideline do
framework vence no escopo dele, este vence no Python "puro".

Quando NAO aplicar isoladamente: notebooks de estudo exploratorios e one-off scripts
descartaveis podem relaxar tipagem/estrutura, mas nunca seguranca (secao 6).

Objetivo do guideline, em ordem de prioridade:

1. Legibilidade (PEP 8 / PEP 20 - "Zen of Python").
2. Contratos explicitos (type hints em toda fronteira publica).
3. Codigo idiomatico (usar a linguagem, nao lutar contra ela).
4. Erros tratados na fronteira, nunca engolidos no meio.

---

## 2. Convencoes

### 2.1 Layout e formatacao (PEP 8)

- Indentacao: 4 espacos, nunca tabs. Sem mistura.
- Linha: alvo 88 colunas (padrao black/ruff). Docstrings/comentarios ate 72.
- Encoding: UTF-8, sem BOM. Uma declaracao por linha.
- Duas linhas em branco entre funcoes/classes de topo; uma entre metodos.
- Imports: um por linha, agrupados em 3 blocos separados por linha em branco:
  1. stdlib, 2. terceiros, 3. locais/projeto. Ordenar alfabeticamente dentro do bloco.
- Sem imports relativos implicitos; usar `from pacote.modulo import X` (absoluto)
  ou explicito relativo `from .modulo import X` dentro do pacote.
- Nunca `from modulo import *`.
- Ferramentas: formatar com `black` (ou `ruff format`) e lint com `ruff`.
  O guideline descreve a regra; a ferramenta aplica. Nao formatar a mao.

### 2.2 Nomenclatura

| Elemento              | Convencao          | Exemplo                     |
| --------------------- | ------------------ | --------------------------- |
| Modulo / pacote       | `snake_case` curto | `user_repository.py`        |
| Funcao / metodo / var | `snake_case`       | `find_by_id`, `total_price` |
| Classe / Exception    | `PascalCase`       | `OrderService`, `NotFound`  |
| Constante             | `UPPER_SNAKE`      | `MAX_RETRIES`               |
| "Privado" (convencao) | prefixo `_`        | `_cache`, `_normalize`      |
| Type var / type param | `PascalCase` curto | `T`, `TModel`, `KeyT`       |

- Nomes descritivos e pronunciaveis. Evitar abreviacoes obscuras (`usr`, `qty` ok se
  amplamente entendido; `u`, `q` nao). Booleanos como afirmacao: `is_active`, `has_stock`.

### 2.3 Tipagem (PEP 484 / 604 / 585)

- Anotar TODA funcao/metodo publico: parametros e retorno. Retorno `None` explicito.
- Usar generics built-in: `list[str]`, `dict[str, int]`, `tuple[int, ...]`
  (nao `List`, `Dict` do `typing`, exceto em Python 3.8-).
- Unioes com `X | Y`; opcional como `T | None` (nao `Optional[T]` em 3.10+).
- Generics de funcao/classe com a sintaxe de type params (3.12+):
  `def first[T](xs: list[T]) -> T | None`. Em 3.11-, usar `TypeVar`.
- Aliases: `type UserId = int` (3.12+) ou `UserId: TypeAlias = int`.
- Fronteiras estruturadas: `TypedDict` para dicts com forma fixa; `Protocol` para
  duck typing tipado (favorece inversao de dependencia sem heranca).
- Rodar `mypy --strict` (ou `pyright`) no CI. Nunca silenciar com `# type: ignore`
  sem comentario justificando o motivo.

### 2.4 Docstrings

- PEP 257: docstring em modulo, classe e funcao publica nao trivial. Estilo consistente
  no projeto (Google ou NumPy). Primeira linha imperativa e curta ("Retorna...", nao
  "Esta funcao retorna...").
- Nao repetir na docstring o que o type hint ja diz; documentar CONTRATO: efeitos,
  invariantes, excecoes levantadas, unidades.
- Docs tecnicas em pt-BR, sem emoji.

---

## 3. Padroes idiomaticos (com exemplos)

### 3.1 EAFP, nao LBYL

Idiomatico Python: "pedir perdao, nao permissao". Tratar o caso normal direto e
capturar a excecao especifica.

```python
# idiomatico (EAFP)
def get_config(data: dict[str, str], key: str) -> str:
    try:
        return data[key]
    except KeyError as exc:
        raise ConfigError(f"chave ausente: {key}") from exc

# menos idiomatico (LBYL) - condicao de corrida em I/O, mais verboso
def get_config_lbyl(data: dict[str, str], key: str) -> str:
    if key not in data:
        raise ConfigError(f"chave ausente: {key}")
    return data[key]
```

### 3.2 Comprehensions e generators

Preferir comprehensions a `map`/`filter`+`lambda`. Usar generator quando o resultado
e consumido uma vez ou pode ser grande (memoria).

```python
actives = [u for u in users if u.is_active]              # lista
totals = {u.id: u.total for u in users}                  # dict
big_sum = sum(row.value for row in rows)                 # generator: nao materializa
```

Regra: se a comprehension precisa de mais de uma clausula `if`/`for` aninhada ou nao
cabe legivel em ~2 linhas, escrever um loop `for` normal.

### 3.3 Estruturas de dados: dataclass / enum / namedtuple

Modelar dados com `@dataclass` (mutavel) ou `frozen=True` (imutavel, hashable).
Nao usar dict solto para entidade com forma conhecida.

```python
from dataclasses import dataclass, field
from enum import Enum


class Status(Enum):
    DRAFT = "draft"
    PUBLISHED = "published"


@dataclass(frozen=True, slots=True)
class Article:
    id: int
    title: str
    status: Status = Status.DRAFT
    tags: tuple[str, ...] = field(default_factory=tuple)
```

`slots=True` reduz memoria e evita atributos acidentais. Nunca usar mutavel
(`[]`, `{}`) como default direto de parametro/campo; usar `field(default_factory=...)`.

### 3.4 Context managers para recursos

Todo recurso (arquivo, conexao, lock) fecha via `with`. Escrever context managers
proprios com `contextlib.contextmanager` quando necessario.

```python
from contextlib import contextmanager
from collections.abc import Iterator


@contextmanager
def transaction(conn: Connection) -> Iterator[Connection]:
    tx = conn.begin()
    try:
        yield conn
        tx.commit()
    except Exception:
        tx.rollback()
        raise
```

### 3.5 Pattern matching (3.10+)

Usar `match` para desestruturar e ramificar por forma, nao como `switch` de igualdade
trivial (para isso, `if/elif` ou dict-dispatch bastam).

```python
def area(shape: Shape) -> float:
    match shape:
        case Circle(radius=r):
            return 3.14159 * r * r
        case Rectangle(width=w, height=h):
            return w * h
        case _:
            raise ValueError(f"forma nao suportada: {shape!r}")
```

### 3.6 Tipos e assinaturas na fronteira publica

Contrato explicito em cada modulo publico; usar `Protocol` para desacoplar do
concreto e permitir teste/duplo facil.

```python
from typing import Protocol


class UserRepository(Protocol):
    def find_by_id(self, user_id: int) -> User | None: ...
    def save(self, user: User) -> None: ...


def deactivate(repo: UserRepository, user_id: int) -> None:
    user = repo.find_by_id(user_id)
    if user is None:
        raise UserNotFound(user_id)
    user.is_active = False
    repo.save(user)
```

### 3.7 Erros na fronteira (regra central)

- Definir excecoes de DOMINIO proprias, herdando de uma base do projeto, nunca de
  `Exception` cru para erros de negocio.
- Capturar SEMPRE a excecao mais especifica possivel. `except Exception` so na borda
  externa (handler HTTP, worker, CLI) para logar e converter, e ali normalmente
  re-levantar ou mapear.
- Preservar a causa com `raise NovoErro(...) from exc`.
- Nunca `except:` nu nem `except Exception: pass` (engolir erro).

```python
class DomainError(Exception):
    """Base de erros de negocio deste dominio."""


class UserNotFound(DomainError):
    def __init__(self, user_id: int) -> None:
        super().__init__(f"usuario {user_id} nao encontrado")
        self.user_id = user_id


# borda externa (ex.: CLI/handler): traduz dominio -> saida, loga inesperado
def main(user_id: int) -> int:
    try:
        deactivate(repo, user_id)
    except UserNotFound as exc:
        log.warning("nao encontrado: %s", exc)
        return 1
    except DomainError:
        raise                       # erro de negocio previsto sobe tratado acima
    except Exception:               # so aqui: ultimo recurso
        log.exception("falha inesperada")
        return 2
    return 0
```

### 3.8 Logging, nao print

Usar `logging` com logger por modulo (`log = logging.getLogger(__name__)`).
Nunca `print` em codigo de biblioteca/servico. Passar args ao logger (`log.info("x=%s", x)`),
nao formatar antes (evita custo e vaza dados so quando o nivel esta ativo).
Erros com stacktrace: `log.exception(...)` dentro do `except`.

### 3.9 Organizacao de projeto

Layout `src/` recomendado; config em `pyproject.toml` (PEP 621).

```
projeto/
  pyproject.toml          # build, deps, config de ruff/black/mypy/pytest
  src/
    pacote/
      __init__.py
      domain/             # entidades, value objects, excecoes de dominio
      services/           # casos de uso; orquestram dominio + portas
      adapters/           # implementacoes de I/O (db, http, fs)
      ports/              # Protocols/interfaces
  tests/
```

Regra de dependencia: `domain` nao importa `adapters`. Fronteira I/O isolada em
`adapters`, plugada via `ports` (Protocol). Uma classe publica por arquivo.

---

## 4. Anti-padroes (evitar)

- `except:` nu ou `except Exception: pass` -> mascara bugs. Ver 3.7.
- Mutavel como default de parametro (`def f(x=[])`) -> estado compartilhado entre chamadas.
- Comparar com `== None` / `== True` -> usar `is None`, `if flag:`.
- `type(x) == C` para checar tipo -> usar `isinstance(x, C)`.
- Wildcard `from m import *` -> polui namespace, quebra ferramentas.
- Deus-modulo/util.py generico -> separar por responsabilidade.
- Retornar `None` ou dict "ok/erro" para sinalizar falha -> levantar excecao de dominio.
- Tipagem `Any` por preguica -> usar `Protocol`/`TypedDict`/generic; `Any` so quando
  genuinamente dinamico e justificado.
- String concatenada em log/SQL/shell -> ver seguranca (secao 6).
- Estado global mutavel / singletons implicitos -> injetar dependencias.
- `print` para diagnostico em codigo de producao -> usar `logging`.
- Metodos gigantes / muitos parametros posicionais -> extrair, usar dataclass de args
  ou keyword-only (`def f(*, a, b)`).

---

## 5. Testes

Detalhes de framework ficam no guideline `pytest`. Regras de fundo aqui:

- Cobertura minima 90%; incluir casos de erro e de borda, nao so o caminho feliz.
- Teste testa COMPORTAMENTO/contrato, nao implementacao interna. Nomear pelo cenario:
  `test_deactivate_raises_when_user_absent`.
- Padrao Arrange-Act-Assert; um conceito por teste.
- Isolar I/O com dublos que respeitam o `Protocol` da porta (fake/stub), nao mockar
  tudo cegamente. Preferir fake real a mock quando a logica importa.
- Verificar excecoes com `pytest.raises(UserNotFound)`; asserir tambem a mensagem/atributo
  quando fizer parte do contrato.
- Determinismo: sem rede/relogio/random reais; injetar clock/seed. Sem ordem entre testes.

```python
import pytest


def test_deactivate_raises_when_user_absent() -> None:
    repo = FakeUserRepository(users=[])          # dublo que implementa o Protocol
    with pytest.raises(UserNotFound) as exc:
        deactivate(repo, user_id=42)
    assert exc.value.user_id == 42
```

---

## 6. Seguranca

- Nunca hardcode segredo (chave/token/senha/URL privada). Ler de ambiente/`.env`
  (gitignored) ou secret manager. Guideline nunca cita valor real.
- SQL: sempre parametrizado (`cursor.execute(sql, params)` / bind do ORM). Jamais
  f-string/concatenacao com input -> injecao.
- Shell/subprocess: `subprocess.run([...], shell=False)` com lista de args; nunca
  `shell=True` com input do usuario.
- Nunca `eval`/`exec`/`pickle.loads` sobre dado nao confiavel. Desserializar com
  `json`; para YAML usar `yaml.safe_load`.
- Path traversal: validar/normalizar caminhos vindos de fora (`Path(base) / name`
  com checagem de que resolve dentro de `base`).
- Nao logar dados sensiveis (senha, token, PII). Redigir antes de logar.
- HTTP: sempre validar/timeout nas chamadas de rede; nunca desabilitar verificacao TLS.
- Aleatoriedade de seguranca: `secrets`, nunca `random`.
- Rodar auditoria de deps/estatica (ex.: `pip-audit`, `bandit`, ruff security rules).

---

## 7. Checklist (usar em implement-feature e evaluate)

Formatacao e estilo

- [ ] Passa `ruff` e `black`/`ruff format` sem alteracoes pendentes.
- [ ] Imports em 3 blocos ordenados; sem `import *`.
- [ ] Nomenclatura PEP 8 (snake/Pascal/UPPER) coerente.

Tipagem e contrato

- [ ] Toda funcao/metodo publico anotado (params + retorno).
- [ ] Sintaxe moderna (`X | Y`, generics built-in) conforme versao do projeto.
- [ ] `mypy --strict`/pyright limpo; sem `# type: ignore` sem justificativa.
- [ ] Fronteiras com `Protocol`/`TypedDict`/dataclass, nao dict/`Any` solto.

Idiomatico e estrutura

- [ ] EAFP onde couber; comprehension legivel ou loop explicito.
- [ ] Recursos via `with`; sem mutavel como default.
- [ ] Uma classe publica por arquivo; `domain` nao importa `adapters`.
- [ ] `logging` por modulo; sem `print` em codigo de servico/lib.

Erros

- [ ] Excecoes de dominio proprias; captura especifica; `except Exception` so na borda.
- [ ] Causa preservada com `raise ... from exc`; nenhum erro engolido.

Testes

- [ ] Cobertura >= 90% incluindo erros/bordas; testes deterministas e isolados.
- [ ] Casos de excecao verificados (`pytest.raises`), inclusive atributos do contrato.

Seguranca

- [ ] Sem segredo hardcoded; SQL parametrizado; sem `shell=True`/`eval` sobre input.
- [ ] Desserializacao segura; TLS verificado; PII fora de logs.
