// Teste da lista de páginas (LPs) do cliente: node --experimental-strip-types lib/paginas.test.mts
import assert from "node:assert";
import { lerLista, escreverLista, agrupar, enderecoCompleto } from "./paginas.ts";

const texto = `
# comentário ignorado
Páginas de venda | Vale-presente | /natal/ | Escondida do Google
Páginas de venda | Seleção | /selecao/
Apoio | Externa | https://exemplo.com/x | Interna

linha sem barras vira só título
`;
const lista = lerLista(texto);
assert.equal(lista.length, 4);
assert.deepEqual(lista[0], { grupo: "Páginas de venda", titulo: "Vale-presente", endereco: "/natal/", nota: "Escondida do Google" });
assert.deepEqual(lista[1], { grupo: "Páginas de venda", titulo: "Seleção", endereco: "/selecao/", nota: "" });
assert.deepEqual(lista[3], { grupo: "Outras", titulo: "linha sem barras vira só título", endereco: "", nota: "" });

// Ida e volta: escrever e ler de novo dá a mesma lista.
assert.deepEqual(lerLista(escreverLista(lista)), lista);

// Agrupa na ordem em que os grupos aparecem.
assert.deepEqual(agrupar(lista).map((g) => [g.grupo, g.paginas.length]), [["Páginas de venda", 2], ["Apoio", 1], ["Outras", 1]]);

// Endereço: caminho junta com o site; endereço completo fica como está; sem site, caminho fica sem link.
assert.equal(enderecoCompleto("https://site.com/", "/natal/"), "https://site.com/natal/");
assert.equal(enderecoCompleto("https://site.com", "natal/"), "https://site.com/natal/");
assert.equal(enderecoCompleto("https://site.com", "https://outro.com/a"), "https://outro.com/a");
assert.equal(enderecoCompleto("", "/natal/"), null);
assert.equal(enderecoCompleto("https://site.com", ""), null);
// Sem protocolo no site: assume https.
assert.equal(enderecoCompleto("site.com", "/a/"), "https://site.com/a/");
// Nada de javascript: e afins.
assert.equal(enderecoCompleto("", "javascript:alert(1)"), null);

console.log("ok");
