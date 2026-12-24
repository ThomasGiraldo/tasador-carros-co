"""Pasa el modelo a un archivo JavaScript que la app evalúa en el navegador.

El modelo es una suma en log(precio), así que se guarda cada término por separado.
"""
import numpy as np
import pandas as pd

from src.variables import ANIO_REFERENCIA, CATEGORICAS, NUMERICAS, REGION

PASOS_KM = 240


def terminos(modelo):
    """Coeficientes de cada bloque, ya en las unidades originales de las variables."""
    prep, lin = modelo[0], modelo[-1]
    partes = {n: lin.coef_[s] for n, s in prep.output_indices_.items()}
    t = {"const": float(lin.intercept_)}

    cat = prep.named_transformers_["cat"]
    t["cat"], i = {}, 0
    for col, niveles in zip(CATEGORICAS, cat.categories_):
        t["cat"][col] = dict(zip(niveles, partes["cat"][i:i + len(niveles)]))
        i += len(niveles)

    imputador, escala = prep.named_transformers_["num"]
    beta = partes["num"] / escala.scale_
    t["const"] -= float((beta * escala.mean_).sum())
    t["num"] = dict(zip(NUMERICAS + ["cilindraje_vacio"], beta))
    t["cilindraje_mediana"] = float(imputador.statistics_[NUMERICAS.index("cilindraje")])

    grupo = prep.named_transformers_["edad_grupo"].codificador_
    marcas, referencias = grupo.categories_
    t["ritmo_marca"] = dict(zip(marcas, partes["edad_grupo"][:len(marcas)] / 10))
    t["ritmo_ref"] = dict(zip(referencias, partes["edad_grupo"][len(marcas):] / 10))

    vocab = prep.named_transformers_["version"].vocabulary_
    peso = prep.transformer_weights["version"]
    t["palabras"] = {p: float(partes["version"][j] * peso) for p, j in vocab.items()}
    t["curvas"] = (prep.named_transformers_["curvas"], partes["curvas"])
    return t


def aporte_version(t, x):
    """Aporte de la versión de cada anuncio: palabras, cilindraje y tracción."""
    palabras = x["version"].str.findall(r"[a-z0-9.\-]+").map(
        lambda ps: sum(t["palabras"].get(p, 0.0) for p in set(ps)))
    cil = x["cilindraje"].fillna(t["cilindraje_mediana"]) * t["num"]["cilindraje"]
    cil += x["cilindraje"].isna() * t["num"]["cilindraje_vacio"]
    return palabras + cil + x["traccion_4x4"] * t["num"]["traccion_4x4"]


def _redondear(o):
    if isinstance(o, dict):
        return {str(k): _redondear(v) for k, v in o.items()}
    if isinstance(o, (list, np.ndarray)):
        return [_redondear(v) for v in o]
    return round(float(o), 9) if isinstance(o, (float, np.floating)) else (
        int(o) if isinstance(o, np.integer) else o)


def exportar(modelo, x, limpio, margenes, resumen, edad_viejo):
    t = terminos(modelo)
    curvas, coef = t.pop("curvas")
    medio = coef.size // 2

    edades = np.arange(0, int(x["edad"].max()) + 1, dtype=float)
    kms = np.linspace(np.log1p(1000), x["log_km"].max(), PASOS_KM)
    base_edad = curvas.transform(pd.DataFrame({"edad": edades, "log_km": kms[0]}))[:, :medio] @ coef[:medio]
    base_km = curvas.transform(pd.DataFrame({"edad": 0.0, "log_km": kms}))[:, medio:] @ coef[medio:]
    t["f_edad"] = base_edad + t["num"].pop("edad") * edades + t["num"].pop("edad2") * edades ** 2
    t["f_km"] = {"desde": kms[0], "hasta": kms[-1], "valores": base_km + t["num"].pop("log_km") * kms}

    aporte = aporte_version(t, x)
    km_tipico = limpio.groupby(x["edad"])["km"].median().reindex(edades).interpolate()
    lineas = {}
    for ref, d in x.groupby("referencia"):
        filas = limpio.loc[d.index]
        comun = lambda col: d[col].mode().iloc[0]
        combustible = d["combustible"].value_counts()
        if "Gasolina" in combustible:  # con gasolina en la lista ya no hace falta la opción "No sé"
            combustible = combustible.drop("Sin especificar", errors="ignore")
        lineas.setdefault(d["marca"].iloc[0], {})[filas["linea"].mode().iloc[0]] = {
            "ref": ref, "n": len(d), "anios": [filas["anio"].min(), filas["anio"].max()],
            "version_tipica": float(aporte.loc[d.index].median()),
            "combustible": combustible.index[0],
            "combustibles": combustible.index.tolist(),
            "transmision": comun("transmision"),
            "hibrido": (d.loc[d["combustible"] == "Híbrido", "tipo_hibrido"].mode().tolist() or [None])[0],
        }
    return _redondear({
        "anio_referencia": ANIO_REFERENCIA, "margenes": margenes, "edad_viejo": edad_viejo, "km_tipico": km_tipico.tolist(),
        "regiones": REGION, "lineas": lineas, "anuncios": len(limpio),
        "test": {"n": resumen["test"], "error_mediano": resumen["test_modelo"]["error_mediano"],
                 "error_sin_version": resumen["test_sin_version"]["error_mediano"],
                 "cobertura": resumen["cobertura"]["total"]}, **t})
