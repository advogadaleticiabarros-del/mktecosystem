// Junta pautas e peças em dias de verdade para o Editorial.
// Antes cada pauta virava um "dia" (261 linhas em 45 dias, muitas sem peça); agora o dia
// é a data editorial, e só entram pautas que têm peça.
// Teste: node --experimental-strip-types "app/(editorial)/_lib/agrupar.test.mts"

export type PautaMin = { id: string; titulo: string; data_editorial: string | null };
export type PecaMin = { id: string; pauta_id: string; tipo: string; status: string; corpo: Record<string, unknown> };
export type PecaDoDia<P extends PecaMin = PecaMin> = { peca: P; pauta: PautaMin; hora: string | null };
export type Dia<P extends PecaMin = PecaMin> = { data: string; pecas: PecaDoDia<P>[] };

export function horaDaPeca(peca: PecaMin): string | null {
  const prog = peca.corpo?.programacao as { hora?: string } | undefined;
  return prog?.hora ?? null;
}

/** Agrupa por data editorial, com as peças em ordem de horário (sem horário vão para o fim). */
export function agruparPorDia<P extends PecaMin>(pautas: PautaMin[], pecas: P[]): Dia<P>[] {
  const porPauta = new Map(pautas.filter((p) => p.data_editorial).map((p) => [p.id, p]));
  const dias = new Map<string, PecaDoDia<P>[]>();
  for (const peca of pecas) {
    const pauta = porPauta.get(peca.pauta_id);
    if (!pauta?.data_editorial) continue;
    const lista = dias.get(pauta.data_editorial) ?? [];
    lista.push({ peca, pauta, hora: horaDaPeca(peca) });
    dias.set(pauta.data_editorial, lista);
  }
  return [...dias.entries()]
    .sort(([a], [b]) => a.localeCompare(b))
    .map(([data, lista]) => ({
      data,
      pecas: lista.sort((a, b) => (a.hora ?? "99").localeCompare(b.hora ?? "99")),
    }));
}

/** Tira prefixos de série do título da pauta ("Manchete:", "Mito ou Lei:", "C3 ") para caber no celular. */
export function tituloCurto(titulo: string): string {
  return titulo.replace(/^(Manchete|Reels Flagrante|Mito ou Lei|Blog|Série de Reels):\s*/i, "").replace(/^[A-Z]\d+\s/, "");
}

const SEMANA = ["domingo", "segunda", "terça", "quarta", "quinta", "sexta", "sábado"];

export function isoDe(d: Date): string {
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;
}

/** "Hoje", "Amanhã" ou "Quarta, 03/12". */
export function nomeDoDia(iso: string, hoje: Date): string {
  const [a, m, d] = iso.split("-").map(Number);
  const data = new Date(a, m - 1, d);
  const amanha = new Date(hoje.getFullYear(), hoje.getMonth(), hoje.getDate() + 1);
  if (iso === isoDe(hoje)) return "Hoje";
  if (iso === isoDe(amanha)) return "Amanhã";
  const s = SEMANA[data.getDay()];
  return `${s[0].toUpperCase()}${s.slice(1)}, ${String(d).padStart(2, "0")}/${String(m).padStart(2, "0")}`;
}

export function diaDaSemanaCurto(iso: string): string {
  const [a, m, d] = iso.split("-").map(Number);
  return SEMANA[new Date(a, m - 1, d).getDay()].slice(0, 3);
}

/** Dia que abre a tela: hoje, se tiver peça; senão o próximo com peça; senão o último. */
export function diaInicial(dias: { data: string }[], hoje: Date): string | null {
  if (!dias.length) return null;
  const h = isoDe(hoje);
  return (dias.find((d) => d.data >= h) ?? dias[dias.length - 1]).data;
}
