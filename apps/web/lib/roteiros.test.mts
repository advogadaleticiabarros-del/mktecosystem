// Teste do agrupamento por semana e dos textos copiados: node --experimental-strip-types lib/roteiros.test.mts
import assert from "node:assert";
import { porSemana, textoDaCopy, textoDoRoteiro, type Roteiro } from "./roteiros.ts";

const base: Roteiro = {
  codigo: "a", status: "rascunho", data: "2027-01-02", hora: "19:00", serie: "mito-ou-lei", titulo: "Gritar",
  veredito: "mito", capa: "Gritar é jeito do chefe?", gancho: "Seu chefe grita?",
  cenas: [{ tempo: "0-3s", tela: "Roleta", fala: "Mito ou lei?" }, { tempo: "3-9s", tela: "", fala: "Mito." }],
  fechamento: "Leia a legenda.", legenda: "Legenda #clt", primeiro_comentario: "📚 Base legal: CLT", base_legal: "CLT",
  quem_grava: "motor", duracao: "25s", observacoes: "",
};

// Semana começa na segunda: sáb 02/01 fica na semana de 28/12; dom 03/01 também; seg 04/01 abre outra.
const grupos = porSemana([base, { ...base, codigo: "b", data: "2027-01-03" }, { ...base, codigo: "c", data: "2027-01-04" }]);
assert.deepEqual(grupos.map((g) => [g.rotulo, g.itens.map((i) => i.codigo)]), [
  ["Semana de 28/12 a 03/01", ["a", "b"]],
  ["Semana de 04/01 a 10/01", ["c"]],
]);

assert.equal(textoDaCopy(base), "Legenda #clt\n\nPRIMEIRO COMENTÁRIO:\n📚 Base legal: CLT");
assert.equal(textoDaCopy({ ...base, primeiro_comentario: "" }), "Legenda #clt");

const roteiro = textoDoRoteiro(base);
assert.ok(roteiro.startsWith("Mito ou Lei · sáb 02/01 às 19:00 · Gritar"));
assert.ok(roteiro.includes("Capa: Gritar é jeito do chefe?"));
assert.ok(roteiro.includes("[0-3s] Tela: Roleta\nFala: Mito ou lei?"));
assert.ok(roteiro.includes("[3-9s] Fala: Mito."));
assert.ok(roteiro.endsWith("Fechamento: Leia a legenda."));
console.log("ok");
