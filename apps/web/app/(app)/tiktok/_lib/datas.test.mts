// node --experimental-strip-types "app/(app)/tiktok/_lib/datas.test.mts"
import assert from "node:assert";
import {
  diaCurto, diasDesde, ha, inicioSemana, isoDe, nomeSemana, porSemana, gradeDaSemana, textoGrade, rotuloSemana,
} from "./datas.ts";

const hoje = new Date(2026, 11, 1, 15, 30); // terça, 01/12/2026, à tarde

assert.equal(diaCurto("2026-12-01"), "ter, 01/12");
assert.equal(diaCurto("2026-11-26T21:00:21.249056+00:00"), "qui, 26/11");
assert.equal(diasDesde("2026-10-25T10:00:00Z", hoje), 37);
assert.equal(ha("2026-12-01T09:00:00Z", hoje), "hoje");
assert.equal(ha("2026-11-30", hoje), "ontem");
assert.equal(ha("2026-11-26", hoje), "há 5 dias");
assert.equal(isoDe(inicioSemana(hoje)), "2026-11-29");
assert.equal(rotuloSemana(inicioSemana(hoje)), "29/11 a 05/12");

const grupos = porSemana(
  [{ d: "2026-12-01" }, { d: "2026-12-03" }, { d: "2026-12-06" }, { d: "2026-12-20" }],
  (x) => x.d,
);
assert.deepEqual(grupos.map((g) => [isoDe(g.inicio), g.itens.length]), [["2026-11-29", 2], ["2026-12-06", 1], ["2026-12-20", 1]]);
assert.equal(nomeSemana(grupos[0].inicio, hoje), "Esta semana");
assert.equal(nomeSemana(grupos[1].inicio, hoje), "Próxima semana");
assert.equal(nomeSemana(grupos[2].inicio, hoje), "Semana de 20/12 a 26/12");

// Grade real da API (dia do Python: 0 = segunda, 6 = domingo)
const grade = { "6": "10:00", "0": "18:00", "1": "12:00", "2": "20:00", "3": "18:00" };
assert.deepEqual(gradeDaSemana(grade).map((g) => g.dia), [0, 1, 2, 3, 4]);
assert.equal(textoGrade(grade), "dom 10:00, seg 18:00, ter 12:00, qua 20:00, qui 18:00");
console.log("ok");
