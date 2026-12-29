// node --test tests/danos.test.js
const test = require("node:test");
const assert = require("node:assert");
const t = require("../app/descuentos.js");
const { descontar, aplicarDescuento, gamaDe, descontarTodo } = require("../app/danos.js");
const M = 1e6;
const d = (clase, area = 0.02, caja) => ({ clase, area, caja });

test("sin daños no hay descuento", () => {
  assert.equal(descontar(t, 40 * M, [[], []]).medio, 0);
  assert.equal(descontar(t, 40 * M, []).medio, 0);
});
test("en el precio de referencia sale el costo de la tabla", () => {
  for (const [g, p] of Object.entries(t.gama.precio_referencia)) {
    assert.equal(gamaDe(t, p), g);
    const r = descontar(t, p, [[d("lamp-broken")]]);
    for (const n of ["bajo", "medio", "alto"]) assert.equal(r[n], t.clases["lamp-broken"].costos[g][n]);
  }
});
test("el área decide la gravedad", () => {
  const g = [0.02, 0.10, 0.31].map((a) => descontar(t, 40 * M, [[d("deformation", a)]]).danos[0].gravedad);
  assert.deepEqual(g, ["leve", "moderada", "severa"]);
});
test("el mismo daño en dos fotos se cuenta una vez, y dos en una foto se suman", () => {
  const una = descontar(t, 40 * M, [[d("lamp-broken")]]).medio;
  assert.equal(descontar(t, 40 * M, [[d("lamp-broken")], [d("lamp-broken")]]).medio, una);
  assert.equal(descontar(t, 40 * M, [[d("lamp-broken"), d("lamp-broken")]]).medio, 2 * una);
});
test("un rayón sobre una abolladura no se cobra aparte", () => {
  const golpe = d("deformation", 0.1, [0, 0, 10, 10]);
  const solo = descontar(t, 40 * M, [[golpe]]).medio;
  assert.equal(descontar(t, 40 * M, [[golpe, d("scratch", 0.02, [5, 5, 12, 12])]]).medio, solo);
  assert.ok(descontar(t, 40 * M, [[golpe, d("scratch", 0.02, [20, 20, 30, 30])]]).medio > solo);
});
test("el descuento no pasa del tope y avisa", () => {
  const r = descontar(t, 10 * M, [Array(4).fill(0).map(() => d("deformation", 0.4))]);
  assert.equal(r.medio, 3 * M);
  assert.ok(r.llegoAlTope);
});
test("los costos suben de bajo a alto, con la gama y con la gravedad", () => {
  const gamas = ["economica", "media", "alta"], niveles = ["bajo", "medio", "alto"];
  const sube = (xs, estricto) => xs.every((x, i) => !i || (estricto ? x > xs[i - 1] : x >= xs[i - 1]));
  for (const c of Object.values(t.clases)) {
    const tablas = c.gravedad ? Object.values(c.gravedad).map((x) => x.costos) : [c.costos];
    for (const k of tablas) {
      for (const g of gamas) assert.ok(sube(niveles.map((n) => k[g][n]), true));
      for (const n of niveles) assert.ok(sube(gamas.map((g) => k[g][n])));
    }
    for (const g of gamas) for (const n of niveles) assert.ok(sube(tablas.map((k) => k[g][n]), tablas.length > 1));
  }
});
test("el mismo daño nunca deja un carro más caro valiendo menos", () => {
  const fotos = [["lamp-broken", "glass-crack", "side-mirror-crack"].map((c) => d(c)).concat(d("deformation", 0.4))];
  let antes = 0;
  for (let v = 8 * M; v < 400 * M; v += M) {
    const queda = v - descontar(t, v, fotos).medio;
    assert.ok(queda > antes, `en ${v}`);
    antes = queda;
  }
});
test("el rango final contiene el valor y no se hace más angosto", () => {
  const r = { valor: 40 * M, bajo: 35 * M, alto: 45 * M };
  const x = aplicarDescuento(r, descontar(t, r.valor, [[d("deformation", 0.4)]]));
  assert.ok(x.bajo < x.valor && x.valor < x.alto && x.alto - x.bajo >= r.alto - r.bajo);
});
test("una clase desconocida se ignora", () => {
  assert.equal(descontar(t, 40 * M, [[d("otra")]]).medio, 0);
});

test("los daños agregados a mano se suman a los de las fotos, con el mismo tope", () => {
  const rayon = { clase: "scratch", gravedad: "severa" }, farola = { clase: "lamp-broken" };
  const fotos = [[d("lamp-broken")]];
  const soloFoto = descontar(t, 40 * M, fotos).medio;
  const r = descontarTodo(t, 40 * M, fotos, [rayon, farola]);
  assert.equal(r.medio, 2 * soloFoto + t.clases.scratch.gravedad.severa.costos.economica.medio);
  assert.equal(r.danos.length, 3);
  const muchos = descontarTodo(t, 10 * M, [], Array(6).fill({ clase: "deformation", gravedad: "severa" }));
  assert.equal(muchos.medio, t.tope * 10 * M);
  assert.ok(muchos.llegoAlTope);
});
test("a mano se respeta la gravedad elegida", () => {
  for (const clase of ["scratch", "deformation"]) for (const g of ["leve", "moderada", "severa"]) {
    assert.equal(descontarTodo(t, 40 * M, [], [{ clase, gravedad: g }]).danos[0].gravedad, g);
  }
});

test("la gravedad corregida por la persona manda sobre el área de la foto", () => {
  const golpe = { clase: "deformation", area: 0.009 };
  assert.equal(descontar(t, 40 * M, [[golpe]]).danos[0].gravedad, "leve");
  assert.equal(descontar(t, 40 * M, [[{ ...golpe, gravedad: "severa" }]]).danos[0].gravedad, "severa");
});
