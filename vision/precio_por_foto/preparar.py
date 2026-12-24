"""Une cada foto de DVM-CAR con el precio de su anuncio y crea las particiones.

Un mismo carro nunca queda en dos particiones: se agrupan las fotos que comparten
anuncio, huella visual o ficha (modelo, año, color, millas y motor).
"""
import argparse
import hashlib
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image


def leer(ruta):
    img = Image.open(ruta).convert("RGB").resize((256, 256), Image.BILINEAR)
    gris = np.asarray(img.convert("L").resize((9, 8), Image.BILINEAR), int)
    bits = (gris[:, 1:] > gris[:, :-1]).ravel()
    return np.asarray(img, np.uint8), "".join("1" if b else "0" for b in bits)


def agrupar(df, columnas):
    padre = list(range(len(df)))

    def raiz(i):
        while padre[i] != i:
            padre[i] = padre[padre[i]]
            i = padre[i]
        return i

    for col in columnas:
        for indices in df.groupby(col).indices.values():
            for j in indices[1:]:
                padre[raiz(j)] = raiz(indices[0])
    return [raiz(i) for i in range(len(df))]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tablas", required=True, help="carpeta con Ad_table.csv")
    ap.add_argument("--fotos", required=True, help="carpeta confirmed_fronts")
    ap.add_argument("--salida", default="data/processed/dvm")
    a = ap.parse_args()
    salida = Path(a.salida)
    salida.mkdir(parents=True, exist_ok=True)

    anuncios = pd.read_csv(Path(a.tablas) / "Ad_table.csv", low_memory=False)
    anuncios.columns = [c.strip() for c in anuncios.columns]
    filas = []
    for ruta in sorted(Path(a.fotos).rglob("*.jpg")):
        # marca$$modelo$$año$$color$$id_modelo$$id_anuncio$$imagen
        p = ruta.stem.split("$$")
        if len(p) == 7:
            filas.append((str(ruta), p[0], p[1], int(p[2]), p[3], f"{p[4]}$${p[5]}"))
    df = pd.DataFrame(filas, columns=["path", "maker", "model", "year", "color", "Adv_ID"])
    df = df.merge(anuncios.drop_duplicates("Adv_ID"), on="Adv_ID", how="left")
    df["price"] = pd.to_numeric(df["Price"], errors="coerce")
    df["miles"] = pd.to_numeric(df["Runned_Miles"], errors="coerce")
    total = len(df)
    df = df[df["price"].between(500, 250_000)].reset_index(drop=True)
    print(f"{total} fotos, {len(df)} con precio entre 500 y 250.000 libras")

    X = np.lib.format.open_memmap(salida / "X.npy", "w+", np.uint8, (len(df), 256, 256, 3))
    huellas = []
    with ProcessPoolExecutor() as ex:
        for i, (img, huella) in enumerate(ex.map(leer, df["path"], chunksize=128)):
            X[i] = img
            huellas.append(huella)
    df["huella"] = huellas
    # La ficha solo identifica un carro si está completa; con datos faltantes no agrupa
    cols = ["Genmodel_ID", "year", "color", "miles", "Engin_size"]
    ficha = pd.Series(["|".join(map(str, f)) for f in zip(*(df[c] for c in cols))], index=df.index)
    df["ficha"] = ficha.where(df[cols].notna().all(axis=1))
    df["group"] = agrupar(df, ["Adv_ID", "huella", "ficha"])
    guardadas = Path(__file__).with_name("particiones.csv.gz")
    if guardadas.exists():
        # Las mismas particiones de los resultados publicados
        df["split"] = df["Adv_ID"].map(pd.read_csv(guardadas).set_index("Adv_ID")["split"])
    else:
        r = df["group"].map(lambda g: int(hashlib.md5(str(g).encode()).hexdigest(), 16) % 100)
        df["split"] = np.where(r < 80, "train", np.where(r < 90, "val", "test"))
    assert df["split"].notna().all() and df.groupby("group")["split"].nunique().max() == 1
    print(df["split"].value_counts())
    df.to_parquet(salida / "d.parquet")


if __name__ == "__main__":
    main()
