---
name: guideline-react
stack: react
tipo: guideline
based_on: Context7 (react.dev official docs) + consolidated frontend engineering
---

# Guideline tecnico: React

## Visao geral / Quando aplicar

How-to tecnico para escrever e validar codigo React do jeito idiomatico. Consumido por
implement-feature (para produzir codigo) e por evaluate (para validar diffs). Foco desta
guideline: hooks, componentes, estado, performance de render e acessibilidade.

Aplicar quando a tarefa toca UI React funcional (function components + hooks). NAO cobre
class components legados (so migrar, nunca criar novos). NAO decide roteamento/data-fetching
de framework meta (Next/Remix) - isso vive em guideline propria; aqui vale a camada React pura.

Assumir React 18+ (concurrent-safe, StrictMode duplo-invoke em dev). Recursos marcados
"experimental" (ex.: useEffectEvent) so entram sob flag explicita do projeto.

Regra de ouro: a especificacao/contrato descreve O QUE a UI faz e quais estados existem;
esta guideline descreve COMO codar. Codigo real de aplicacao vive aqui, nunca na spec.

## Convencoes

- Componentes: `PascalCase`, um componente por arquivo, arquivo com o nome do componente.
- Hooks: sempre prefixo `use`, `camelCase` (`useOnlineStatus`). Custom hook = funcao que
  chama outros hooks; se nao chama hook nenhum, e helper puro, nao hook.
- Props: tipadas explicitamente (TypeScript interface/type). Sem `any`. Sem `React.SDD`
  (obscurece children e generics); tipar props direto no parametro.
- Um componente = uma responsabilidade de UI. Logica reusavel sai para custom hook.
- Handlers: `handleX` no componente, prop `onX` na interface (`onSubmit`, `onSelect`).
- Sem logica de negocio dentro do JSX; calcular antes do `return`.
- Estado minimo: guardar so o irredutivel. Tudo que deriva de props/estado calcula no render
  (ver Padroes: estado derivado). Nunca duplicar em estado o que ja da pra derivar.
- Chaves de lista (`key`): id estavel do dado. NUNCA o indice do array em listas que reordenam,
  filtram ou inserem no meio.
- Efeitos sao ultimo recurso: se da pra fazer no render ou num event handler, nao use Effect.
- Acessibilidade e requisito, nao enfeite: HTML semantico primeiro, ARIA so quando o semantico
  nao alcanca.

## Padroes

### 1. Rules of Hooks (inegociavel)

Hooks so no topo do corpo do componente/hook, sempre na mesma ordem. Nunca dentro de
condicao, loop, callback ou apos um early return.

```tsx
// Bom: ordem fixa, condicao DENTRO do hook
function Profile({ userId }: { userId: string | null }) {
  const [name, setName] = useState("");
  useEffect(() => {
    if (userId == null) return; // condicao dentro, nao em volta do hook
    fetchName(userId).then(setName);
  }, [userId]);
  return <h1>{name}</h1>;
}
```

```tsx
// Anti: hook apos early return -> quebra a ordem entre renders
function Profile({ userId }) {
  if (userId == null) return null; // ERRADO: retorno antes dos hooks
  const [name, setName] = useState("");
}
```

### 2. Custom hooks: extrair logica, nao UI

Extraia para custom hook quando a mesma logica com estado/efeito se repete. O hook retorna
dados/handlers; nunca JSX.

```tsx
function useOnlineStatus(): boolean {
  const [isOnline, setIsOnline] = useState(() => navigator.onLine);
  useEffect(() => {
    const on = () => setIsOnline(true);
    const off = () => setIsOnline(false);
    window.addEventListener("online", on);
    window.addEventListener("offline", off);
    return () => {
      window.removeEventListener("online", on);
      window.removeEventListener("offline", off);
    };
  }, []);
  return isOnline;
}

function SaveButton() {
  const isOnline = useOnlineStatus();
  return (
    <button disabled={!isOnline}>
      {isOnline ? "Salvar" : "Reconectando..."}
    </button>
  );
}
```

### 3. useEffect: dependencias completas + cleanup

Toda dependencia lida dentro do effect entra no array. Todo recurso aberto (listener, timer,
subscription, fetch) e fechado no cleanup. Capture `ref.current` numa variavel local no inicio
do effect, pois pode mudar ate o cleanup rodar.

