// Teste do pedido copiado e dos filtros: node --experimental-strip-types lib/inspiracoes.test.mts
import assert from "node:assert";
import { FILTROS, textoDoPedido, type Inspiracao } from "./inspiracoes.ts";

const base: Inspiracao = {
  codigo: "abc", tem_previa: true, nome: "Frase Digitada", autor: "@perfil", link: "https://instagram.com/reel/abc/",
  filma: false, fundo: "misto", resumo: "A narração aparece escrita.", tracos: ["Cursor", "Caixa"],
  adaptacao: "Só com narração.", cuidado: "Composição não.",
};

assert.equal(
  textoDoPedido(base, "ProSystem"),
  `Faz um vídeo no estilo "Frase Digitada".

Como é: A narração aparece escrita.
Formato: sem filmagem, claro e escuro.

O que define o estilo:
- Cursor
- Caixa

Para ProSystem: Só com narração.

Cuidado: Composição não.

Referência: https://instagram.com/reel/abc/ (@perfil)

Assunto do vídeo: `,
);

// Campos vazios não deixam título solto.
const curto = textoDoPedido({ ...base, tracos: [], adaptacao: "", cuidado: "", link: "" }, "X");
assert.ok(!/O que define|Para X|Cuidado|Referência/.test(curto));

const passam = (i: Inspiracao) => FILTROS.filter((f) => f.passa(i)).map((f) => f.id);
assert.deepEqual(passam(base), ["todos", "sem", "claro", "escuro"]);
assert.deepEqual(passam({ ...base, filma: true, fundo: "claro" }), ["todos", "com", "claro"]);

console.log("ok");
