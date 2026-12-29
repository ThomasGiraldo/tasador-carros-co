// Convierte los daños detectados en un descuento en pesos. Sin dependencias.
//
// fotos: una lista por foto, cada una con sus detecciones:
//   { clase: "scratch", area: 0.03, caja: [x1, y1, x2, y2] }
//   area es la fracción de la foto que ocupa la máscara (0 a 1); caja es opcional.
//   La gravedad sale del área, salvo que la persona la corrija: { clase, gravedad: "severa" }
const NIVELES = ["bajo", "medio", "alto"];
const GAMAS = ["economica", "media", "alta"];
const GRAVEDADES = ["leve", "moderada", "severa"];
const DE_SUPERFICIE = ["scratch", "deformation", "car-part-crack"];

const tramo = (x, cortes) => cortes.filter((c) => x > c).length;
const gamaDe = (t, valor) => GAMAS[tramo(valor, t.gama.cortes)];

// Interpola entre gamas para que el costo no salte al cruzar un corte
function costoPara(t, porGama, valor) {
  const ref = GAMAS.map((g) => t.gama.precio_referencia[g]);
  const x = Math.min(Math.max(valor, ref[0]), ref[ref.length - 1]);
  const i = x < ref[1] ? 0 : 1;
  const f = (x - ref[i]) / (ref[i + 1] - ref[i]);
  const costo = {};
  for (const n of NIVELES) {
    const a = porGama[GAMAS[i]][n], b = porGama[GAMAS[i + 1]][n];
    costo[n] = a + f * (b - a);
  }
  return costo;
}

function gravedadDe(t, d) {
  const c = t.clases[d.clase];
  return c.gravedad ? d.gravedad || GRAVEDADES[tramo(d.area, c.cortes_area)] : null;
}

function valorarDano(t, d, valor) {
  const c = t.clases[d.clase];
  if (!c) return null;
  const gravedad = gravedadDe(t, d);
  const fuente = gravedad ? c.gravedad[gravedad] : c;
  return { clase: d.clase, nombre: c.nombre, gravedad, arreglo: fuente.arreglo, caja: d.caja,
    ...costoPara(t, fuente.costos, valor) };
}

const seTocan = (a, b) => a && b && a[0] < b[2] && b[0] < a[2] && a[1] < b[3] && b[1] < a[3];

// Pintar una pieza arregla todo lo que hay en ella: si dos daños de superficie se tocan, cuenta el más caro
function quitarSolapados(danos) {
  const quedan = [];
  for (const d of [...danos].sort((a, b) => b.medio - a.medio)) {
    const cubierto = DE_SUPERFICIE.includes(d.clase)
      && quedan.some((q) => DE_SUPERFICIE.includes(q.clase) && seTocan(q.caja, d.caja));
    if (!cubierto) quedan.push(d);
  }
  return quedan;
}

function descontar(t, valor, fotos) {
  const suma = (ds, n) => ds.reduce((s, d) => s + d[n], 0);
  const mejor = {};
  fotos.forEach((detecciones, foto) => {
    const danos = quitarSolapados(detecciones.map((d) => valorarDano(t, d, valor)).filter(Boolean));
    for (const clase of Object.keys(t.clases)) {
      const deClase = danos.filter((d) => d.clase === clase).slice(0, t.clases[clase].maximo);
      // El mismo daño puede salir en varias fotos: por clase cuenta solo la foto donde más cuesta
      if (deClase.length && suma(deClase, "medio") > suma(mejor[clase] || [], "medio")) {
        mejor[clase] = deClase.map(({ caja, ...d }) => ({ ...d, foto }));
      }
    }
  });
  const danos = Object.values(mejor).flat().sort((a, b) => b.medio - a.medio);
  const maximo = t.tope * valor;
  const total = {};
  for (const n of NIVELES) total[n] = Math.min(suma(danos, n), maximo);
  return { gama: gamaDe(t, valor), danos, ...total, porcentaje: total.medio / valor,
    llegoAlTope: suma(danos, "medio") > maximo };
}

// Une los daños de las fotos con los que la persona agrega a mano: { clase, gravedad }
function descontarTodo(t, valor, fotos, aMano) {
  const foto = descontar(t, valor, fotos);
  const extra = aMano.map((d) => valorarDano(t, d, valor));
  const danos = [...foto.danos, ...extra].sort((a, b) => b.medio - a.medio);
  const total = {}, sumas = {};
  for (const n of NIVELES) {
    sumas[n] = danos.reduce((s, d) => s + d[n], 0);
    total[n] = Math.min(sumas[n], t.tope * valor);
  }
  return { gama: foto.gama, danos, ...total, porcentaje: total.medio / valor, llegoAlTope: sumas.medio > t.tope * valor };
}

// Resta el descuento al resultado de tasar(). Los dos errores se tratan como independientes.
function aplicarDescuento(r, d) {
  const valor = r.valor - d.medio;
  return { valor,
    bajo: valor - Math.hypot(r.valor - r.bajo, d.alto - d.medio),
    alto: valor + Math.hypot(r.alto - r.valor, d.medio - d.bajo) };
}

if (typeof module !== "undefined") module.exports = { descontar, descontarTodo, aplicarDescuento, gamaDe, gravedadDe };
