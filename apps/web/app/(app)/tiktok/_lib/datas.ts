// Datas da tela TikTok. Funções puras: recebem "hoje" para poderem ser testadas.
// Teste: node --experimental-strip-types "app/(app)/tiktok/_lib/datas.test.mts"

const SEMANA = ["dom", "seg", "ter", "qua", "qui", "sex", "sáb"];

/** "2026-12-01" ou "2026-12-01T15:00:00Z" → data local (meia-noite) daquele dia. */
export function dataDe(iso: string): Date {
  const [a, m, d] = iso.slice(0, 10).split("-").map(Number);
  return new Date(a, m - 1, d);
}

/** Data local → "2026-12-01". */
export function isoDe(d: Date): string {
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;
}

/** "01/12" */
export function ddmm(d: Date): string {
  return `${String(d.getDate()).padStart(2, "0")}/${String(d.getMonth() + 1).padStart(2, "0")}`;
}

/** "ter, 01/12" */
export function diaCurto(iso: string): string {
  const d = dataDe(iso);
  return `${SEMANA[d.getDay()]}, ${ddmm(d)}`;
}

export function nomeDia(d: Date): string {
  return SEMANA[d.getDay()];
}

/** Dias inteiros entre o dia de `iso` e `hoje` (positivo = passado). */
export function diasDesde(iso: string, hoje: Date): number {
  const h = new Date(hoje.getFullYear(), hoje.getMonth(), hoje.getDate());
  return Math.round((h.getTime() - dataDe(iso).getTime()) / 86_400_000);
}

/** "hoje", "ontem", "há 5 dias" */
export function ha(iso: string, hoje: Date): string {
  const n = diasDesde(iso, hoje);
  if (n <= 0) return "hoje";
  if (n === 1) return "ontem";
  return `há ${n} dias`;
}

/** Domingo da semana de `d` (a grade do TikTok começa no domingo). */
export function inicioSemana(d: Date): Date {
  const x = new Date(d.getFullYear(), d.getMonth(), d.getDate());
  x.setDate(x.getDate() - x.getDay());
  return x;
}

export function somaDias(d: Date, n: number): Date {
  const x = new Date(d);
  x.setDate(x.getDate() + n);
  return x;
}

/** "29/11 a 05/12" */
export function rotuloSemana(inicio: Date): string {
  return `${ddmm(inicio)} a ${ddmm(somaDias(inicio, 6))}`;
}

/** Agrupa itens com data ISO por semana (domingo a sábado), na ordem em que chegam. */
export function porSemana<T>(itens: T[], dataDoItem: (item: T) => string): { inicio: Date; itens: T[] }[] {
  const grupos: { inicio: Date; itens: T[] }[] = [];
  for (const item of itens) {
    const inicio = inicioSemana(dataDe(dataDoItem(item)));
    let grupo = grupos.find((g) => g.inicio.getTime() === inicio.getTime());
    if (!grupo) {
      grupo = { inicio, itens: [] };
      grupos.push(grupo);
    }
    grupo.itens.push(item);
  }
  return grupos;
}

/** Nome de uma semana em relação à semana de hoje. */
export function nomeSemana(inicio: Date, hoje: Date): string {
  const diferenca = Math.round((inicio.getTime() - inicioSemana(hoje).getTime()) / (7 * 86_400_000));
  if (diferenca === 0) return "Esta semana";
  if (diferenca === 1) return "Próxima semana";
  if (diferenca === -1) return "Semana passada";
  return `Semana de ${rotuloSemana(inicio)}`;
}

/**
 * A API manda a grade com o dia da semana do Python (0 = segunda … 6 = domingo).
 * Devolve [{ dia: dia do JavaScript (0 = domingo), horario }] em ordem de domingo a sábado.
 */
export function gradeDaSemana(grade: Record<string, string>): { dia: number; horario: string }[] {
  return Object.entries(grade)
    .map(([diaPython, horario]) => ({ dia: (Number(diaPython) + 1) % 7, horario }))
    .sort((a, b) => a.dia - b.dia);
}

/** "dom 10:00, seg 18:00, …" */
export function textoGrade(grade: Record<string, string>): string {
  return gradeDaSemana(grade)
    .map((g) => `${SEMANA[g.dia]} ${g.horario}`)
    .join(", ");
}
