// node --experimental-strip-types "app/(app)/presenca/_lib/buscas.test.mts"
import assert from "node:assert";
import { classificador, mudancas, oportunidades, porFaixa, porTema, posicaoMedia, semClique, taxaEsperada } from "./buscas.ts";

const { temaDa, ehLocal, regiao } = classificador(
  { nome: "Letícia Barros", juridico: true },
  { titulo: "Letícia Barros | Advocacia", cidade: "Vitória", servicos: [] },
);

const b = (termo: string, impressoes: number, cliques: number, posicao: number) => ({ termo, impressoes, cliques, posicao, ctr: impressoes ? Math.round((cliques / impressoes) * 10000) / 100 : 0 });

const atuais = [
  b("estou de licença maternidade recebo o décimo terceiro", 72, 0, 7.5),
  b("artigo 500 da clt", 56, 0, 9.9),
  b("divórcio", 37, 0, 47.3),
  b("atendente pode fazer limpeza de banheiro", 29, 0, 1.5),
  b("advogado usucapião grande vitória", 22, 0, 33),
  b("leticia barros advogada", 15, 6, 1.2),
  b("qual a porcentagem de insalubridade", 24, 1, 4.3),
  b("hora extra 12x36", 12, 0, 15),
];
const anteriores = [
  b("artigo 500 da clt", 40, 0, 14),
  b("divórcio", 30, 0, 30),
  b("hora extra 12x36", 10, 0, 15.5),
];

// temas
assert.equal(temaDa("estou de licença maternidade recebo o décimo terceiro"), "Gestante e maternidade");
assert.equal(temaDa("13 salario"), "13º salário");
assert.equal(temaDa("artigo 500 da clt"), "Demissão e rescisão");
assert.equal(temaDa("leticia barros advogada"), "Busca pelo nome");
assert.equal(temaDa("hora extra 12x36"), "Jornada e hora extra");
assert.equal(temaDa("advogado usucapião grande vitória"), "Procura por advogado");
assert.equal(temaDa("receita de bolo"), "Outros assuntos");
assert.ok(ehLocal("advogado usucapião grande vitória"));
assert.ok(!ehLocal("artigo 500 da clt"));
assert.equal(regiao, "Vitória, Vila Velha, Serra, ES");

// outro cliente (estética): temas vêm dos serviços do Perfil dele; nada da advocacia nem da Letícia
const rafa = classificador(
  { nome: "Rafaela Diniz", juridico: false },
  { titulo: "Rafaela Diniz Estética", cidade: "Belo Horizonte", servicos: [{ nome: "Limpeza de pele" }, { nome: "Drenagem linfática" }] },
);
assert.equal(rafa.temaDa("leticia barros advogada"), "Outros assuntos");
assert.equal(rafa.temaDa("13 salario"), "Outros assuntos");
assert.equal(rafa.temaDa("rafaela diniz"), "Busca pelo nome");
assert.equal(rafa.temaDa("limpeza de pele preço"), "Limpeza de pele");
assert.equal(rafa.temaDa("drenagem linfatica pos parto"), "Drenagem linfática");
assert.ok(rafa.ehLocal("limpeza de pele belo horizonte"));
assert.ok(!rafa.ehLocal("advogado vitória"));
assert.equal(rafa.regiao, "Belo Horizonte");

const temas = porTema(atuais, temaDa);
assert.equal(temas[0].tema, "Gestante e maternidade");
assert.equal(temas[0].impressoes, 72);

// faixas de posição: cada busca cai numa faixa só
const faixas = porFaixa(atuais);
assert.deepEqual(faixas.map((f) => f.buscas), [2, 3, 1, 2]);
assert.equal(faixas.reduce((s, f) => s + f.impressoes, 0), atuais.reduce((s, x) => s + x.impressoes, 0));

// oportunidades: 4ª a 20ª posição, maior ganho primeiro; quem já está no topo ou longe fica fora
const op = oportunidades(atuais);
assert.equal(op[0].termo, "estou de licença maternidade recebo o décimo terceiro");
assert.ok(op.every((o) => o.posicao > 3 && o.posicao <= 20));
assert.ok(!op.some((o) => o.termo === "divórcio"));
assert.equal(taxaEsperada(1), 27.6);
assert.equal(taxaEsperada(15), 1);

// 1ª página sem clique
assert.deepEqual(semClique(atuais).map((s) => s.termo), [
  "estou de licença maternidade recebo o décimo terceiro", "artigo 500 da clt", "atendente pode fazer limpeza de banheiro",
]);

// mudanças: subiu 3+ posições, caiu 3+, novas
const m = mudancas(atuais, anteriores);
assert.deepEqual(m.subiram.map((x) => x.termo), ["artigo 500 da clt"]);
assert.deepEqual(m.cairam.map((x) => x.termo), ["divórcio"]);
assert.ok(m.novas.some((x) => x.termo === "leticia barros advogada"));
assert.ok(!m.novas.some((x) => x.termo === "hora extra 12x36"));

assert.ok(Math.abs(posicaoMedia([b("a", 10, 0, 2), b("b", 30, 0, 10)]) - 8) < 1e-9);
console.log("ok");
