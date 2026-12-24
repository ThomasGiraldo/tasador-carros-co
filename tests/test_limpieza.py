import pandas as pd

from src.limpieza import COLUMNAS, cargar, limpiar


def _anuncio(**cambios):
    base = {"Marca": "Mazda", "Línea": "3", "Versión": "2.0", "Año modelo": "2020",
            "Kilometraje": "50.000", "Precio (COP)": "80.000.000", "Ciudad": "Cali",
            "Departamento": "Valle", "Transmisión": "Mecánica", "Combustible": "Gasolina",
            "Tipo de vendedor": None, "Fuente": "Mercado Libre",
            "Fecha de recolección": "2026-11-30", "Notas": None, "Lote": "x"}
    assert set(base) == set(COLUMNAS)
    return base | cambios


def _limpiar(tmp_path, *filas):
    ruta = tmp_path / "a.csv"
    pd.DataFrame(filas).to_csv(ruta, index=False)
    return limpiar(cargar(ruta))


def test_puntos_de_miles(tmp_path):
    limpio, _ = _limpiar(tmp_path, _anuncio())
    assert limpio.loc[0, ["km", "precio"]].tolist() == [50_000, 80_000_000]


def test_exclusiones(tmp_path):
    limpio, fuera = _limpiar(
        tmp_path, _anuncio(), _anuncio(Kilometraje="10"), _anuncio(Notas="Taxi"),
        _anuncio(Combustible="Eléctrico"), _anuncio(Notas="Utilitario"))
    assert len(limpio) == 1
    assert set(fuera["motivo_exclusion"]) == {
        "Menos de 1.000 km", "Taxi o servicio público", "Eléctrico", "Utilitario"}


def test_duplicado_marcado_se_queda_uno(tmp_path):
    limpio, _ = _limpiar(
        tmp_path, _anuncio(Notas="Posible duplicado"),
        _anuncio(Notas="Posible duplicado", Kilometraje="51.000"))
    assert len(limpio) == 1


def test_tienda_y_blindado(tmp_path):
    limpio, _ = _limpiar(tmp_path, _anuncio(Notas="Tienda: Autos X. Blindado"))
    assert limpio.loc[0, "vendedor"] == "Concesionario"
    assert limpio.loc[0, "blindado"]
