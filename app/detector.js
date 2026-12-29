// Detector de daños en el navegador: las fotos no salen del dispositivo.
// Repite lo que hace Ultralytics en Python: ajustar la foto, correr la red y filtrar las detecciones.
const ORT = "https://cdn.jsdelivr.net/npm/onnxruntime-web@1.31.1/dist/";
// Modelo mas_960 del notebook 03f. Con este umbral avisa el 66 % de los daños grandes de test y señala
// el 7 % de los carros sanos de otra fuente. Con 0,09 señalaba el 27 %, así que no conviene bajarlo.
const CLASES = ["car-part-crack", "flat-tire", "glass-crack", "lamp-broken", "deformation", "scratch", "side-mirror-crack"];
const DETECTOR = { modelo: "detector.onnx", tam: 960, clases: CLASES, umbrales: CLASES.map(() => 0.29) };
const N_MASCARA = 32; // coeficientes de máscara por detección
const IOU_REPETIDA = 0.5; // dos cuadros de la misma clase que coinciden más que esto son el mismo daño

// Escala la foto sin deformarla y rellena con gris hasta un cuadrado de tam x tam
function preparar(rgba, ancho, alto, tam) {
  const escala = Math.min(tam / ancho, tam / alto);
  const w = Math.round(ancho * escala), h = Math.round(alto * escala);
  const x0 = Math.round((tam - w) / 2 - 0.1), y0 = Math.round((tam - h) / 2 - 0.1);
  const n = tam * tam, datos = new Float32Array(3 * n).fill(114 / 255);
  for (let y = 0; y < h; y++) {
    const sy = Math.min(Math.max(((y + 0.5) * alto) / h - 0.5, 0), alto - 1);
    const y1 = Math.floor(sy), y2 = Math.min(y1 + 1, alto - 1), fy = sy - y1;
    for (let x = 0; x < w; x++) {
      const sx = Math.min(Math.max(((x + 0.5) * ancho) / w - 0.5, 0), ancho - 1);
      const x1 = Math.floor(sx), x2 = Math.min(x1 + 1, ancho - 1), fx = sx - x1;
      for (let c = 0; c < 3; c++) {
        const arriba = rgba[4 * (y1 * ancho + x1) + c] * (1 - fx) + rgba[4 * (y1 * ancho + x2) + c] * fx;
        const abajo = rgba[4 * (y2 * ancho + x1) + c] * (1 - fx) + rgba[4 * (y2 * ancho + x2) + c] * fx;
        datos[c * n + (y + y0) * tam + x + x0] = Math.round(arriba * (1 - fy) + abajo * fy) / 255;
      }
    }
  }
  return { datos, marco: { escala, x0, y0, w, h, ancho, alto, tam } };
}

function iou(a, b) {
  const w = Math.min(a[2], b[2]) - Math.max(a[0], b[0]), h = Math.min(a[3], b[3]) - Math.max(a[1], b[1]);
  if (w <= 0 || h <= 0) return 0;
  const area = (q) => (q[2] - q[0]) * (q[3] - q[1]);
  return (w * h) / (area(a) + area(b) - w * h);
}

// salida: [1, 4 + clases + 32, N]. prototipos: [1, 32, m, m]. umbrales: uno por clase.
function decodificar(salida, prototipos, marco, umbrales) {
  const [, , N] = salida.dims, d = salida.data, nc = umbrales.length;
  const candidatas = [];
  for (let i = 0; i < N; i++) {
    let clase = 0, conf = 0;
    for (let c = 0; c < nc; c++) {
      const v = d[(4 + c) * N + i];
      if (v > conf) { conf = v; clase = c; }
    }
    if (conf < umbrales[clase]) continue;
    const [x, y, w, h] = [0, 1, 2, 3].map((k) => d[k * N + i]);
    candidatas.push({ i, clase, conf, cuadro: [x - w / 2, y - h / 2, x + w / 2, y + h / 2] });
  }
  candidatas.sort((a, b) => b.conf - a.conf);
  const quedan = [];
  for (const c of candidatas) {
    if (!quedan.some((q) => q.clase === c.clase && iou(q.cuadro, c.cuadro) > IOU_REPETIDA)) quedan.push(c);
  }
  return quedan.map((q) => {
    const coef = Array.from({ length: N_MASCARA }, (_, k) => d[(4 + nc + k) * N + q.i]);
    return { clase: q.clase, conf: q.conf, ...mascara(coef, q.cuadro, prototipos, marco) };
  });
}

