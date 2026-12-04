/** Páginas do cliente (LPs, páginas de serviço, de apoio): guardadas na conta de cada cliente, em
 *  `canais.paginas` da marca (`GET/PUT /marca`), nunca no código. Pedido da Jessica em 04/12/2026.
 *
 *  Formato de edição, uma página por linha:  Grupo | Título | /endereco/ | nota
 *  Linhas vazias e começadas por # são ignoradas. */

export type Pagina = { grupo: string; titulo: string; endereco: string; nota: string };
export type PaginasDoCliente = { site: string; lista: Pagina[] };

const GRUPO_PADRAO = "Outras";

export function lerLista(texto: string): Pagina[] {
  const lista: Pagina[] = [];
  for (const bruta of texto.split(/\r?\n/)) {
    const linha = bruta.trim();
    if (!linha || linha.startsWith("#")) continue;
    const partes = linha.split("|").map((p) => p.trim());
    if (partes.length === 1) {
      lista.push({ grupo: GRUPO_PADRAO, titulo: partes[0], endereco: "", nota: "" });
      continue;
    }
    const [grupo, titulo, endereco = "", ...resto] = partes;
    lista.push({ grupo: grupo || GRUPO_PADRAO, titulo: titulo || endereco, endereco, nota: resto.join(" | ") });
  }
  return lista;
}

export function escreverLista(lista: Pagina[]): string {
  return lista
    .map((p) => [p.grupo, p.titulo, p.endereco, p.nota].join(" | ").replace(/(\s\|\s)+$/, ""))
    .join("\n");
}

export function agrupar(lista: Pagina[]): { grupo: string; paginas: Pagina[] }[] {
  const grupos = new Map<string, Pagina[]>();
  for (const p of lista) {
    if (!grupos.has(p.grupo)) grupos.set(p.grupo, []);
    grupos.get(p.grupo)!.push(p);
  }
  return [...grupos].map(([grupo, paginas]) => ({ grupo, paginas }));
}

/** Endereço clicável: caminho (/natal/) junta com o site do cliente; endereço com http fica como está. */
export function enderecoCompleto(site: string, endereco: string): string | null {
  const e = endereco.trim();
  if (!e) return null;
  if (/^https?:\/\//i.test(e)) return e;
  if (/^[a-z][a-z0-9+.-]*:/i.test(e)) return null;
  let base = site.trim();
  if (!base) return null;
  if (!/^https?:\/\//i.test(base)) base = `https://${base}`;
  return `${base.replace(/\/+$/, "")}/${e.replace(/^\/+/, "")}`;
}

export function lerDaMarca(canais: Record<string, unknown> | undefined): PaginasDoCliente {
  const bruto = (canais?.paginas ?? {}) as Partial<PaginasDoCliente>;
  return {
    site: typeof bruto.site === "string" ? bruto.site : "",
    lista: Array.isArray(bruto.lista) ? (bruto.lista as Pagina[]) : [],
  };
}
