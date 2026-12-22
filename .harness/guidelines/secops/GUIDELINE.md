---
name: secops
stack: "OWASP / seguranca em programacao"
tipo: guideline
based_on: "OWASP Cheat Sheet Series + OWASP Top 10 (via Context7)"
---

# Guideline: OWASP / Seguranca em Programacao

How-to tecnico para escrever e validar codigo seguro. Consumido por
`implement-feature` (fazer do jeito certo) e por `evaluate` (validar o que
foi feito). Codigo aqui e permitido e desejado: sao exemplos curtos e
idiomaticos. Exemplos em Python por padrao (stack canonica do engine:
FastAPI/Django); os principios sao portaveis para qualquer linguagem.

---

## 1. Visao geral / Quando aplicar

Aplique este guideline SEMPRE que a feature tocar em pelo menos um destes
pontos:

- Recebe input de fora do processo (HTTP, fila, arquivo, CLI, webhook, LLM).
- Le/grava em banco, cache, filesystem, ou monta comando de shell.
- Autentica usuario, verifica permissao, ou emite/valida token/sessao.
- Manipula segredo (senha, API key, token, chave privada, connection string).
- Cifra, assina, gera aleatorio, ou faz hash com proposito de seguranca.
- Renderiza dado controlavel pelo usuario em HTML, SQL, template ou log.

Se nada disso ocorre, o guideline de seguranca ainda vale como checklist
final (secao 8), mas o esforco e menor.

Mapa rapido OWASP Top 10 (2021) -> secao deste guia:

| OWASP Top 10                           | Secao |
| -------------------------------------- | ----- |
| A01 Broken Access Control              | 4     |
| A02 Cryptographic Failures             | 6, 7  |
| A03 Injection                          | 3     |
| A04 Insecure Design                    | 2     |
| A05 Security Misconfiguration          | 2, 7  |
| A06 Vulnerable/Outdated Components     | 2, 7  |
| A07 Identification & Authn Failures    | 5     |
| A08 Software & Data Integrity Failures | 5, 6  |
| A09 Logging & Monitoring Failures      | 7     |
| A10 Server-Side Request Forgery (SSRF) | 3     |

---

## 2. Convencoes

Principios que atravessam todas as secoes:

- **Defense in depth**: nunca dependa de uma unica barreira. Query
  parametrizada NAO dispensa validacao de input; validacao NAO dispensa
  autorizacao.
- **Fail secure / deny by default**: na duvida, negue. Erro em check de
  permissao => 403, nunca "passa". Config ausente => rejeita, nao usa
  default inseguro.
- **Allowlist, nunca blocklist**: descreva o que e valido, nao o que e
  proibido. Blocklist sempre tem furo.
- **Validacao server-side e obrigatoria**: validacao no cliente e UX, nao
  seguranca. Todo input revalida no servidor.
- **Menor privilegio**: usuario de banco, token, container e processo tem
  o minimo necessario. Nada de `root`/`admin`/`GRANT ALL`.
- **Segredo fora do codigo**: zero credencial hardcoded, zero em log, zero
  em mensagem de erro, zero em repo. Sempre env var / secret manager.
- **Nao invente cripto**: use bibliotecas revisadas. Nunca implemente
  algoritmo proprio, nunca "melhore" um existente.

---

## 3. Padroes de Input Validation e Injection (A03, A10)

> Toda entrada externa e hostil ate prova em contrario.

### 3.1 Validacao de entrada (allowlist + schema)

Valide **tipo, tamanho, formato e faixa** na fronteira, com schema
declarativo (Pydantic no FastAPI, serializers no Django, Zod no front).

```python
from pydantic import BaseModel, EmailStr, Field

class CreateUser(BaseModel):
    email: EmailStr
    # allowlist por regex + limite de tamanho evita overflow e payloads absurdos
    username: str = Field(min_length=3, max_length=32, pattern=r"^[a-zA-Z0-9_]+$")
    age: int = Field(ge=0, le=130)
```

Regras: length limits sempre; character allowlist quando o dominio permite;
rejeite (nao "sanitize e siga") quando falhar. Mensagem de erro generica,
sem ecoar o payload inteiro.

### 3.2 SQL Injection: query parametrizada, sempre

