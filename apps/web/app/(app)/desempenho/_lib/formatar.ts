// Números e textos da tela Desempenho. Funções puras: testadas em formatar.test.mts.

export const MES = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"];

export function fmt(n: number | null | undefined, casas = 0): string {
  if (n === null || n === undefined || Number.isNaN(n)) return "—";
  return Number(n).toLocaleString("pt-BR", { minimumFractionDigits: casas, maximumFractionDigits: casas });
}

/** "2026-11-30" → "30/11". */
export const dm = (iso: string) => `${iso.slice(8, 10)}/${iso.slice(5, 7)}`;
/** "2026-11-30" → "30/11/2026". */
export const dmy = (iso: string) => `${iso.slice(8, 10)}/${iso.slice(5, 7)}/${iso.slice(0, 4)}`;

/** Variação em % de `atual` sobre `anterior`; null quando não há base para comparar. */
export function variacao(atual: number, anterior: number | null | undefined): number | null {
  if (anterior === null || anterior === undefined || anterior === 0) return null;
  return Math.round(((atual - anterior) / anterior) * 100);
}

/** Média dos últimos `janela` pontos em cada posição (início com menos pontos). */
export function mediaMovel(valores: number[], janela = 7): number[] {
  return valores.map((_, i) => {
    const trecho = valores.slice(Math.max(0, i - janela + 1), i + 1);
    return trecho.reduce((s, v) => s + v, 0) / trecho.length;
  });
}

/** Meses inteiros entre duas datas ISO (arredondado). */
export function mesesEntre(isoAntes: string, isoDepois: string): number {
  return Math.round((Date.parse(isoDepois.slice(0, 10)) - Date.parse(isoAntes.slice(0, 10))) / (30.4 * 864e5));
}

/** Comparação escrita, para frases: "mais que o dobro dos 247 de antes". */
export function comparacao(atual: number, anterior: number | null | undefined, depois = "de antes"): string {
  if (!anterior) return "";
  const r = atual / anterior;
  if (r >= 3.5) return `cerca de ${fmt(Math.round(r))} vezes os ${fmt(anterior)} ${depois}`;
  if (r >= 2.8) return `quase o triplo dos ${fmt(anterior)} ${depois}`;
  if (r >= 2) return `mais que o dobro dos ${fmt(anterior)} ${depois}`;
  if (r >= 1.05) return `${fmt(Math.round((r - 1) * 100))}% a mais que os ${fmt(anterior)} ${depois}`;
  if (r > 0.95) return `no mesmo nível dos ${fmt(anterior)} ${depois}`;
  return `${fmt(Math.round((1 - r) * 100))}% a menos que os ${fmt(anterior)} ${depois}`;
}

/** Teto da escala que não deixa um valor fora da curva achatar o resto: 1,4 × o percentil 90 dos valores > 0. */
export function tetoDaEscala(valores: number[]): number | null {
  const v = valores.filter((x) => x > 0).sort((a, b) => a - b);
  if (v.length < 5) return null;
  const teto = Math.round(v[Math.floor(v.length * 0.9)] * 1.4);
  return teto < v[v.length - 1] ? teto : null;
}

const ORIGENS: Record<string, string> = {
  "google / organic": "Google, busca", "(direct) / (none)": "Direto (digitou o endereço)", "bing / organic": "Bing, busca",
  "br.search.yahoo.com / referral": "Yahoo, busca", "ig / social": "Instagram", "instagram / bio": "Instagram, link da bio",
  "m.facebook.com / referral": "Facebook", "duckduckgo / organic": "DuckDuckGo, busca", "chatgpt.com / referral": "ChatGPT",
  "linkedin / social": "LinkedIn", "lnkd.in / referral": "LinkedIn",
};
export const nomeOrigem = (o: string) => ORIGENS[o] ?? o;

/** Caminho de página do site em nome legível: "/blog/13-salario-gestante.html" → "13 salario gestante". */
export function nomePagina(caminho: string): string {
  const c = caminho.replace(/^https?:\/\/[^/]+/, "").replace(/index\.html$/, "").replace(/\/$/, "") || "/";
  if (c === "/") return "Página inicial";
  if (c === "/sobre") return "Sobre";
  const nome = c.replace(/^\/(blog|areas|lp)\//, "").replace(/\.html$/, "").replace(/-/g, " ");
  if (c.startsWith("/lp/")) return `Página de campanha: ${nome}`;
  if (c.startsWith("/areas/")) return `Área: ${nome}`;
  return nome.replace(/^\//, "");
}
