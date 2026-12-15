/** Vozes e efeitos da conta: a biblioteca de áudio usada na edição dos vídeos. */

export type Som = {
  codigo: string;
  tem_audio: boolean;
  tipo: "voz" | "efeito";
  nome: string;
  categoria: string;
  quando_usar: string;
  credito: string;
  licenca: string;
  fonte: string;
};

/** O que vai para a área de transferência: o nome que a edição entende e o código do arquivo. */
export function textoDoPedido(s: Som): string {
  return s.tipo === "voz"
    ? `Narrar com a voz ${s.nome} (voz.txt: ${s.codigo}).`
    : `Usar o efeito "${s.nome}" (${s.codigo}) em: `;
}

/** Efeitos agrupados por categoria, na ordem em que a API manda (já ordenada). */
export function porCategoria(sons: Som[]): { categoria: string; sons: Som[] }[] {
  const grupos = new Map<string, Som[]>();
  for (const s of sons) grupos.set(s.categoria || "Outros", [...(grupos.get(s.categoria || "Outros") ?? []), s]);
  return [...grupos].map(([categoria, lista]) => ({ categoria, sons: lista }));
}
