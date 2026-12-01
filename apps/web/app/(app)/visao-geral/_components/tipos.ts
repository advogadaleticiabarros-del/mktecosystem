export type Agendamento = {
  id: string;
  titulo: string;
  canal: string;
  formato?: string;
  data_agendada: string;
  horario: string;
  status: string;
};

export type Resumo = {
  instagram: { seguidores: number; alcance_7d: number } | null;
  google_business: { buscas: number; chamadas: number; pedidos_rota: number; visualizacoes: number } | null;
  conteudos_por_status: Record<string, number>;
  contatos_por_origem: Record<string, number>;
  contatos_ativos: number;
  emails_enviados: number;
  pautas_total: number;
  producao_semanal: { semana: string; pautas: number; conteudos: number }[];
  proximos_agendamentos: Agendamento[];
};

export type Conexao = { id: string; plataforma: string; nome_conta: string; status: string };
export type Dica = { titulo: string; diagnostico: string; acao: string };

const SEMANA = ["domingo", "segunda", "terça", "quarta", "quinta", "sexta", "sábado"];
const MESES = ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho", "agosto", "setembro", "outubro", "novembro", "dezembro"];

export function dataDe(iso: string): Date {
  const [a, m, d] = iso.slice(0, 10).split("-").map(Number);
  return new Date(a, m - 1, d);
}
export function isoDe(d: Date): string {
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;
}
export function ddmm(d: Date): string {
  return `${String(d.getDate()).padStart(2, "0")}/${String(d.getMonth() + 1).padStart(2, "0")}`;
}
export function diaDaSemana(d: Date): string {
  return SEMANA[d.getDay()];
}
/** "Terça, 1 de dezembro" */
export function dataPorExtenso(d: Date): string {
  const s = SEMANA[d.getDay()];
  return `${s[0].toUpperCase()}${s.slice(1)}, ${d.getDate()} de ${MESES[d.getMonth()]}`;
}
export function numero(v: number): string {
  return v.toLocaleString("pt-BR");
}