O driver separa codigo de dado. Nunca concatene/interpole input em SQL.

```python
# CERTO - placeholder parametrizado, o driver escapa o valor
cur.execute("SELECT id, name FROM users WHERE email = %s", (email,))

# CERTO - ORM ja parametriza
User.objects.filter(email=email)          # Django
session.execute(select(User).where(User.email == email))  # SQLAlchemy
```

Se precisar de identificador dinamico (nome de coluna/tabela), NAO da pra
parametrizar: valide contra allowlist explicita de nomes permitidos.

### 3.3 Command injection e path traversal

```python
import subprocess, shutil
from pathlib import Path

# CERTO - lista de args, sem shell=True (nao ha interpretacao de shell)
subprocess.run(["ffmpeg", "-i", user_file], check=True, shell=False)

# CERTO - resolve e confina o path dentro de um diretorio base
base = Path("/srv/uploads").resolve()
target = (base / user_name).resolve()
if base not in target.parents:
    raise ValueError("path traversal detectado")
```

### 3.4 Output encoding (XSS)

Codifique na saida conforme o contexto (HTML, atributo, JS, URL). Use o
auto-escaping do template engine (Jinja2, Django templates) e nunca o
desligue para dado do usuario. Nunca monte HTML por concatenacao de string.

### 3.5 SSRF (A10)

Requisicao HTTP com URL/host vindo do usuario: valide o host contra
allowlist de destinos, resolva DNS e bloqueie ranges internos
(127.0.0.0/8, 10/8, 172.16/12, 192.168/16, 169.254.169.254, `::1`).
Desabilite redirect automatico para destino nao validado.

---

## 4. Padroes de Access Control / Authorization (A01)

> Autenticacao diz QUEM voce e. Autorizacao diz o que voce PODE. Sao coisas
> diferentes; A01 e a falha #1 do Top 10.

### 4.1 Deny by default + checagem server-side por objeto

```python
def get_document(user, doc_id):
    doc = repo.get(doc_id)
    if doc is None:
        raise NotFound()
    # IDOR: checar OWNERSHIP/permissao no objeto, nao so "esta logado"
    if not can_read(user, doc):
        raise Forbidden()          # nega por padrao
    return doc
```

- **Nunca** confie em ID de recurso vindo do request sem checar se o usuario
  atual tem direito sobre AQUELE objeto (previne IDOR / BOLA).
- Autorizacao no **servidor**, nunca escondendo botao no front.
- Role/claim vem da sessao/token verificado, **nunca** de um campo do request.

### 4.2 Padrao de politica

Centralize a decisao (funcao/policy/decorator), nao espalhe `if role ==`
pelo codigo. Facilita auditoria e evita divergencia.

```python
@require_permission("invoice:approve")
def approve_invoice(user, invoice_id): ...
```

---

## 5. Padroes de Authentication e Password Storage (A02, A07)

> Hash de senha e feito para ser LENTO. Token deve poder ser revogado.

### 5.1 Armazenamento de senha (OWASP atual)

Ordem de preferencia:

1. **Argon2id** - minimo 19 MiB de memoria, 2 iteracoes, paralelismo 1.
2. **scrypt** - custo CPU/mem >= 2^17, block size 8, paralelismo 1.
3. **bcrypt** (legado) - work factor >= 10; senha limitada a 72 bytes.
4. **PBKDF2** (quando exigir FIPS-140) - >= 600.000 iteracoes, HMAC-SHA-256.

Salt unico por senha e obrigatorio (as libs abaixo ja embutem). Considere
um **pepper** (segredo global fora do banco) como camada extra. **Nunca**
use SHA-256/MD5 "puro" para senha: sao rapidos demais.

```python
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError

ph = PasswordHasher(memory_cost=19456, time_cost=2, parallelism=1)  # 19 MiB
hashed = ph.hash(password)     # salt embutido no proprio hash

try:
    ph.verify(hashed, password)
    if ph.check_needs_rehash(hashed):
        hashed = ph.hash(password)   # re-hash quando parametros mudarem
except VerifyMismatchError:
    raise AuthError("credenciais invalidas")
```

### 5.2 Login sem enumeracao de usuario

