"""La app en JavaScript tiene que dar el mismo precio que el modelo en Python."""
import json
import shutil
import subprocess

import numpy as np
import pytest

from src.entrenar import CRUDO, NUEVOS, RAIZ, anuncios as cargar_anuncios
from src.modelos import ridge
from src.variables import REGION, construir

pytestmark = pytest.mark.skipif(
    not CRUDO.exists() or not NUEVOS.exists() or not shutil.which("node"), reason="requiere los anuncios y node")

GUION = """
const m = require(process.argv[1] + '/modelo.js'), {tasar} = require(process.argv[1] + '/tasador.js');
const carros = JSON.parse(require('fs').readFileSync(0));
console.log(JSON.stringify(carros.map(c => c.modo === 'km'
  ? [5000, 20000, 60000, 120000, 250000].map(km => tasar(m, {...c, km}).valor) : tasar(m, c).valor)));
"""


@pytest.fixture(scope="module")
def anuncios():
    limpio = cargar_anuncios()
    x = construir(limpio)
    return limpio, x, ridge().fit(x, np.log(limpio["precio"]))


def _carros(limpio, x):
    lineas = limpio.groupby(x["referencia"])["linea"].agg(lambda s: s.mode().iloc[0])
    return [{"marca": f.marca, "linea": lineas[r], "anio": int(f.anio), "km": int(f.km),
             "ciudad": f.ciudad if f.ciudad in REGION else "Bogotá", "version": f.version, "transmision": f.transmision,
             "combustible": f.combustible, "tipoHibrido": f.tipo_hibrido,
             "vendedor": f.vendedor, "blindado": bool(f.blindado)}
            for f, r in zip(limpio.itertuples(), x["referencia"])]


def _node(carros):
    r = subprocess.run(["node", "-e", GUION, str(RAIZ / "app")], input=json.dumps(carros),
                       capture_output=True, text=True, check=True)
    return np.array(json.loads(r.stdout))


def test_mismo_precio_que_python(anuncios):
    limpio, x, modelo = anuncios
    # Fuera de las 10 ciudades la app no tasa, y sin cilindraje usa la versión típica
    comparable = (x["version"].str.contains(r"[0-8][.,]\d") & (x["ciudad"] != "Otra")).to_numpy()
    js, py = _node(_carros(limpio, x)), np.exp(modelo.predict(x))
    np.testing.assert_allclose(js[comparable], py[comparable], rtol=0.003)


def test_mas_kilometraje_nunca_sube_el_precio(anuncios):
    limpio, x, _ = anuncios
    precios = _node([c | {"modo": "km"} for c in _carros(limpio, x)[::20]])
    assert (np.diff(precios, axis=1) < 0).all()


def _js(expresion):
    guion = f"const t = require({json.dumps(str(RAIZ / 'app' / 'tasador.js'))}); console.log(JSON.stringify({expresion}))"
    return json.loads(subprocess.run(["node", "-e", guion], capture_output=True, text=True, check=True).stdout)


@pytest.mark.parametrize("pedido, esperado", [(80, "barato"), (90, "normal"), (110, "normal"), (121, "caro")])
def test_veredicto(pedido, esperado):
    assert _js(f"t.comparar({{bajo: 85, valor: 100, alto: 120}}, {pedido}).veredicto") == esperado


@pytest.mark.parametrize("pedido, con_danos, revisado, esperado", [
    (80, False, False, "por_revisar"),  # sin revisar no se llama barato
    (80, False, True, "barato"),
    (80, True, False, "falsa_ganga"),  # los daños explican el precio
    (60, True, False, "por_confirmar"),  # lo visto en fotos no basta para llamarlo barato
    (60, True, True, "barato_con_danos"),
    (100, False, False, "normal"), (121, False, False, "caro"), (111, True, False, "caro")])
def test_no_llama_ganga_a_un_carro_con_danos(pedido, con_danos, revisado, esperado):
    sano = "{bajo: 85, valor: 100, alto: 120}"
    r = "{bajo: 70, valor: 88, alto: 110}" if con_danos else sano
    opciones = json.dumps({"conDanos": con_danos, "revisado": revisado})
    assert _js(f"t.juzgar({sano}, {r}, {pedido}, {opciones}).veredicto") == esperado


@pytest.mark.parametrize("texto, pesos", [
    ("95", 95_000_000), ("95,5", 95_500_000), ("95 millones", 95_000_000),
    ("$ 95.000.000", 95_000_000), ("95000000", 95_000_000), ("120.500.000", 120_500_000), ("", 0)])
def test_leer_precio(texto, pesos):
    assert _js(f"t.leerPrecio({json.dumps(texto)})") == pesos


def test_rango_separa_carros_viejos(anuncios):
    m = _js(f"require({json.dumps(str(RAIZ / 'app' / 'modelo.js'))}).margenes")
    assert m["muchos_viejo"] > m["muchos"]


def test_descuento_por_danos():
    """Las pruebas del descuento están en JavaScript, como el cálculo."""
    r = subprocess.run(["node", "--test", str(RAIZ / "tests" / "danos.test.js")], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout


def test_tabla_de_descuentos_al_dia():
    from src.descuentos import TABLA
    assert _js(f"require({json.dumps(str(RAIZ / 'app' / 'descuentos.js'))})") == json.loads(json.dumps(TABLA))
