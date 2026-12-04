// Análise das buscas do Search Console para a aba Buscas: faixas de posição, temas,
// oportunidades perto do topo, buscas que aparecem sem clique e o que mudou.
// Funções puras. Teste: node --experimental-strip-types "app/(app)/presenca/_lib/buscas.test.mts"

export type Busca = { termo: string; cliques: number; impressoes: number; ctr: number; posicao: number };

/** Taxa média de clique por posição no Google (estimativa de mercado, em %). Da 11ª em diante, ~1%. */
const TAXA_POR_POSICAO = [27.6, 15.8, 11.0, 8.4, 6.3, 4.9, 3.9, 3.3, 2.7, 2.4];
export function taxaEsperada(posicao: number): number {
  const p = Math.max(1, Math.round(posicao));
  return p <= 10 ? TAXA_POR_POSICAO[p - 1] : p <= 20 ? 1 : 0.3;
}

export const FAIXAS = [
  { id: "topo", rotulo: "1º ao 3º lugar", ate: 3 },
  { id: "pagina1", rotulo: "4º ao 10º (resto da 1ª página)", ate: 10 },
  { id: "pagina2", rotulo: "11º ao 20º (2ª página)", ate: 20 },
  { id: "longe", rotulo: "21º para baixo", ate: Infinity },
] as const;

export function porFaixa(buscas: Busca[]) {
  return FAIXAS.map((f, i) => {
    const de = i === 0 ? 0 : FAIXAS[i - 1].ate;
    const lista = buscas.filter((b) => b.posicao > de && b.posicao <= f.ate);
    const impressoes = lista.reduce((s, b) => s + b.impressoes, 0);
    const cliques = lista.reduce((s, b) => s + b.cliques, 0);
    return { ...f, buscas: lista.length, impressoes, cliques };
  });
}

/* Temas da advocacia trabalhista, na ordem em que são testados (o primeiro que bate vence).
   Só valem para conta jurídica; os outros clientes agrupam pelos serviços do próprio Perfil. */
const TEMAS_JURIDICOS: { tema: string; padrao: RegExp }[] = [
  { tema: "Gestante e maternidade", padrao: /gestant|gr[aá]vid|gravidez|maternidade|aborto|amament|pr[eé].?natal|beb[eê]/i },
  { tema: "13º salário", padrao: /\b13\b|13[ºo°]|d[eé]cimo/i },
  { tema: "Demissão e rescisão", padrao: /demiss|demit|rescis|justa causa|aviso pr[eé]vio|artigo 500|art\.? ?500|multa (de )?40|seguro.desemprego/i },
  { tema: "Jornada e hora extra", padrao: /hora.? extra|jornada|banco de horas|escala|6x1|5x2|12x36|ponto|carga hor[aá]ria|folga|feriado/i },
  { tema: "Saúde, atestado e insalubridade", padrao: /insalubr|periculos|atestado|doen[cç]a|burnout|acidente|afastamento|cat\b/i },
  { tema: "FGTS, INSS e benefícios", padrao: /fgts|inss|aux[ií]lio|aposentad|bpc|loas|benef[ií]cio|sal[aá]rio.maternidade/i },
  { tema: "Família e pensão", padrao: /pens[aã]o|guarda|div[oó]rcio|alimentos|uni[aã]o est[aá]vel|heran[cç]a|invent[aá]rio/i },
  { tema: "Funções e deveres no trabalho", padrao: /limpe|banheiro|fun[cç][aã]o|recepcionista|atendente|desvio|uniforme|desconto/i },
  { tema: "Procura por advogado", padrao: /advogad|advocacia|escrit[oó]rio|jur[ií]dic/i },
];

/* Cidades da Grande Vitória: quem está numa delas conta buscas de qualquer uma como da região. */
const GRANDE_VITORIA = ["vitória", "vila velha", "serra", "cariacica", "guarapari", "viana", "fundão"];
const PALAVRAS_VAZIAS = new Set(["para", "com", "dos", "das", "de", "da", "do", "em", "e", "a", "o", "estetica", "estética", "advocacia", "advogada", "advogado", "studio", "estúdio", "clinica", "clínica"]);

const semAcento = (t: string) => t.normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase();
const escapar = (t: string) => t.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
/** Palavras que identificam um texto (sem acento, 4+ letras, sem as genéricas), como raiz de até 6 letras. */
function raizes(texto: string): string[] {
  return [...new Set(semAcento(texto).split(/[^a-z0-9]+/).filter((p) => p.length >= 4 && !PALAVRAS_VAZIAS.has(p)).map((p) => p.slice(0, 6)))];
}
const padraoDe = (partes: string[]) => (partes.length ? new RegExp(partes.map(escapar).join("|"), "i") : null);

export type ClienteBuscas = { nome: string; juridico: boolean };
export type PerfilBuscas = { titulo?: string; cidade?: string; servicos?: { nome: string }[] } | null;
export type Classificador = { temaDa: (termo: string) => string; ehLocal: (termo: string) => boolean; regiao: string };