```tsx
useEffect(() => {
  const node = ref.current; // captura estavel para o cleanup
  const id = setInterval(tick, delay);
  return () => {
    clearInterval(id);
    node?.releaseSomething();
  };
}, [delay]); // toda dep lida entra aqui
```

Data fetching com effect precisa guardar contra respostas fora de ordem (race):

```tsx
useEffect(() => {
  let active = true;
  fetchResults(query).then((data) => {
    if (active) setResults(data); // ignora resposta obsoleta
  });
  return () => {
    active = false;
  };
}, [query]);
```

### 4. Estado derivado: calcular no render (nao em Effect)

Se um valor pode ser calculado a partir de props/estado existentes, calcule no render. Nunca
sincronize via Effect + setState (causa render extra e bugs de sincronismo).

```tsx
// Bom: derivar no render; useMemo so se o calculo for caro
const visibleTodos = useMemo(() => filterTodos(todos, filter), [todos, filter]);
```

```tsx
// Anti: estado redundante + Effect que so espelha dados
const [visibleTodos, setVisibleTodos] = useState([]);
useEffect(() => {
  setVisibleTodos(filterTodos(todos, filter)); // ERRADO
}, [todos, filter]);
```

### 5. useState vs useReducer

`useState` para poucos estados independentes. `useReducer` quando varias atualizacoes andam
juntas, quando a proxima depende da anterior por regras, ou quando a logica de transicao merece
ser testada isolada. Sempre use a forma funcional em updates que dependem do valor atual.

```tsx
setCount((c) => c + 1); // forma funcional: seguro sob batching/concorrencia

const [state, dispatch] = useReducer(tasksReducer, initialTasks);
dispatch({ type: "added", id, text }); // reducer puro e testavel a parte
```

Reducer e funcao pura: sem fetch, sem mutacao do estado recebido, sempre retorna novo objeto.

### 6. Estado: imutabilidade e "lift state up"

Nunca mutar estado; criar novo valor (spread) e chamar o setter. Estado compartilhado por
irmaos sobe para o pai comum mais proximo; passa por props para baixo.

```tsx
setUser((u) => ({ ...u, name: next })); // objeto novo
setItems((list) => list.map((i) => (i.id === id ? { ...i, done: true } : i))); // sem mutar
```

### 7. Performance de render

Ordem de ataque: (1) medir com React Profiler; (2) remover trabalho desnecessario / estado
redundante; (3) so entao memoizar. Otimizacao sem medida vira ruido.

- `memo(Component)`: pula re-render quando as props sao referencialmente iguais. So ajuda se o
  pai re-renderiza com frequencia E as props costumam ser estaveis.
- `useMemo(fn, deps)`: memoiza valor caro OU estabiliza referencia de objeto/array passado a
  filho memoizado.
- `useCallback(fn, deps)`: estabiliza referencia de funcao passada a filho memoizado.

```tsx
const Profile = memo(function Profile({ person }: { person: Person }) {
  /* ... */
});

function Page() {
  const [name, setName] = useState("Taylor");
  const person = useMemo(() => ({ name }), [name]); // referencia estavel p/ o memo
  const onSave = useCallback((d: Draft) => post(name, d), [name]);
  return <Profile person={person} onSave={onSave} />;
}
```

Outras alavancas: `key` para resetar estado de subarvore ao trocar de contexto; nao criar
componentes dentro de outro componente (recria a arvore a cada render); dividir estado que muda
rapido em componente-folha para nao re-renderizar o pai inteiro.

### 8. Acessibilidade (a11y)

- Semantica primeiro: `<button>` para acao, `<a href>` para navegacao, `<nav>/<main>/<header>`
  para regioes, `<ul>/<li>` para listas. `<div onClick>` nao e botao.
- Todo input tem `<label htmlFor>` associado (ou `aria-label` quando nao ha label visivel).
- Foco: ordem de tab logica; foco visivel nunca removido sem substituto; ao abrir modal, mover
  foco para dentro e devolver ao fechar (focus trap).
- ARIA so complementa: `aria-live` para regioes que atualizam sozinhas, `aria-expanded`/
  `aria-controls` em disclosure, `role` so quando o semantico nao existe.
- Imagem com `alt` (vazio `alt=""` se decorativa). Cor nunca e o unico canal de informacao.

