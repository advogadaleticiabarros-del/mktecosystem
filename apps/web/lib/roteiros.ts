/** Roteiros: roteiro e copy de cada Reels do editorial (pedido da Jessica, 22/12/2026). */

export type Cena = { tempo: string; tela: string; fala: string };
export type Serie = "mito-ou-lei" | "flagrante" | "domingo-com-a-dra" | "outro";
export type Status = "rascunho" | "aprovado" | "produzido" | "publicado";

export type Roteiro = {
  codigo: string;
  status: Status;
  data: string; // AAAA-MM-DD
  hora: string;
  serie: Serie;
  titulo: string;
  veredito: "mito" | "lei" | "";
  capa: string;
  gancho: string;
  cenas: Cena[];
  fechamento: string;
  legenda: string;
  primeiro_comentario: string;
  base_legal: string;
  quem_grava: "dra" | "motor";
  duracao: string;
  observacoes: string;
};

export const SERIE: Record<Serie, string> = {
  "mito-ou-lei": "Mito ou Lei",
  flagrante: "Flagrante",
  "domingo-com-a-dra": "Domingo com a Dra.",
  outro: "Outro",
};

export const STATUS: { id: Status; rotulo: string }[] = [
  { id: "rascunho", rotulo: "Rascunho" },
  { id: "aprovado", rotulo: "Aprovado" },
  { id: "produzido", rotulo: "Produzido" },
  { id: "publicado", rotulo: "Publicado" },
];

const DIAS = ["dom", "seg", "ter", "qua", "qui", "sex", "sáb"];

/** Data do banco (AAAA-MM-DD) como data local, sem o fuso deslocar o dia. */
function local(data: string): Date {
  const [a, m, d] = data.split("-").map(Number);
  return new Date(a, m - 1, d);
}

const ddmm = (d: Date) => `${String(d.getDate()).padStart(2, "0")}/${String(d.getMonth() + 1).padStart(2, "0")}`;

export function dataCurta(data: string): string {
  const d = local(data);
  return `${DIAS[d.getDay()]} ${ddmm(d)}`;
}

/** Agrupa por semana (de segunda a domingo), na ordem em que os roteiros chegam. */
export function porSemana(itens: Roteiro[]): { rotulo: string; itens: Roteiro[] }[] {
  const grupos: { rotulo: string; itens: Roteiro[] }[] = [];
  for (const item of itens) {
    const d = local(item.data);
    d.setDate(d.getDate() - ((d.getDay() + 6) % 7));
    const fim = new Date(d);
    fim.setDate(d.getDate() + 6);
    const rotulo = `Semana de ${ddmm(d)} a ${ddmm(fim)}`;
    const ultimo = grupos.at(-1);
    if (ultimo?.rotulo === rotulo) ultimo.itens.push(item);
    else grupos.push({ rotulo, itens: [item] });
  }
  return grupos;
}

/** A copy pronta para colar no Instagram: legenda e, separado, o primeiro comentário. */
export function textoDaCopy(r: Roteiro): string {
  return r.primeiro_comentario ? `${r.legenda}\n\nPRIMEIRO COMENTÁRIO:\n${r.primeiro_comentario}` : r.legenda;
}

/** O roteiro inteiro em texto, para mandar à Dra. (gravar) ou à edição. */
export function textoDoRoteiro(r: Roteiro): string {
  const cenas = r.cenas.map((c) =>
    [`[${c.tempo}]`, c.tela ? `Tela: ${c.tela}` : "", c.fala ? `${c.tela ? "\n" : ""}Fala: ${c.fala}` : ""]
      .filter(Boolean)
      .join(" ")
      .replace(" \n", "\n"),
  );
  return [
    `${SERIE[r.serie]} · ${dataCurta(r.data)} às ${r.hora} · ${r.titulo}`,
    r.capa ? `Capa: ${r.capa}` : "",
    `Gancho: ${r.gancho}`,
    cenas.join("\n\n"),
    r.fechamento ? `Fechamento: ${r.fechamento}` : "",
  ]
    .filter(Boolean)
    .join("\n\n");
}
