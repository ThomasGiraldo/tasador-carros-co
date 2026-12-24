"""Limpieza de los anuncios. Mismas reglas que notebooks/fase2_km_region/01_limpieza_anuncios.ipynb."""
import numpy as np
import pandas as pd

COLUMNAS = {
    "Marca": "marca", "Línea": "linea", "Versión": "version", "Año modelo": "anio",
    "Kilometraje": "km", "Precio (COP)": "precio", "Ciudad": "ciudad",
    "Departamento": "departamento", "Transmisión": "transmision",
    "Combustible": "combustible", "Tipo de vendedor": "vendedor", "Fuente": "fuente",
    "Fecha de recolección": "fecha", "Notas": "notas", "Lote": "lote",
}
# Títulos cortados: juntan carros de precios muy distintos
LINEAS_AMBIGUAS = {("BMW", "M"), ("BMW", "i"), ("Mercedes-Benz", "AMG"), ("Mitsubishi", "Wagon")}
CLAVES_DUPLICADO = ["marca", "linea", "anio", "ciudad"]


def cargar(ruta):
    df = pd.read_csv(ruta, dtype=str).rename(columns=COLUMNAS)
    df = df.drop(columns=["Enlace del anuncio"], errors="ignore")
    for col in ["anio", "km", "precio"]:
        df[col] = pd.to_numeric(df[col].str.replace(r"[^0-9]", "", regex=True), errors="coerce")
    df["vendedor"] = df["vendedor"].fillna("Sin especificar")
    df["notas"] = df["notas"].fillna("")
    df["version"] = df["version"].fillna("")
    return df


def _tipo_hibrido(df, n):
    tipo = np.select(
        [n.str.contains("phev|enchufable"), n.str.contains("e-power|en serie"),
         n.str.contains("mhev|híbrido ligero")],
        ["PHEV", "Serie", "MHEV"], default="No aplica")
    tipo = pd.Series(tipo, index=df.index)
    return tipo.mask((df["combustible"] == "Híbrido") & (tipo == "No aplica"), "HEV")


def _casi_igual(a, b, tolerancia=0.10):
    return abs(a - b) <= tolerancia * max(a, b, 1)


def _segundas_copias(df):
    """De cada grupo de anuncios marcados como duplicados, los que sobran."""
    quitar, anterior = [], None
    for idx, fila in df.sort_values(CLAVES_DUPLICADO + ["km"]).iterrows():
        if (anterior is not None
                and all(fila[c] == anterior[c] for c in CLAVES_DUPLICADO)
                and _casi_igual(fila["km"], anterior["km"])
                and _casi_igual(fila["precio"], anterior["precio"])):
            quitar.append(idx)
        else:
            anterior = fila
    return quitar


def limpiar(df):
    """Devuelve (limpio, excluidos). Los excluidos llevan la columna motivo_exclusion."""
    df = df.copy()
    n = df["notas"].str.lower()
    df["blindado"] = n.str.contains("blind")
    df["por_verificar"] = n.str.contains("verificar|se-g suele|el título dice")
    df["tipo_hibrido"] = _tipo_hibrido(df, n)
    marcado = n.str.contains("duplicad")
    taxi = n.str.contains("taxi|servicio público")

    tienda = n.str.contains("tienda:")
    df.loc[tienda, "vendedor"] = "Concesionario"
    df["notas"] = df["notas"].str.replace(r"Tienda:[^.;]*[.;]?\s*", "", regex=True).str.strip()
    n = df["notas"].str.lower()
    df["transmision"] = df["transmision"].fillna("Sin especificar")
    df["combustible"] = df["combustible"].fillna("Sin especificar")

    reglas = {
        "Eléctrico": df["combustible"].str.contains("léctric", na=False),
        "Fuera de la ciudad": n.str.contains("ubicado fuera"),
        "Utilitario": n.str.contains("utilitario|estacas|carga|panel|versión comercial|cuadriciclo"),
        "Taxi o servicio público": taxi,
        "Menos de 1.000 km": df["km"] < 1000,
        "Línea ambigua": pd.Series(
            [c in LINEAS_AMBIGUAS for c in zip(df["marca"], df["linea"])], index=df.index),
        "Dato dudoso": n.str.contains("posible error|parecen errados|colección|clásico"),
    }
    df["motivo_exclusion"] = np.select(list(reglas.values()), list(reglas), default="")

    vigentes = df["motivo_exclusion"] == ""
    df.loc[_segundas_copias(df[marcado & vigentes]), "motivo_exclusion"] = "Duplicado"
    vigentes = df["motivo_exclusion"] == ""
    iguales = ["marca", "linea", "version", "anio", "km", "precio", "ciudad"]
    exactos = df[vigentes].duplicated(subset=iguales)
    df.loc[exactos[exactos].index, "motivo_exclusion"] = "Duplicado"

    limpio = df[df["motivo_exclusion"] == ""].drop(columns="motivo_exclusion")
    return limpio.reset_index(drop=True), df[df["motivo_exclusion"] != ""].reset_index(drop=True)