// Pinta la máscara dentro del cuadro y mide qué fracción de la foto ocupa
function mascara(coef, cuadro, prototipos, marco) {
  const m = prototipos.dims[2], p = prototipos.data, paso = marco.tam / m;
  const [ax, ay, bx, by] = [
    Math.max(cuadro[0], marco.x0), Math.max(cuadro[1], marco.y0),
    Math.min(cuadro[2], marco.x0 + marco.w), Math.min(cuadro[3], marco.y0 + marco.h)];
  const celdas = [];
  for (let fy = Math.floor(ay / paso); fy < Math.ceil(by / paso); fy++) {
    for (let fx = Math.floor(ax / paso); fx < Math.ceil(bx / paso); fx++) {
      if (fx < 0 || fy < 0 || fx >= m || fy >= m) continue;
      let s = 0;
      for (let k = 0; k < N_MASCARA; k++) s += coef[k] * p[k * m * m + fy * m + fx];
      if (s > 0) celdas.push([(fx * paso - marco.x0) / marco.w, (fy * paso - marco.y0) / marco.h]);
    }
  }
  return {
    // Todo en fracciones de la foto: sirve para dibujar a cualquier tamaño
    cuadro: [(ax - marco.x0) / marco.w, (ay - marco.y0) / marco.h, (bx - marco.x0) / marco.w, (by - marco.y0) / marco.h],
    celdas, celda: [paso / marco.w, paso / marco.h],
    area: Math.min(1, (celdas.length * paso * paso) / (marco.w * marco.h)),
  };
}

let sesion = null;
function cargarDetector(rutaModelo) {
  sesion ??= (async () => {
    if (!window.ort) {
      await new Promise((ok, mal) => {
        const s = document.createElement("script");
        s.src = ORT + "ort.wasm.min.js"; s.onload = ok;
        s.onerror = () => { s.remove(); mal(new Error("no se pudo descargar el motor")); };
        document.head.append(s);
      });
      ort.env.wasm.wasmPaths = ORT;
      ort.env.wasm.numThreads = 1;
    }
    return ort.InferenceSession.create(rutaModelo, { executionProviders: ["wasm"] });
  })().catch((e) => { sesion = null; throw e; });
  return sesion;
}

// Reduce fotos muy grandes antes de leer los píxeles, para no agotar la memoria del celular
async function leerFoto(archivo, maximo = 1920) {
  const img = await createImageBitmap(archivo, { imageOrientation: "from-image" });
  const f = Math.min(1, maximo / Math.max(img.width, img.height));
  const lienzo = document.createElement("canvas");
  lienzo.width = Math.round(img.width * f); lienzo.height = Math.round(img.height * f);
  lienzo.getContext("2d", { willReadFrequently: true }).drawImage(img, 0, 0, lienzo.width, lienzo.height);
  img.close();
  return lienzo;
}

async function detectar(lienzo, config) {
  const s = await cargarDetector(config.modelo);
  const { width: w, height: h } = lienzo;
  const { datos, marco } = preparar(lienzo.getContext("2d").getImageData(0, 0, w, h).data, w, h, config.tam);
  const r = await s.run({ [s.inputNames[0]]: new ort.Tensor("float32", datos, [1, 3, config.tam, config.tam]) });
  return decodificar(r[s.outputNames[0]], r[s.outputNames[1]], marco, config.umbrales);
}

if (typeof module !== "undefined") module.exports = { preparar, decodificar, iou };
