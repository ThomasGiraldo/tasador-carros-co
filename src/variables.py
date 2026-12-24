"""Variables que usa el modelo de precio."""
import numpy as np
import pandas as pd

ANIO_REFERENCIA = 2027  # el año modelo más nuevo de la muestra

REGION = {
    "Barranquilla": "Caribe", "Cartagena": "Caribe", "Santa Marta": "Caribe",
    "Manizales": "Eje Cafetero", "Pereira": "Eje Cafetero", "Armenia": "Eje Cafetero",
    "Bogotá": "Bogotá", "Medellín": "Medellín", "Cali": "Cali", "Bucaramanga": "Bucaramanga",
}

# Nombres distintos para el mismo carro en la hoja de anuncios
ALIAS = {
    "kia tonic": "kia stonic", "suzuki spresso": "suzuki s-presso",
    "renault duster oroch": "renault oroch", "kia sportage fq": "kia sportage",
}

CATEGORICAS = ["marca", "referencia", "ciudad", "region", "transmision", "combustible",
               "tipo_hibrido", "vendedor"]
NUMERICAS = ["edad", "edad2", "log_km", "cilindraje", "traccion_4x4", "blindado"]


def referencia(marca, linea):
    return (marca + " " + linea.astype(str)).str.lower().str.strip().replace(ALIAS)


def construir(df):
    """Convierte los datos de un carro (o de muchos) en las variables del modelo."""
    x = pd.DataFrame(index=df.index)
    x["marca"] = df["marca"]
    # Sin distinguir mayúsculas: en la hoja hay "CX-30" y "Cx-30"
    x["referencia"] = referencia(df["marca"], df["linea"])
    # Las ciudades fuera de las 10 originales tienen muy pocos anuncios para un efecto propio
    x["ciudad"] = df["ciudad"].where(df["ciudad"].isin(REGION), "Otra")
    x["region"] = df["ciudad"].map(REGION).fillna("Otra")
    for col in ["transmision", "combustible", "tipo_hibrido", "vendedor"]:
        x[col] = df[col]

    edad = (ANIO_REFERENCIA - df["anio"]).clip(lower=0).astype(float)
    x["edad"] = edad
    x["edad2"] = edad ** 2
    x["log_km"] = np.log1p(df["km"].astype(float))
    version = df["version"].fillna("").str.lower()
    x["version"] = version
    x["cilindraje"] = pd.to_numeric(
        version.str.extract(r"(?<!\d)([0-8][.,]\d)(?!\d)")[0].str.replace(",", "."), errors="coerce")
    x["traccion_4x4"] = version.str.contains(r"4x4|4wd|awd|4matic|quattro|xdrive").astype(float)
    x["blindado"] = df["blindado"].astype(float)
    return x
