// node --experimental-strip-types "app/(app)/desempenho/_lib/formatar.test.mts"
import assert from "node:assert";
import { comparacao, dm, fmt, mediaMovel, mesesEntre, nomeOrigem, nomePagina, tetoDaEscala, variacao } from "./formatar.ts";

assert.equal(fmt(28567), "28.567");
assert.equal(fmt(0.81, 2), "0,81");
assert.equal(fmt(null), "—");
assert.equal(dm("2026-11-30"), "30/11");

assert.equal(variacao(568, 247), 130);
assert.equal(variacao(77, 92), -16);
assert.equal(variacao(8, null), null);
assert.equal(variacao(3, 0), null);

assert.deepEqual(mediaMovel([7, 0, 0, 0, 0, 0, 0, 7], 7), [7, 3.5, 7 / 3, 1.75, 1.4, 7 / 6, 1, 1]);

assert.equal(mesesEntre("2025-11-05T22:11:06Z", "2026-12-01"), 13);

assert.equal(comparacao(568, 247), "mais que o dobro dos 247 de antes");
assert.equal(comparacao(232, 80), "quase o triplo dos 80 de antes");
assert.equal(comparacao(28567, 6929), "cerca de 4 vezes os 6.929 de antes");
assert.equal(comparacao(77, 92), "16% a menos que os 92 de antes");
assert.equal(comparacao(10, null), "");

// um post de 3.654 contas não pode achatar os de 100
const alcances = [100, 120, 90, 80, 150, 130, 110, 95, 105, 140, 3654];
assert.equal(tetoDaEscala(alcances), 210);
assert.equal(tetoDaEscala([100, 110, 120, 130, 140]), null); // sem valor fora da curva, escala normal

assert.equal(nomeOrigem("google / organic"), "Google, busca");
assert.equal(nomeOrigem("outro / x"), "outro / x");
assert.equal(nomePagina("/"), "Página inicial");
assert.equal(nomePagina("/index.html"), "Página inicial");
assert.equal(nomePagina("/blog/13-salario-gestante-licenca-maternidade.html"), "13 salario gestante licenca maternidade");
assert.equal(nomePagina("/lp/assessoria-empresarial.html"), "Página de campanha: assessoria empresarial");
assert.equal(nomePagina("https://advogadaleticiabarros.com.br/areas/direito-familia.html"), "Área: direito familia");
console.log("formatar ok");
