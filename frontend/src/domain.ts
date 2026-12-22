export const systems = ["email", "github", "chat", "nuvem"] as const;
export type System = (typeof systems)[number];
export const labels = { email: "E-mail", github: "GitHub", chat: "Chat", nuvem: "Nuvem" };
export const statusLabels = {
  aguardando_resposta: "Aguardando resposta",
  concluido: "Concluído",
  falhou: "Falhou",
};
export type Resource = { sistema: System; recurso: string; quantidade?: number };
type PendingBase = { id: string; mensagem: string };
export type Pending = PendingBase & (
  | { tipo: "dado_faltante"; campo: string }
  | { tipo: "aprovacao"; gestor: { nome: string; email: string }; acessos: Resource[] }
);
export type Answer = { texto: string } | { aprovado: boolean };
export type Order = {
  pedido_id: string;
  situacao: keyof typeof statusLabels;
  pendencia: Pending | null;
  pedido: {
    pessoa?: string | null;
    tipo?: "admissao" | "desligamento" | null;
    time?: string | null;
    cargo?: string | null;
    nivel?: string | null;
  };
  acessos: { criados: Resource[]; revogados: Resource[] };
};
export type RecordEntry = { horario: string; etapa: string; detalhe: Record<string, unknown> };
export type Account = {
  email: boolean;
  times_github: string[];
  canais: { canal: string; registros: number }[];
  papeis_nuvem: { papel: string; atribuicoes: number }[];
};
export const modes = {
  nenhum: "Sem falhas",
  indisponivel: "Indisponível (503)",
  grava_e_falha: "Grava e falha (504)",
  lento: "Resposta lenta",
};
export type Failure = { modo: keyof typeof modes; vezes?: number; ms?: number };
export type Failures = Record<System, Failure>;

export function accountResources(account: Account): Resource[] {
  const resources: Resource[] = [];
  if (account.email) resources.push({ sistema: "email", recurso: "conta" });
  account.times_github.forEach(recurso => resources.push({ sistema: "github", recurso }));
  account.canais.forEach(({canal, registros}) => resources.push({ sistema: "chat", recurso: canal, quantidade: registros }));
  account.papeis_nuvem.forEach(({papel, atribuicoes}) => resources.push({ sistema: "nuvem", recurso: papel, quantidade: atribuicoes }));
  return resources;
}

export function describe(value?: string | null) {
  if (!value) return "Não informado";
  const text = value.replaceAll("-", " ");
  return ({ junior: "Júnior", senior: "Sênior" } as Record<string, string>)[text] ?? text[0].toUpperCase() + text.slice(1);
}

export const scenarios = [
  { name: "Carla Mendes", title: "Admissão completa", text: "Admissão da Carla Mendes, engenheira de software plena no time de Risco, início em 10/03." },
  { name: "Rodrigo Salles", title: "Time a confirmar", text: "Admissão do Rodrigo Salles como analista de produto pleno, começa semana que vem." },
  { name: "Beatriz Nunes", title: "Recusa do gestor", text: "Admissão da Beatriz Nunes, engenheira de software sênior no time de Plataforma, entra dia 01/04." },
  { name: "Tiago Prado", title: "Aprovação do gestor", text: "Admissão do Tiago Prado, engenheiro de software sênior no time de Plataforma." },
  { name: "Renata Duarte", title: "Admissão com falhas", text: "Admissão da Renata Duarte, analista de produto júnior no time de Pagamentos.", fault: true },
  { name: "Marcos Vieira", title: "Desligamento", text: "Desligamento do Marcos Vieira, último dia 30/04." },
  { name: "Priscila Alencar", title: "Desligamento com falha", text: "Desligamento da Priscila Alencar.", fault: true },
];
