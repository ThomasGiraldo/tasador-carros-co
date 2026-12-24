"""¿Cuánto mejora la predicción del precio al sumar la foto a los datos del carro?

1. Un modelo de datos (gradient boosting) se entrena con train.
2. Dos correctores idénticos se ajustan en val: uno ve solo los datos y el otro
   también la predicción de la red. Reciben las mismas filas, así que la diferencia
   entre ambos en test se debe a la foto.
3. El intervalo del 95 % sale de un bootstrap por carro.
"""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor

FICHAS = {
    "Completa (más carrocería, color y motor)": ["maker", "modelo", "anio", "km", "Gearbox", "Fuel_type",
                                                "anio_anuncio", "Bodytype", "color", "motor"],
    "Básica (marca, modelo, año, km, caja, combustible)": ["maker", "modelo", "anio", "km", "Gearbox",
                                                          "Fuel_type", "anio_anuncio"],
    "Sin modelo (marca, año, km)": ["maker", "anio", "km", "anio_anuncio"],
}


def resumen(real, log_pred):
    pred = np.exp(log_pred)
    rel = np.abs(real - pred) / real
    return {"MAE": np.abs(real - pred).mean(), "MdAPE": np.median(rel) * 100, "MAPE": rel.mean() * 100}


def corregir(X, base, y, val, test):
    preds = []
    for semilla in range(3):
        m = HistGradientBoostingRegressor(max_iter=150, learning_rate=0.04, max_leaf_nodes=8,
                                          min_samples_leaf=40, random_state=semilla)
        preds.append(m.fit(X[val], y[val] - base[val]).predict(X[test]))
    return base[test] + np.mean(preds, axis=0)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--datos", default="data/processed/dvm")
    ap.add_argument("--red", default="completo", help="nombre usado en entrenar.py")
    a = ap.parse_args()
    datos = Path(a.datos)
    df = pd.read_parquet(datos / "d.parquet")
    y = np.log(df["price"].to_numpy())
    train, val, test = (np.where(df["split"] == s)[0] for s in ["train", "val", "test"])

    foto = np.full(len(df), np.nan)
    foto[val] = np.load(datos / f"pred_{a.red}_val.npy")
    foto[test] = np.load(datos / f"pred_{a.red}_test.npy")

    Z = pd.DataFrame({"anio": df["year"], "km": df["miles"], "anio_anuncio": df["Adv_year"],
                      "motor": pd.to_numeric(df["Engin_size"].str.replace("L", ""), errors="coerce")}).astype(float)
    for c in ["maker", "Bodytype", "Gearbox", "Fuel_type", "color"]:
        Z[c] = pd.factorize(df[c])[0].astype(float)
    # Precio medio del modelo, calculado solo con train
    medias = pd.Series(y[train]).groupby(df["Genmodel_ID"].to_numpy()[train]).mean()
    Z["modelo"] = medias.reindex(df["Genmodel_ID"]).to_numpy()

    real = df["price"].to_numpy()[test]
    grupos, inv = np.unique(df["group"].to_numpy()[test], return_inverse=True)
    rng = np.random.default_rng(0)
    filas = [{"entrada": "Solo la foto", **resumen(real, foto[test])}]
    for nombre, cols in FICHAS.items():
        X = Z[cols].to_numpy()
        base = HistGradientBoostingRegressor(max_iter=400, learning_rate=0.06, early_stopping=True,
                                             random_state=0).fit(X[train], y[train]).predict(X)
        sin = corregir(np.c_[X, base], base, y, val, test)
        con = corregir(np.c_[X, base, foto, foto - base], base, y, val, test)
        e0, e1 = np.abs(real - np.exp(sin)), np.abs(real - np.exp(con))
        dif, tot = np.bincount(inv, e0 - e1), np.bincount(inv, e0)
        muestras = [rng.integers(0, len(grupos), len(grupos)) for _ in range(1000)]
        ic = np.percentile([dif[k].sum() / tot[k].sum() * 100 for k in muestras], [2.5, 97.5])
        filas.append({"entrada": nombre, **resumen(real, sin)})
        filas.append({"entrada": nombre + " + foto", **resumen(real, con),
                      "mejora_MAE_%": (1 - e1.mean() / e0.mean()) * 100, "ic_inf": ic[0], "ic_sup": ic[1]})
    tabla = pd.DataFrame(filas)
    tabla.to_csv(datos / f"comparacion_{a.red}.csv", index=False)
    print(tabla.round(1).to_string(index=False))


if __name__ == "__main__":
    main()
