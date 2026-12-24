"""Compara modelos, evalúa el elegido en test y exporta el modelo para la app.

Uso: python -m src.entrenar
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd
from joblib import Parallel, delayed
from sklearn.base import clone
from sklearn.model_selection import GroupKFold, GroupShuffleSplit, cross_val_predict

from src.exportar import aporte_version, exportar, terminos
from src.limpieza import cargar, limpiar
from src.modelos import candidatos, ridge
from src.variables import REGION, construir, referencia

RAIZ = Path(__file__).resolve().parents[1]
CRUDO = RAIZ / "data" / "raw" / "anuncios_2026-11-30.csv"
NUEVOS = RAIZ / "data" / "raw" / "anuncios_nuevos_2026-12-24.csv"
COBERTURA = 0.80
TRAMOS = {"ninguno": (0, 1), "pocos": (1, 5), "medio": (5, 15), "muchos": (15, np.inf)}  # anuncios de la referencia
EDAD_VIEJO = 15  # desde esta edad los precios son más dispersos y el margen se calcula aparte
REPETICIONES = 40


def anuncios():
    """Une las dos muestras. La columna `original` marca la primera, que es la que se usa para evaluar."""
    a, b = limpiar(cargar(CRUDO))[0], limpiar(cargar(NUEVOS))[0]
    df = pd.concat([a.assign(original=True), b.assign(original=False)], ignore_index=True)
    # Un carro que ya estaba en la primera muestra no entra otra vez
    carro = pd.MultiIndex.from_arrays([referencia(df["marca"], df["linea"]), df["anio"], df["km"]])
    repetido = ~df["original"] & carro.isin(carro[df["original"]])
    return df[~repetido].reset_index(drop=True)


def dividir(original, grupos, semilla):
    """El test sale solo de la muestra original; los anuncios nuevos van siempre a train."""
    o = np.flatnonzero(original)
    tr, te = next(GroupShuffleSplit(1, test_size=0.2, random_state=semilla).split(o, groups=grupos.iloc[o]))
    return np.r_[o[tr], np.flatnonzero(~original)], o[te]


def metricas(real, log_pred):
    pred = np.exp(np.asarray(log_pred))
    real = np.asarray(real, dtype=float)
    err = np.abs(pred / real - 1)
    return {"error_mediano": np.median(err), "error_medio": err.mean(),
            "mae_millones": np.abs(pred - real).mean() / 1e6,
            "dentro_10": (err < 0.10).mean(), "dentro_20": (err < 0.20).mean()}


def validar(modelo, x, y, grupos):
    cv = GroupKFold(5, shuffle=True, random_state=0)
    return cross_val_predict(modelo, x, y, groups=grupos, cv=cv)


def tramo(n):
    return next(t for t, (a, b) in TRAMOS.items() if a <= n < b)


def soporte(x_train, x):
    """Anuncios de la misma referencia, sin contar el propio si está en x_train."""
    conteo = x["referencia"].map(x_train["referencia"].value_counts()).fillna(0)
    return (conteo - x.index.isin(x_train.index)).clip(lower=0)


def grupo_margen(n, edad):
    return n.map(tramo) + np.where(edad >= EDAD_VIEJO, "_viejo", "")


def margenes(residuos, n, edad):
    """Margen (en log) que cubre el 80 % de los errores, según los anuncios de la referencia y la edad.

    El cuantil lleva la corrección (n + 1) / n de predicción conforme para grupos pequeños.
    """
    abs_res, grupo = np.abs(residuos), grupo_margen(n, edad)
    return {k: float(np.quantile(r, min(1.0, COBERTURA * (len(r) + 1) / len(r))))
            for k, r in abs_res.groupby(grupo)}


def dentro_del_rango(xtr, ytr, gtr, xte, yte):
    """Calibra con train y dice, para cada anuncio de test, si su precio cae en el rango."""
    m = margenes(ytr - validar(ridge(), xtr, ytr, gtr), soporte(xtr, xtr), xtr["edad"])
    margen = grupo_margen(soporte(xtr, xte), xte["edad"]).map(m).fillna(max(m.values()))
    return np.abs(yte - ridge().fit(xtr, ytr).predict(xte)) <= margen


def _una_cobertura(x, y, grupos, original, semilla):
    tr, te = dividir(original, grupos, semilla)
    xtr, xte = x.iloc[tr], x.iloc[te]
    ok = dentro_del_rango(xtr, y.iloc[tr], grupos.iloc[tr], xte, y.iloc[te])
    n, viejo = soporte(xtr, xte).map(tramo), xte["edad"] >= EDAD_VIEJO
    return {"total": ok.mean(), "viejos": ok[viejo].mean(), "recientes": ok[~viejo].mean(),
            **{t: ok[n == t].mean() for t in TRAMOS}}


def cobertura_repetida(x, y, grupos, original):
    """Con una sola división la cobertura se mueve unos 2 puntos por azar: se promedian varias."""
    filas = Parallel(n_jobs=-1)(
        delayed(_una_cobertura)(x, y, grupos, original, 100 + i) for i in range(REPETICIONES))
    d = pd.DataFrame(filas)
    return {"repeticiones": REPETICIONES, "desviacion": d["total"].std(), **d.mean()}


def efecto_ciudad(x, y, grupos, ciudades, repeticiones=200):
    """Efecto de cada ciudad frente al promedio, con intervalo del 95 % por bootstrap."""
    rng, muestras = np.random.default_rng(0), []
    ejemplo = x.iloc[[0] * len(ciudades)].copy()
    ejemplo["ciudad"] = ciudades
    ejemplo["region"] = [x.loc[x["ciudad"] == c, "region"].iloc[0] for c in ciudades]
    for _ in range(repeticiones):
        i = rng.integers(0, len(x), len(x))
        p = clone(ridge()).fit(x.iloc[i], y.iloc[i]).predict(ejemplo)
        muestras.append(np.exp(p - p.mean()) - 1)
    m = np.array(muestras)
    return pd.DataFrame({"efecto": np.median(m, 0), "bajo": np.quantile(m, 0.025, 0),
                         "alto": np.quantile(m, 0.975, 0)}, index=ciudades).sort_values("efecto")


def main():
    limpio = anuncios()
    original = limpio["original"].to_numpy()
    x, y = construir(limpio), np.log(limpio["precio"])
    # El mismo carro publicado en dos ciudades no puede quedar en train y en test a la vez
    grupos = limpio.groupby(["marca", "linea", "anio", "km", "precio"]).ngroup()
    tr, te = dividir(original, grupos, 42)
    xtr, ytr, gtr, precio_te = x.iloc[tr], y.iloc[tr], grupos.iloc[tr], limpio["precio"].iloc[te]
    xte = x.iloc[te]

    tabla, oof = {}, {}
    for nombre, modelo in candidatos().items():
        oof[nombre] = validar(modelo, xtr, ytr, gtr)
        tabla[nombre] = metricas(np.exp(ytr), oof[nombre])
    print(pd.DataFrame(tabla).T.round(3).to_string())

    modelo = ridge().fit(xtr, ytr)
    pred = modelo.predict(xte)
    n_te = soporte(xtr, xte).map(tramo)
    ok = dentro_del_rango(xtr, ytr, gtr, xte, y.iloc[te])
    # Lo que hace la app si no se escribe la versión: usar la típica de la referencia
    t = terminos(modelo)
    tipica = aporte_version(t, xtr).groupby(xtr["referencia"]).median()
    conocida = xte["referencia"].isin(tipica.index).to_numpy()
    sin_version = (pred - aporte_version(t, xte) + xte["referencia"].map(tipica))[conocida]
    resumen = {
        "anuncios": len(limpio), "originales": int(original.sum()), "train": len(tr), "test": len(te),
        "validacion_cruzada": tabla,
        "test_modelo": metricas(precio_te, pred),
        "test_mediana_base": metricas(
            precio_te, candidatos()["Mediana por referencia y año"].fit(xtr, ytr).predict(xte)),
        "test_sin_version": {**metricas(precio_te[conocida], sin_version), "n": int(conocida.sum())},
        "cobertura_test": float(ok.mean()),
        "cobertura": cobertura_repetida(x, y, grupos, original),
        "por_soporte": {t: {**metricas(precio_te[n_te == t], pred[n_te == t]), "n": int((n_te == t).sum())}
                        for t in TRAMOS},
    }

    # Modelo final con todos los anuncios; los márgenes salen de validación cruzada
    oof_final = validar(ridge(), x, y, grupos)
    ciudades = sorted(REGION)
    efectos = efecto_ciudad(x, y, grupos, ciudades)
    resumen["efecto_ciudad"] = efectos.to_dict("index")
    datos = exportar(ridge().fit(x, y), x, limpio, margenes(y - oof_final, soporte(x, x), x["edad"]),
                     resumen, EDAD_VIEJO)

    (RAIZ / "app").mkdir(exist_ok=True)
    (RAIZ / "app" / "modelo.js").write_text(
        "const MODELO = " + json.dumps(datos, ensure_ascii=False, separators=(",", ":")) + ";\n"
        "if (typeof module !== 'undefined') module.exports = MODELO;\n", encoding="utf-8")
    (RAIZ / "reports" / "metricas.json").write_text(
        json.dumps(resumen, ensure_ascii=False, indent=2, default=float), encoding="utf-8")
    print(json.dumps({k: v for k, v in resumen.items() if k != "validacion_cruzada"},
                     ensure_ascii=False, indent=1, default=float))


if __name__ == "__main__":
    main()
