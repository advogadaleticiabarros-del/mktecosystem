// Teste do texto copiado e do agrupamento: node --experimental-strip-types lib/sons.test.mts
import assert from "node:assert";
import { porCategoria, textoDoPedido, type Som } from "./sons.ts";

const base: Som = { codigo: "whoosh.ogg", tem_audio: true, tipo: "efeito", nome: "Whoosh", categoria: "Transição",
  quando_usar: "", credito: "", licenca: "CC0", fonte: "" };
assert.equal(textoDoPedido(base), 'Usar o efeito "Whoosh" (whoosh.ogg) em: ');
assert.equal(textoDoPedido({ ...base, tipo: "voz", codigo: "thalita", nome: "Thalita" }), "Narrar com a voz Thalita (voz.txt: thalita).");
const grupos = porCategoria([base, { ...base, nome: "B", categoria: "Impacto" }, { ...base, nome: "C" }, { ...base, categoria: "" }]);
assert.deepEqual(grupos.map((g) => [g.categoria, g.sons.length]), [["Transição", 2], ["Impacto", 1], ["Outros", 1]]);
console.log("ok");
