"""Escribe app/descuentos.js. Los costos se cambian aquí; docs/descuento_danos.md explica de dónde sale cada uno.

Uso: python -m src.descuentos
"""
import json
from pathlib import Path

GAMAS = ["economica", "media", "alta"]
M = 1_000_000


def costos(*filas):
    """Una fila (bajo, medio, alto) en millones por gama."""
    return {g: {n: round(v * M) for n, v in zip(["bajo", "medio", "alto"], f)} for g, f in zip(GAMAS, filas)}


CLASES = {
    "lamp-broken": {
        "nombre": "Farola rota", "arreglo": "Cambiar una farola", "respaldo": "bueno", "maximo": 4,
        "fuentes": ["cesvi_2018", "cesvi_2024_11", "cesvi_2024_09", "espectador", "c3_autopartes"],
        "costos": costos((0.50, 0.95, 1.70), (1.20, 2.20, 3.80), (3.00, 5.10, 9.80))},
    "side-mirror-crack": {
        "nombre": "Espejo roto", "arreglo": "Cambiar un espejo completo", "respaldo": "bueno", "maximo": 2,
        "fuentes": ["cesvi_2018", "cesvi_2024_11", "cesvi_2024_09", "c3_autopartes", "c3_espejo"],
        "costos": costos((0.20, 0.50, 1.30), (0.50, 1.10, 2.00), (1.20, 2.50, 3.80))},
    "glass-crack": {
        "nombre": "Vidrio roto", "arreglo": "Cambiar un vidrio, con instalación", "respaldo": "bueno", "maximo": 6,
        "fuentes": ["parabrisas_polarizados", "parabrisas_medellin", "cesvi_2018", "cesvi_2024_11"],
        "costos": costos((0.30, 0.40, 1.60), (0.40, 0.78, 1.80), (0.75, 1.80, 5.20))},
    "flat-tire": {
        "nombre": "Llanta pinchada", "arreglo": "Cambiar una llanta, con montaje", "respaldo": "medio", "maximo": 4,
        "fuentes": ["batericars", "c3_llantas", "c3_autopartes"],
        "costos": costos((0.165, 0.28, 0.45), (0.22, 0.45, 0.70), (0.60, 0.90, 2.00))},
    "car-part-crack": {
        "nombre": "Pieza agrietada", "arreglo": "Reparar y pintar, o cambiar, un bumper", "respaldo": "medio", "maximo": 4,
        "fuentes": ["c3_parachoques", "c3_latoneria", "cesvi_2018", "cesvi_2024_11"],
        "costos": costos((0.35, 0.70, 1.60), (0.45, 1.00, 2.30), (0.65, 1.50, 3.50))},
    "scratch": {
        "nombre": "Rayón", "respaldo": "medio", "maximo": 6, "cortes_area": [0.01, 0.05],
        "fuentes": ["pitts", "c3_latoneria", "c3_parachoques"],
        "gravedad": {
            "leve": {"arreglo": "Pulir", "costos": costos((0.10, 0.15, 0.25), (0.12, 0.20, 0.30), (0.15, 0.30, 0.50))},
            "moderada": {"arreglo": "Retocar la pintura de la zona", "costos": costos((0.20, 0.30, 0.45), (0.25, 0.40, 0.50), (0.35, 0.50, 0.80))},
            "severa": {"arreglo": "Pintar la pieza", "costos": costos((0.35, 0.50, 0.80), (0.45, 0.70, 1.20), (0.65, 1.00, 1.50))}}},
    "deformation": {
        "nombre": "Abolladura", "respaldo": "medio", "maximo": 6, "cortes_area": [0.045, 0.176],
        "fuentes": ["c3_latoneria", "c3_golpes", "pitts", "cesvi_2018", "cesvi_2024_11", "cesvi_2024_09"],
        "gravedad": {
            "leve": {"arreglo": "Sacar el golpe sin pintar", "costos": costos((0.15, 0.20, 0.40), (0.15, 0.30, 0.50), (0.20, 0.40, 0.80))},
            "moderada": {"arreglo": "Latonería y pintura de la pieza", "costos": costos((0.40, 0.80, 1.30), (0.60, 1.10, 2.00), (0.80, 1.50, 2.50))},
            "severa": {"arreglo": "Latonería mayor o cambiar la pieza", "costos": costos((1.20, 2.20, 4.50), (1.60, 3.20, 5.00), (2.50, 5.00, 8.00))}}},
}