/** Temas e região das buscas de UM cliente, tirados da conta e do Perfil dele: nada de outro cliente. */
export function classificador(cliente: ClienteBuscas | null, perfil: PerfilBuscas): Classificador {
  const nome = padraoDe(raizes(`${cliente?.nome ?? ""} ${(perfil?.titulo ?? "").split("|")[0]}`));
  const temas: { tema: string; padrao: RegExp }[] = [];
  if (nome) temas.push({ tema: "Busca pelo nome", padrao: nome });
  if (cliente?.juridico) temas.push(...TEMAS_JURIDICOS);
  else {
    for (const s of perfil?.servicos ?? []) {
      const p = padraoDe(raizes(s.nome));
      if (p) temas.push({ tema: s.nome, padrao: p });
    }
  }
  const cidade = (perfil?.cidade ?? "").trim();
  const naGrandeVitoria = GRANDE_VITORIA.includes(cidade.toLowerCase());
  const lugares = naGrandeVitoria ? [...GRANDE_VITORIA, "espírito santo", "grande vit"] : cidade ? [cidade] : [];
  const alternativas = lugares.map((l) => escapar(semAcento(l))).join("|");
  const local = lugares.length ? new RegExp(String.raw`\b(${alternativas})\b` + (naGrandeVitoria ? String.raw`|\bes\b` : ""), "i") : null;
  return {
    temaDa: (termo) => temas.find((t) => t.padrao.test(semAcento(termo)))?.tema ?? "Outros assuntos",
    ehLocal: (termo) => !!local && local.test(semAcento(termo)),
    regiao: naGrandeVitoria ? "Vitória, Vila Velha, Serra, ES" : cidade,
  };
}

export function porTema(buscas: Busca[], temaDa: (termo: string) => string) {
  const mapa = new Map<string, { tema: string; buscas: number; impressoes: number; cliques: number; somaPos: number }>();
  for (const b of buscas) {
    const tema = temaDa(b.termo);
    const t = mapa.get(tema) ?? { tema, buscas: 0, impressoes: 0, cliques: 0, somaPos: 0 };
    t.buscas += 1;
    t.impressoes += b.impressoes;
    t.cliques += b.cliques;
    t.somaPos += b.posicao * b.impressoes;
    mapa.set(tema, t);
  }
  return [...mapa.values()]
    .map((t) => ({ tema: t.tema, buscas: t.buscas, impressoes: t.impressoes, cliques: t.cliques, posicao: t.impressoes ? t.somaPos / t.impressoes : 0 }))
    .sort((a, b) => b.impressoes - a.impressoes);
}

/** Buscas da 4ª à 20ª posição, ordenadas pelos cliques a mais que dariam no 3º lugar (estimativa por mês). */
export function oportunidades(buscas: Busca[], limite = 10) {
  return buscas
    .filter((b) => b.posicao > 3 && b.posicao <= 20 && b.impressoes >= 5)
    .map((b) => {
      const porMes = b.impressoes * (30 / 28);
      const ganho = Math.max(0, Math.round((porMes * (taxaEsperada(3) - Math.max(b.ctr, 0))) / 100));
      return { ...b, ganho };
    })
    .filter((b) => b.ganho > 0)
    .sort((a, b) => b.ganho - a.ganho)
    .slice(0, limite);
}

/** Aparecem na 1ª página e ninguém clica: o título ou a descrição da página não convencem. */
export function semClique(buscas: Busca[], limite = 8) {
  return buscas
    .filter((b) => b.posicao <= 10 && b.cliques === 0 && b.impressoes >= 10)
    .sort((a, b) => b.impressoes - a.impressoes)
    .slice(0, limite);
}

/** Compara com os 28 dias anteriores: o que subiu de posição, o que caiu e o que é novo. */
export function mudancas(atuais: Busca[], anteriores: Busca[], limite = 6) {
  const antes = new Map(anteriores.map((b) => [b.termo, b]));
  const subiram: (Busca & { antes: number })[] = [];
  const cairam: (Busca & { antes: number })[] = [];
  const novas: Busca[] = [];
  for (const b of atuais) {
    const a = antes.get(b.termo);
    if (!a) {
      if (b.impressoes >= 5) novas.push(b);
      continue;
    }
    if (a.posicao - b.posicao >= 3) subiram.push({ ...b, antes: a.posicao });
    else if (b.posicao - a.posicao >= 3) cairam.push({ ...b, antes: a.posicao });
  }
  const porAparicao = (x: Busca, y: Busca) => y.impressoes - x.impressoes;
  return {
    subiram: subiram.sort(porAparicao).slice(0, limite),
    cairam: cairam.sort(porAparicao).slice(0, limite),
    novas: novas.sort(porAparicao).slice(0, limite),
    totalNovas: novas.length,
  };
}

/** Posição média ponderada pelas aparições. */
export function posicaoMedia(buscas: Busca[]): number {
  const imp = buscas.reduce((s, b) => s + b.impressoes, 0);
  return imp ? buscas.reduce((s, b) => s + b.posicao * b.impressoes, 0) / imp : 0;
}