Resposta e tempo iguais para "usuario nao existe" e "senha errada":
sempre execute o hash (mesmo sem usuario) e retorne a MESMA mensagem
generica. Evita timing attack e enumeracao.

```python
DUMMY_HASH = ph.hash("placeholder")   # constante, calculado no boot
def authenticate(username, password):
    user = repo.find(username)
    ok = ph_verify(user.hashed if user else DUMMY_HASH, password)
    if not user or not ok:
        raise AuthError("Usuario ou senha invalidos")   # mesma msg sempre
    return user
```

### 5.3 Sessao e token

- **Sessao server-side**: cookie `HttpOnly; Secure; SameSite=Strict`, id
  aleatorio forte, rotaciona no login, expira e invalida no logout.
- **JWT**: assine (HS256/RS256/ES256), valide `exp`/`nbf`/`iss`/`aud`,
  rejeite `alg: none`, vida curta (~15 min) + refresh token. Para logout /
  revogacao, mantenha denylist por `jti` + `iss` em store central (JWT e
  stateless: sem denylist nao ha "logout" real). Considere binding do token
  (fingerprint) contra roubo.
- Rate limit e lockout progressivo em login, reset e MFA.
- Reset de senha por token de uso unico, curto e aleatorio; nunca envie a
  senha por e-mail.

---

## 6. Padroes de Cryptography (A02)

> Nao invente. Use primitivas modernas, IV/nonce unico, e RNG seguro.

### 6.1 Aleatoriedade segura

Para qualquer valor de seguranca (token, salt, nonce, id de sessao) use RNG
criptografico, nunca `random`:

```python
import secrets
token = secrets.token_urlsafe(32)     # 256 bits, url-safe
```

### 6.2 Cifra simetrica autenticada (AES-GCM)

Use AEAD (AES-256-GCM ou ChaCha20-Poly1305): garante confidencialidade +
integridade. **Nonce de 12 bytes, unico por operacao** com a mesma chave
(reuso de nonce quebra o GCM por completo).

```python
import os
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

def encrypt(key: bytes, plaintext: bytes, aad: bytes = b"") -> bytes:
    nonce = os.urandom(12)            # unico por operacao - critico
    ct = AESGCM(key).encrypt(nonce, plaintext, aad)
    return nonce + ct                 # guarda nonce junto do ciphertext

def decrypt(key: bytes, blob: bytes, aad: bytes = b"") -> bytes:
    return AESGCM(key).decrypt(blob[:12], blob[12:], aad)
```

### 6.3 Gestao de chaves

- Chave **nunca** no codigo/repo: secret manager ou KMS (idealmente HSM).
- Rotacao de chave prevista desde o design; versione a chave junto do dado.
- Separe chave de cifra da de assinatura.
- TLS 1.2+ (preferir 1.3) em transito, com validacao de certificado e
  **hostname verification** ligada (nunca `verify=False`).

---

## 7. Seguranca operacional (A05, A06, A09)

- **Config**: sem default inseguro; `DEBUG=False` em prod; headers de
  seguranca (HSTS, `X-Content-Type-Options: nosniff`, CSP, sem
  `Server`/versao). CORS restrito por origem, nunca `*` com credenciais.
- **Componentes**: fixe versoes; rode `pip-audit`/`safety`/SCA no CI; atualize
  dependencias com CVE conhecido; remova pacote nao usado.
- **Logging**: registre eventos de seguranca (login ok/falha, negacao de
  acesso, mudanca de permissao) com correlacao. **Nunca** logue senha,
  token, PII crua, `Authorization` header ou body sensivel. Mensagem de erro
  ao usuario e generica; stacktrace so no log interno.
- **Docker/infra**: `env_file:` para secret (nunca `environment:` inline);
  container non-root; imagem base minima e patchada.

---

## 8. Anti-padroes (rejeitar em review)