BLOG = "https://www.c3carecarcenter.com/blog/"
AUTOCRASH = "https://www.revistaautocrash.com/wp-content/uploads/"
FUENTES = {
    "cesvi_2018": ("CESVI, cesta básica de hatchbacks", "2018-12", AUTOCRASH + "2018/12/CESTA_BASICA_COMPARATIVA_ED.52.pdf"),
    "cesvi_2024_09": ("CESVI, Autocrash 74 (JMEV 2 y BYD Yuan Up)", "2024-09-01", AUTOCRASH + "2024/10/Autocrash-Ed-74.pdf"),
    "cesvi_2024_11": ("CESVI, Autocrash 75 (Renault Arkana y Chevrolet Equinox EV)", "2024-11-05", AUTOCRASH + "2024/12/Autocrash-Edicion-75-.pdf"),
    "espectador": ("El Espectador, costo promedio de farolas por marca", "2024-11-07", "https://www.elespectador.com/autos/esto-es-lo-que-debe-saber-sobre-la-reparacion-de-farolas-en-un-carro/"),
    "pitts": ("Pitts, pintar una parte del carro", "2026-02-18", "https://pitts.app/es/blog/cuanto-cuesta-pintar-una-parte-del-carro-en-2026-y-por-que-los-rayones-pequenos-salen-caros-si-los-dejas"),
    "c3_latoneria": ("C3 Care, latonería y pintura en Bogotá", "2025-09-16", BLOG + "latoneria-y-pintura-bogota-precios/"),
    "c3_golpes": ("C3 Care, reparación de golpes menores", "2025-12-23", BLOG + "reparacion-de-golpes-menores/"),
    "c3_parachoques": ("C3 Care, pintar un parachoques", "2025-12-23", BLOG + "cuanto-cuesta-pintar-un-parachoques/"),
    "c3_autopartes": ("C3 Care, robo de autopartes en Bogotá", "2026-04-16", BLOG + "micro-robo-autopartes-bogota-calles/"),
    "c3_espejo": ("C3 Care, espejo de Chevrolet Sail", "2025-11-11", BLOG + "precio-espejo-retrovisor-chevrolet-sail/"),
    "c3_llantas": ("C3 Care, cambio de llantas en Bogotá", "2026-01-20", BLOG + "cuanto-cuesta-cambio-de-llantas-bogota/"),
    "parabrisas_polarizados": ("Parabrisas y Polarizados, Medellín", "2026", "https://parabrisasypolarizados.com/cambio-parabrisas-medellin/"),
    "parabrisas_medellin": ("Parabrisas Medellín", "2025-08-14", "https://parabrisasmedellin.com/"),
    "batericars": ("Batericars, precios desde por rin", "consultado 2026-12-24", "https://www.batericars.co/llantas/rin-16/"),
}

TABLA = {
    "version": "2026-12-24",
    "moneda": "COP",
    "aviso": "Estimación a partir de costos de reparación publicados. No es un descuento medido en ventas reales.",
    "gama": {
        "regla": "Según el valor estimado sin daños: hasta 60 millones económica, hasta 135 media, más de 135 alta. El costo se interpola entre los precios de referencia.",
        "cortes": [60 * M, 135 * M],
        "precio_referencia": {"economica": 40 * M, "media": 90 * M, "alta": 200 * M}},
    "tope": 0.30,
    "varias_fotos": "Los daños no se suman entre fotos: por cada clase cuenta la foto donde más cuestan.",
    "clases": CLASES,
    "fuentes": {k: dict(zip(["titulo", "fecha", "url"], v)) for k, v in FUENTES.items()},
}

if __name__ == "__main__":
    usadas = {f for c in CLASES.values() for f in c["fuentes"]}
    assert usadas == set(FUENTES), usadas ^ set(FUENTES)
    destino = Path(__file__).resolve().parents[1] / "app" / "descuentos.js"
    destino.write_text(
        "const DESCUENTOS = " + json.dumps(TABLA, ensure_ascii=False, indent=2) + ";\n"
        "if (typeof module !== 'undefined') module.exports = DESCUENTOS;\n", encoding="utf-8")
