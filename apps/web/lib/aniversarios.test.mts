// Teste dos aniversariantes: node --experimental-strip-types lib/aniversarios.test.mts
import assert from "node:assert";
import { faixas, linkWhatsApp, mensagemSugerida, quando, rotuloCompleta, type Aniversariante } from "./aniversarios.ts";

const p = (nome: string, dias: number, extra: Partial<Aniversariante> = {}): Aniversariante => ({
  id: nome, nome, categoria: "equipe", dia: 1, mes: 1, ano: null, telefone: "", email: "", observacao: "",
  proxima: "2027-01-01", dias, completa: null, ...extra,
});

// Faixas na ordem, sem faixa vazia.
const lista = [p("A", 0), p("B", 1), p("C", 7), p("D", 8), p("E", 30), p("F", 200)];
assert.deepEqual(faixas(lista).map((f) => [f.titulo, f.itens.map((x) => x.nome).join("")]), [
  ["Hoje", "A"], ["Próximos 7 dias", "BC"], ["Próximos 30 dias", "DE"], ["Mais adiante", "F"],
]);
assert.deepEqual(faixas([p("X", 3)]).map((f) => f.titulo), ["Próximos 7 dias"]);

assert.equal(quando(0), "Hoje");
assert.equal(quando(1), "Amanhã");
assert.equal(quando(5), "Em 5 dias");

assert.equal(rotuloCompleta({ categoria: "equipe", completa: 36 }), "faz 36 anos");
assert.equal(rotuloCompleta({ categoria: "empresa", completa: 1 }), "1 ano de fundação");
assert.equal(rotuloCompleta({ categoria: "cliente", completa: null }), "");

// Mensagem usa o primeiro nome da pessoa e assina pela conta; empresa usa o nome inteiro e os anos.
assert.match(mensagemSugerida({ nome: "Ana Souza", categoria: "cliente", completa: 30 }, "Estúdio X"), /^Olá, Ana! .*Estúdio X/);
assert.match(mensagemSugerida({ nome: "Padaria Sol", categoria: "empresa", completa: 10 }, "Estúdio X"), /Padaria Sol, pelos 10 anos/);

// WhatsApp: com DDD ganha 55; já com 55 fica; curto demais não gera link.
assert.equal(linkWhatsApp("(27) 99999-1111", "Oi"), "https://wa.me/5527999991111?text=Oi");
assert.equal(linkWhatsApp("+55 27 3333-4444", "a b"), "https://wa.me/552733334444?text=a%20b");
assert.equal(linkWhatsApp("9999", "Oi"), null);
assert.equal(linkWhatsApp("", "Oi"), null);

console.log("aniversarios: ok");