- Concatenar input em SQL / shell / HTML / path. (A03)
- Blocklist ou "sanitizar e continuar" no lugar de validar-e-rejeitar. (A03)
- `shell=True` com dado do usuario; `eval`/`exec`/`pickle.loads` em input externo.
- Confiar em validacao so no front / esconder botao como "autorizacao". (A01)
- Usar ID do request para decidir permissao sem checar ownership (IDOR/BOLA). (A01)
- Hash de senha com SHA/MD5 puro, sem salt, ou hash rapido. (A02)
- Mesma mensagem/tempo NAO garantidos no login -> enumeracao de usuario. (A07)
- `random` (nao-cripto) para token/salt/nonce. (A02)
- Reuso de nonce/IV em AES-GCM; IV fixo/previsivel. (A02)
- Cripto caseira ou algoritmo obsoleto (DES, RC4, ECB, SHA-1 p/ assinatura).
- `alg: none` aceito, `exp`/`aud`/`iss` do JWT nao verificados.
- Segredo hardcoded, commitado, ou em log/erro. (A05)
- `verify=False` em TLS / desabilitar validacao de certificado. (A02)
- `CORS *` com credenciais; `DEBUG=True` em producao. (A05)
- Dependencia com CVE conhecido sem plano de atualizacao. (A06)

---

## 9. Testes de seguranca

Toda feature sensivel entrega testes que provam a barreira, incluindo o
**caminho negativo** (o ataque falha):

- **Input**: payload malicioso (SQLi `' OR 1=1--`, XSS `<script>`, path
  `../../etc/passwd`, campo gigante) => rejeitado com 4xx, sem 500 e sem
  vazar stacktrace.
- **Authz**: usuario A NAO acessa recurso de B (IDOR); usuario sem role =>
  403; sem token => 401.
- **Authn**: senha errada e usuario inexistente dao MESMA resposta; hash
  verifica e re-hash dispara quando parametros mudam; lockout apos N falhas.
- **Cripto**: `encrypt` seguido de `decrypt` recupera o plaintext; nonce
  difere entre duas chamadas; ciphertext adulterado falha a autenticacao (tag).
- **Segredo**: teste/scanner de CI (`gitleaks`/`trufflehog`, `pip-audit`)
  passa sem achado; nenhum segredo em fixture ou log.

```python
def test_idor_blocked(client, user_b_token, doc_de_a):
    resp = client.get(f"/documents/{doc_de_a.id}",
                      headers={"Authorization": user_b_token})
    assert resp.status_code == 403      # B nao le doc de A

def test_encrypt_uses_unique_nonce():
    a, b = encrypt(KEY, b"x"), encrypt(KEY, b"x")
    assert a[:12] != b[:12]             # nonce nunca se repete
```

---

## 10. Checklist final (gate de seguranca)

Marque tudo antes de considerar a feature pronta.

**Input / Injection (A03, A10)**

- [ ] Todo input externo validado server-side (schema, allowlist, length).
- [ ] SQL 100% parametrizado / via ORM; identificador dinamico por allowlist.
- [ ] Sem `shell=True`/`eval`/`exec`/`pickle` sobre input; paths confinados.
- [ ] Output com encoding por contexto; auto-escape do template ligado.
- [ ] URL/host de saida validado contra allowlist; ranges internos bloqueados.

**Access Control (A01)**

- [ ] Deny by default; permissao checada por objeto (sem IDOR/BOLA).
- [ ] Role/claim vem de sessao/token verificado, nunca do request.

**Authn (A07) / Integridade (A08)**

- [ ] Senha com Argon2id/scrypt/bcrypt/PBKDF2 + salt; sem hash rapido.
- [ ] Login sem enumeracao (mesma msg e tempo); rate limit + lockout.
- [ ] Sessao/JWT com flags corretas, expiracao, revogacao e claims validados.

**Cripto / Segredo (A02, A05)**

- [ ] RNG cripto (`secrets`) para token/salt/nonce.
- [ ] AEAD com nonce unico por operacao; TLS com cert validado.
- [ ] Chaves em KMS/secret manager, com rotacao prevista.
- [ ] Zero segredo hardcoded/commitado/logado; `env_file` no Docker.

**Operacional (A05, A06, A09)**

- [ ] `DEBUG=False`, headers de seguranca, CORS restrito.
- [ ] SCA/`pip-audit` no CI verde; sem dependencia com CVE aberto.
- [ ] Eventos de seguranca logados; sem PII/segredo em log; erro generico.

**Testes**

- [ ] Caminho negativo coberto (o ataque falha) para input, authz, authn e cripto.