```tsx
<label htmlFor="email">E-mail</label>
<input id="email" type="email" aria-describedby="email-hint" />
<p id="email-hint">Usamos para enviar o recibo.</p>

<button aria-expanded={open} aria-controls="menu" onClick={() => setOpen((o) => !o)}>
  Menu
</button>
```

## Anti-padroes

- Hook dentro de if/loop/callback ou apos early return.
- Effect que so copia props/estado para estado (estado redundante) - derive no render.
- Effect sem cleanup abrindo listener/timer/subscription - vaza.
- Effect sem guarda de race em fetch encadeado - aplica resposta obsoleta.
- Array de deps incompleto ou "silenciado" com eslint-disable para esconder bug.
- `index` como `key` em lista que reordena/filtra/insere - estado gruda no lugar errado.
- Mutar estado (`state.push(...)`, `state.x = y`) e chamar setter - React nao re-renderiza.
- `memo/useMemo/useCallback` espalhado sem medir - complexidade sem ganho.
- Componente definido dentro de outro componente - remonta a subarvore a cada render.
- Logica de negocio/fetch dentro do JSX ou dentro do reducer.
- `<div>`/`<span>` clicavel sem role/teclado no lugar de `<button>`.
- Ler/escrever DOM direto (`document.querySelector`) em vez de ref/estado.
- `dangerouslySetInnerHTML` com conteudo nao sanitizado (ver Seguranca).

## Testes

- Ferramenta: React Testing Library + Jest/Vitest. Testar comportamento pelo ponto de vista do
  usuario, nao detalhe de implementacao.
- Selecionar por role/label acessivel (`getByRole`, `getByLabelText`), nao por `data-testid`
  salvo ultimo caso. Isso valida a11y de graca.
- Interagir com `@testing-library/user-event` (nao `fireEvent` cru): simula teclado/foco reais.
- `await findBy*` para conteudo assincrono; nunca dar `sleep` fixo.
- Custom hooks: testar via componente hospedeiro ou `renderHook`, verificando o valor retornado
  e as transicoes - nunca "espiar" o estado interno.
- Reducer puro: testar como funcao ((state, action) -> state), casos de borda inclusos.
- Cobrir caminho de erro/vazio/carregando, nao so o feliz. Meta de cobertura alta (90%+).

```tsx
test("desabilita salvar quando offline", async () => {
  render(<SaveButton />);
  const btn = screen.getByRole("button");
  await userEvent.click(btn);
  expect(btn).toBeEnabled();
});
```

## Seguranca

- XSS: React escapa por padrao. `dangerouslySetInnerHTML` so com HTML sanitizado (ex.: DOMPurify).
  Nunca interpolar entrada do usuario em HTML cru.
- URLs: nao passar entrada do usuario direto para `href`/`src` sem validar esquema
  (`javascript:` e vetor de XSS). Permitir so `http/https/mailto`.
- Segredos nunca no bundle: nada de API key/token no codigo do cliente. Tudo que vai pro browser
  e publico. Chamar backend proprio; segredo fica no servidor via variavel de ambiente.
- `target="_blank"` acompanha `rel="noopener noreferrer"`.
- Nao logar dados sensiveis (token, PII) no console em producao.
- Dependencias: revisar libs de terceiros que injetam DOM; preferir manutencao ativa.
- Estado de auth no cliente e conveniencia de UI, nunca fronteira de seguranca - autorizacao
  real e sempre no backend.

## Checklist

- [ ] Hooks so no topo, ordem fixa, nenhum condicional/apos-return.
- [ ] Custom hook para logica reusavel; retorna dados/handlers, nunca JSX.
- [ ] Estado minimo; valores derivados calculados no render (useMemo so se caro).
- [ ] Effects com deps completas e cleanup; fetch com guarda de race.
- [ ] `useReducer` quando transicoes sao complexas; reducer puro e testavel.
- [ ] Updates com forma funcional; estado tratado como imutavel.
- [ ] `key` = id estavel; nunca indice em lista mutavel.
- [ ] Performance medida antes de memoizar; memo/useMemo/useCallback justificados.
- [ ] HTML semantico; labels associados; foco gerenciado; ARIA so onde preciso.
- [ ] Sem segredo no bundle; `dangerouslySetInnerHTML` sanitizado; `rel` em `_blank`.
- [ ] Testes por role/label, user-event, caminhos de erro/vazio cobertos.
- [ ] Um componente por arquivo; sem componente definido dentro de componente.
