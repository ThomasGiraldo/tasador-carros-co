// Evalúa el modelo en el navegador. Es una suma en log(precio): cada término es un ajuste en porcentaje.
const PALABRA = /[a-z0-9.\-]+/g;
const CILINDRAJE = /(?<!\d)([0-8][.,]\d)(?!\d)/;
const TRACCION = /4x4|4wd|awd|4matic|quattro|xdrive/;

const promedio = (xs) => xs.reduce((a, b) => a + b, 0) / xs.length;

function efectoKm(m, km) {
  const { desde, hasta, valores } = m.f_km;
  const x = Math.min(Math.max(Math.log1p(km), desde), hasta);
  const pos = ((x - desde) / (hasta - desde)) * (valores.length - 1);
  const i = Math.min(Math.floor(pos), valores.length - 2);
  return valores[i] + (pos - i) * (valores[i + 1] - valores[i]);
}

const efectoCiudad = (m, c) => m.cat.ciudad[c] + m.cat.region[m.regiones[c]];

// Devuelve null si no hay nada en el texto que el modelo conozca
function efectoVersion(m, texto) {
  const v = (texto || "").toLowerCase();
  const palabras = [...new Set(v.match(PALABRA) || [])].filter((p) => p in m.palabras);
  const cil = v.match(CILINDRAJE);
  const traccion = TRACCION.test(v);
  if (!palabras.length && !cil && !traccion) return null;
  const litros = cil ? parseFloat(cil[1].replace(",", ".")) : m.cilindraje_mediana;
  return palabras.reduce((s, p) => s + m.palabras[p], 0)
    + litros * m.num.cilindraje + (cil ? 0 : m.num.cilindraje_vacio)
    + (traccion ? m.num.traccion_4x4 : 0);
}

function tasar(m, carro) {
  const linea = m.lineas[carro.marca][carro.linea];
  const edad = Math.min(Math.max(m.anio_referencia - carro.anio, 0), m.f_edad.length - 1);
  const ciudades = Object.keys(m.regiones);
  const ciudadMedia = promedio(ciudades.map((c) => efectoCiudad(m, c)));
  const kmTipico = m.km_tipico[edad];
  const version = efectoVersion(m, carro.version);

  const base = m.const + m.cat.marca[carro.marca] + m.cat.referencia[linea.ref]
    + m.f_edad[edad] + edad * (m.ritmo_marca[carro.marca] + m.ritmo_ref[linea.ref])
    + m.cat.combustible[carro.combustible] + m.cat.transmision[carro.transmision]
    + m.cat.tipo_hibrido[carro.tipoHibrido || "No aplica"]
    + m.cat.vendedor[carro.vendedor || "Sin especificar"]
    + linea.version_tipica + efectoKm(m, kmTipico) + ciudadMedia;

  const ajustes = [
    { id: "version", log: version === null ? 0 : version - linea.version_tipica },
    { id: "km", log: efectoKm(m, carro.km) - efectoKm(m, kmTipico) },
    { id: "ciudad", log: efectoCiudad(m, carro.ciudad) - ciudadMedia },
    { id: "blindado", log: carro.blindado ? m.num.blindado : 0 },
  ];
  let acumulado = base;
  for (const a of ajustes) {
    a.pesos = Math.exp(acumulado + a.log) - Math.exp(acumulado);
    a.porcentaje = Math.exp(a.log) - 1;
    acumulado += a.log;
  }
  const tramo = linea.n < 5 ? "pocos" : linea.n < 15 ? "medio" : "muchos";
  const margen = m.margenes[tramo + (edad >= m.edad_viejo ? "_viejo" : "")];
  return {
    base: Math.exp(base), ajustes, valor: Math.exp(acumulado),
    bajo: Math.exp(acumulado - margen), alto: Math.exp(acumulado + margen),
    kmTipico, tramo, anuncios: linea.n, versionReconocida: version !== null,
    fueraDeRango: carro.anio < linea.anios[0] || carro.anio > linea.anios[1], anios: linea.anios,
  };
}

// Compara el precio pedido con el rango: fuera de él es caro o barato
function comparar(r, pedido) {
  const veredicto = pedido > r.alto ? "caro" : pedido < r.bajo ? "barato" : "normal";
  return { veredicto, pesos: pedido - r.valor, porcentaje: pedido / r.valor - 1 };
}

// Un precio bajo solo se llama barato si ya se revisaron los daños. `sano` es la tasación sin ellos
function juzgar(sano, r, pedido, { conDanos, revisado }) {
  const v = comparar(r, pedido);
  if (conDanos) {
    if (v.veredicto === "barato") return { ...v, veredicto: revisado ? "barato_con_danos" : "por_confirmar" };
    if (comparar(sano, pedido).veredicto === "barato") return { ...v, veredicto: "falsa_ganga" };
  } else if (v.veredicto === "barato" && !revisado) return { ...v, veredicto: "por_revisar" };
  return v;
}

// "95", "95,5" o "95 millones" son millones; "95.000.000" son pesos
function leerPrecio(texto) {
  const t = texto.trim().toLowerCase();
  const corto = t.match(/^\$?\s*(\d{1,3}(?:[.,]\d{1,2})?)\s*(?:m|millones|millón)?$/);
  if (corto) return Math.round(parseFloat(corto[1].replace(",", ".")) * 1e6);
  return Number(t.replace(/\D/g, ""));
}

if (typeof module !== "undefined") module.exports = { tasar, comparar, juzgar, leerPrecio };
