import test from "node:test";
import assert from "node:assert/strict";
import { calcularConclusao } from "../web/tempo.mjs";
const inicio = new Date("2026-12-31T23:50:00Z");

test("atravessa o ano somando minutos transcorridos", () => {
  assert.equal(calcularConclusao(inicio, 1, 2, 20).toISOString(), "2027-01-02T02:10:00.000Z");
});
test("zero preserva o instante", () => {
  assert.equal(+calcularConclusao(inicio, 0, 0, 0), +inicio);
});
test("recusa data inválida e componentes fora dos limites", () => {
  for (const entrada of [[inicio,-1,0,0], [inicio,0,24,0], [inicio,0,0,60], [inicio,0,0.5,0], [new Date(NaN),0,0,0]]) {
    assert.throws(() => calcularConclusao(...entrada), RangeError);
  }
});
