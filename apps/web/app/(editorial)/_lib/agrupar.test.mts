// node --experimental-strip-types "app/(editorial)/_lib/agrupar.test.mts"
import assert from "node:assert";
import { agruparPorDia, diaInicial, nomeDoDia, tituloCurto } from "./agrupar.ts";

const pautas = [
  { id: "p1", titulo: "Manchete: Pensão atrasada", data_editorial: "2026-12-01" },
  { id: "p2", titulo: "Reels Flagrante: Pensão atrasada", data_editorial: "2026-12-01" },
  { id: "p3", titulo: "Pesquisa sem peça", data_editorial: "2026-12-01" },
  { id: "p4", titulo: "Mito ou Lei: Pai não tem licença", data_editorial: "2026-12-03" },
  { id: "p5", titulo: "Sem data", data_editorial: null },
];
const pecas = [
  { id: "a", pauta_id: "p2", tipo: "reels", status: "aprovado", corpo: { programacao: { hora: "19:00" } } },
  { id: "b", pauta_id: "p1", tipo: "estatico", status: "publicado", corpo: { programacao: { hora: "12:00" } } },
  { id: "c", pauta_id: "p4", tipo: "frase", status: "rascunho", corpo: {} },
  { id: "d", pauta_id: "p5", tipo: "frase", status: "rascunho", corpo: {} },
  { id: "e", pauta_id: "p4", tipo: "reels", status: "aprovado", corpo: { programacao: { hora: "19:00" } } },
];

const dias = agruparPorDia(pautas, pecas);
// 2 dias de verdade: a pauta sem peça e a peça sem data ficam de fora
assert.deepEqual(dias.map((d) => d.data), ["2026-12-01", "2026-12-03"]);
// em ordem de horário; sem horário no fim
assert.deepEqual(dias[0].pecas.map((p) => p.peca.id), ["b", "a"]);
assert.deepEqual(dias[1].pecas.map((p) => p.peca.id), ["e", "c"]);

assert.equal(tituloCurto("Manchete: Pensão atrasada"), "Pensão atrasada");
assert.equal(tituloCurto("C3 Grávida em local insalubre"), "Grávida em local insalubre");

const hoje = new Date(2026, 11, 1, 15, 30);
assert.equal(nomeDoDia("2026-12-01", hoje), "Hoje");
assert.equal(nomeDoDia("2026-12-02", hoje), "Amanhã");
assert.equal(nomeDoDia("2026-12-03", hoje), "Quinta, 03/12");
assert.equal(diaInicial(dias, hoje), "2026-12-01");
assert.equal(diaInicial(dias, new Date(2026, 11, 2)), "2026-12-03");
assert.equal(diaInicial(dias, new Date(2026, 11, 20)), "2026-12-03");
console.log("ok");
