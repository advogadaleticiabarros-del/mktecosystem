/* Aniversariantes da conta: como mostrar e o que oferecer para cada um (a API já manda `dias` e `completa`). */

export type Categoria = "equipe" | "empresa" | "cliente" | "parceiro" | "outro";

export type Aniversariante = {
  id: string;
  nome: string;
  categoria: Categoria;
  dia: number;
  mes: number;
  ano: number | null;
  telefone: string;
  email: string;
  observacao: string;
  proxima: string;
  dias: number;
  completa: number | null;
};

export const CATEGORIAS: { id: Categoria; rotulo: string; plural: string }[] = [
  { id: "equipe", rotulo: "Equipe", plural: "Equipe" },
  { id: "empresa", rotulo: "Empresa", plural: "Empresas" },
  { id: "cliente", rotulo: "Cliente", plural: "Clientes" },
  { id: "parceiro", rotulo: "Parceiro", plural: "Parceiros" },
  { id: "outro", rotulo: "Outro", plural: "Outros" },
];

export function rotuloCategoria(c: Categoria): string {
  return CATEGORIAS.find((x) => x.id === c)?.rotulo ?? "Outro";
}

const MESES = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"];

export function dataCurta(dia: number, mes: number): string {
  return `${dia} ${MESES[mes - 1] ?? ""}`.trim();
}

export function quando(dias: number): string {
  if (dias === 0) return "Hoje";
  if (dias === 1) return "Amanhã";
  return `Em ${dias} dias`;
}

/** Faixas da lista, na ordem: hoje, próximos 7 dias, próximos 30 dias, mais adiante. */
export function faixas(lista: Aniversariante[]): { titulo: string; itens: Aniversariante[] }[] {
  const grupos = [
    { titulo: "Hoje", itens: lista.filter((p) => p.dias === 0) },
    { titulo: "Próximos 7 dias", itens: lista.filter((p) => p.dias >= 1 && p.dias <= 7) },
    { titulo: "Próximos 30 dias", itens: lista.filter((p) => p.dias >= 8 && p.dias <= 30) },
    { titulo: "Mais adiante", itens: lista.filter((p) => p.dias > 30) },
  ];
  return grupos.filter((g) => g.itens.length > 0);
}

/** "faz 36 anos" para pessoa; "10 anos de fundação" para empresa; vazio sem o ano. */
export function rotuloCompleta(p: Pick<Aniversariante, "categoria" | "completa">): string {
  if (p.completa == null) return "";
  if (p.categoria === "empresa") return `${p.completa} ${p.completa === 1 ? "ano" : "anos"} de fundação`;
  return `faz ${p.completa} ${p.completa === 1 ? "ano" : "anos"}`;
}

function primeiroNome(nome: string): string {
  return nome.trim().split(/\s+/)[0] ?? nome;
}

/** Mensagem pronta para copiar ou mandar no WhatsApp, assinada pela conta. Neutra para qualquer ramo. */
export function mensagemSugerida(p: Pick<Aniversariante, "nome" | "categoria" | "completa">, conta: string): string {
  const nome = primeiroNome(p.nome);
  switch (p.categoria) {
    case "empresa":
      return `Parabéns, ${p.nome.trim()}, ${p.completa ? `pelos ${p.completa} anos de história` : "pelo aniversário da empresa"}! Que venham muitos anos de crescimento e boas parcerias. Um abraço da equipe ${conta}.`;
    case "equipe":
      return `Feliz aniversário, ${nome}! Obrigado por fazer parte da equipe e por tudo o que você constrói com a gente. Que o seu novo ano seja leve e cheio de conquistas. Um abraço, ${conta}.`;
    case "cliente":
      return `Olá, ${nome}! Hoje é o seu dia, e nós da ${conta} queremos desejar um feliz aniversário, com muita saúde e boas notícias. Obrigado pela confiança!`;
    case "parceiro":
      return `Feliz aniversário, ${nome}! É muito bom contar com a sua parceria. Desejamos um novo ano de saúde, alegria e bons projetos. Um abraço, ${conta}.`;
    default:
      return `Feliz aniversário, ${nome}! Desejamos um novo ano cheio de saúde e alegria. Um abraço, ${conta}.`;
  }
}

/** Link do WhatsApp com a mensagem; número brasileiro sem DDI ganha 55. Sem número válido, null. */
export function linkWhatsApp(telefone: string, mensagem: string): string | null {
  let n = telefone.replace(/\D/g, "");
  if (n.length === 10 || n.length === 11) n = `55${n}`;
  if (n.length < 12 || n.length > 13) return null;
  return `https://wa.me/${n}?text=${encodeURIComponent(mensagem)}`;
}
