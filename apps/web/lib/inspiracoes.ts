/** Inspirações: estilos de vídeo da conta, com o pedido pronto para mandar à edição. */

export type Inspiracao = {
  codigo: string;
  tem_previa: boolean;
  nome: string;
  autor: string;
  link: string;
  filma: boolean;
  fundo: "claro" | "escuro" | "misto";
  resumo: string;
  tracos: string[];
  adaptacao: string;
  cuidado: string;
};

export const FUNDO = { claro: "fundo claro", escuro: "fundo escuro", misto: "claro e escuro" } as const;

export const FILTROS = [
  { id: "todos", rotulo: "Todos", passa: () => true },
  { id: "sem", rotulo: "Sem filmagem", passa: (i: Inspiracao) => !i.filma },
  { id: "com", rotulo: "Com pessoa filmada", passa: (i: Inspiracao) => i.filma },
  // "misto" alterna os dois fundos, então aparece nos dois filtros.
  { id: "claro", rotulo: "Fundo claro", passa: (i: Inspiracao) => i.fundo !== "escuro" },
  { id: "escuro", rotulo: "Fundo escuro", passa: (i: Inspiracao) => i.fundo !== "claro" },
];

/** O pedido completo: serve para o Claude e para um editor que nunca viu o catálogo. O assunto fica por último,
 *  onde o cursor para depois de colar. */
export function textoDoPedido(i: Inspiracao, cliente: string): string {
  const partes = [
    `Faz um vídeo no estilo "${i.nome}".`,
    `Como é: ${i.resumo}\nFormato: ${i.filma ? "com pessoa filmada" : "sem filmagem"}, ${FUNDO[i.fundo]}.`,
    i.tracos.length ? `O que define o estilo:\n${i.tracos.map((t) => `- ${t}`).join("\n")}` : "",
    i.adaptacao ? `Para ${cliente}: ${i.adaptacao}` : "",
    i.cuidado ? `Cuidado: ${i.cuidado}` : "",
    i.link ? `Referência: ${i.link}${i.autor ? ` (${i.autor})` : ""}` : "",
    "Assunto do vídeo: ",
  ];
  return partes.filter(Boolean).join("\n\n");
}
