# Tasador de carros usados en Colombia

**[Probar la app](https://thomasgiraldo.github.io/tasador-carros-co/app/)**: calcula el precio de tu carro y dice si un anuncio está caro o barato.

[![Captura de la app: precio estimado de un Mazda CX-30, su rango, el veredicto de un anuncio caro y el descuento por daños](reports/figures/app.png)](https://thomasgiraldo.github.io/tasador-carros-co/app/)

¿Cuánto vale mi carro, aquí y en este estado? Este proyecto estima el valor comercial de un carro usado en Colombia y explica de dónde sale cada peso. Usa 2.541 anuncios recolectados a mano en 10 ciudades, no un dataset de Kaggle.

- **Error mediano de 7,2 %** en anuncios que el modelo nunca vio, frente a 10,2 % de comparar con la mediana de la misma línea y año.
- **La explicación es el modelo mismo:** cada dato suma o resta un porcentaje, sin aproximaciones por encima.
- **Corre en el navegador**, sin servidor, y una prueba verifica que JavaScript y Python den el mismo precio.

La app también descuenta los daños que marque la persona, con costos de reparación publicados en Colombia. Detectarlos en las fotos está en construcción.

## Cómo funciona

El valor no sale de una caja negra, sino de tres piezas que se pueden explicar:

```
Valor estimado = Valor base × Ajuste por kilometraje y región - Costo de arreglar los daños visibles
```

| Pieza | Qué responde | Datos | Técnica |
|---|---|---|---|
| **Valor base** | ¿Cuánto vale esta línea y año en el mercado colombiano? | Anuncios propios. La Guía de Valores de Fasecolda se sumará si autorizan su uso | Regresión Ridge sobre log(precio) |
| **Ajuste por km y región** | ¿Cuánto cambia el precio por el kilometraje o la ciudad? | Anuncios propios | El mismo modelo |
| **Ajuste por daños** | ¿Qué daños visibles tiene el carro y cuánto cuesta arreglarlos? | Dataset público de daños (CC BY 4.0) y costos de reparación publicados | Segmentación con YOLO11 y tabla de costos |

La app recibe los datos del carro y devuelve un **rango de precio** con el desglose de cada ajuste. Los daños se agregan a mano; la versión final también los buscará en las fotos.

## Estado

| Fase | Estado |
|---|---|
| 0. Validar fuentes de datos | Hecha (ver [`docs/decisiones.md`](docs/decisiones.md)) |
| 1. Valor base con Fasecolda | Esperando respuesta; mientras tanto sale de los anuncios propios |
| 2. Modelo de precio con km y región | Hecha: 2.441 anuncios limpios, error mediano de 7,2 % en test |
| 3. Detector de daños | En curso: cuatro experimentos hechos, el quinto agrega fotos de carros sanos |
| 4. App | [Publicada](https://thomasgiraldo.github.io/tasador-carros-co/app/), con descuento por los daños que marca la persona. Falta conectar el detector |

## Resultados del modelo de precio

El modelo es una regresión Ridge sobre el logaritmo del precio, así que cada dato (línea, año, kilometraje, ciudad) suma o resta un porcentaje que la app puede mostrar.

En **test** (488 anuncios que el modelo nunca vio), el error mediano es de **7,2 %**, frente a 10,2 % de la línea base (la mediana de la misma línea y año). El 88,5 % de las estimaciones queda a menos de 20 % del precio publicado, frente a 73,2 %.

La elección se hizo antes, con validación cruzada en train:

| Modelo | Error mediano | Error absoluto medio | A menos de 20 % |
|---|---|---|---|
| Mediana por referencia y año | 10,3 % | 20,8 M | 71,7 % |
| Ridge | 6,7 % | 10,6 M | 90,8 % |
| Extra Trees | 8,9 % | 14,3 M | 79,8 % |
| Gradient boosting | 9,1 % | 14,0 M | 80,7 % |
| Combinado (Ridge + árboles) | 7,4 % | 11,8 M | 87,5 % |

El error depende de cuántos otros anuncios hay de la línea. Por eso el rango es más ancho en las líneas con pocos anuncios, y también en carros de 15 años o más, cuyos precios son más dispersos. El rango busca cubrir el 80 % de los precios. Repitiendo la prueba con 40 divisiones distintas cubre en promedio el 81,5 % (81,8 % en los carros de 15 años o más). En la división de test de arriba cubre el 75,4 %.

| Otros anuncios de la línea | Casos en test | Error mediano en test | Precios dentro del rango (promedio de 40 pruebas) |
|---|---|---|---|
| Ninguno | 21 | 30,1 % | 80,9 % |
| 1 a 4 | 68 | 10,5 % | 84,7 % |
| 5 a 14 | 105 | 6,3 % | 81,8 % |
| 15 o más | 294 | 6,8 % | 80,5 % |

Si se escribe el precio que piden por un carro, la app lo compara con ese rango: por encima está caro, por debajo está barato.

**¿Importa la región?** Sí, pero poco. Efecto de cada ciudad frente al promedio, con el mismo carro y kilometraje:

| Ciudad | Efecto | Intervalo del 95 % |
|---|---|---|
| Bucaramanga | 2,7 % | 1,4 % a 4,3 % |
| Bogotá | 2,5 % | 1,4 % a 3,8 % |
| Pereira | 1,8 % | 0,6 % a 2,8 % |
| Manizales | 0,8 % | -0,2 % a 2,0 % |
| Medellín | 0,4 % | -0,8 % a 1,8 % |
| Cali | 0,4 % | -0,5 % a 1,6 % |
| Barranquilla | 0,0 % | -1,0 % a 1,0 % |
| Armenia | -0,3 % | -1,8 % a 0,9 % |
| Santa Marta | -3,8 % | -5,4 % a -1,7 % |
| Cartagena | -4,4 % | -5,8 % a -3,2 % |

Cartagena y Santa Marta quedan por debajo del promedio, pero Barranquilla no, así que no es un efecto de toda la costa.

### Cómo correrlo

```
pip install -r requirements.txt
python -m src.entrenar      # compara modelos, evalúa y exporta app/modelo.js
python -m pytest            # incluye que la app dé el mismo precio que Python
```

La app es una página estática: se abre `app/index.html` en el navegador, sin servidor.

## ¿Y si se estima el precio desde la foto?

Se probó con 61.166 anuncios con foto del Reino Unido, porque los propios no tienen. La foto sola llega a 14,7 % de error mediano. Pero si ya se sabe qué carro es, agregarla baja el error apenas de 8,2 % a 7,8 %: la foto sirve sobre todo para reconocer el carro. Por eso la app calcula el precio con los datos y deja las fotos para los daños.

![Error según el número de fotos y según los datos disponibles](reports/figures/precio_por_foto.png)

El experimento completo está en [`vision/precio_por_foto`](vision/precio_por_foto/README.md).

## Cuánto descuenta cada daño

El descuento es lo que cuesta arreglar el daño, según 14 fuentes públicas (talleres, repuestos y revistas del sector). Depende del tipo de daño, de su gravedad y de si el carro es económico o de gama alta, y llega como máximo al 30 % del valor.

No se midió con ventas de carros golpeados, porque los anuncios no traen esa información: es una estimación. La tabla, las fuentes y los supuestos están en [`docs/descuento_danos.md`](docs/descuento_danos.md).

## Resultados del detector de daños

Evaluación en el conjunto de **test** (496 fotos que el modelo nunca vio). mAP50 mide qué tan bien encuentra y ubica cada daño (1 es perfecto).

| Modelo | mAP50 global | Notebook |
|---|---|---|
| Base: `yolo11n`, 50 épocas | 0,519 | [`03_detector_danos`](notebooks/fase3_detector_danos/03_detector_danos.ipynb) |

Por tipo de daño, el modelo base se divide en dos grupos:

| Daños con forma definida | mAP50 | Daños de superficie | mAP50 |
|---|---|---|---|
| Llanta pinchada | 0,94 | Abolladura severa | 0,52 |
| Vidrio roto | 0,80 | Abolladura moderada | 0,33 |
| Farola rota | 0,80 | Grieta en pieza | 0,25 |
| Espejo roto (solo 7 ejemplos) | 0,71 | Rayón | 0,23 |
| | | Abolladura leve | 0,09 |

Después se probaron un modelo más grande, unir las tres gravedades de abolladura y pasar a segmentación ([`03b`](notebooks/fase3_detector_danos/03b_detector_danos_yolo11s.ipynb), [`03c`](notebooks/fase3_detector_danos/03c_detector_danos_deformacion_unida.ipynb) y [`03d`](notebooks/fase3_detector_danos/03d_detector_danos_segmentacion.ipynb)). La detección de abolladuras se mantuvo entre 0,23 y 0,28 de mAP50, medida en validación, así que el límite parece estar en los datos. Se eligió la segmentación porque mide mejor el área del daño. El detalle está en [`docs/decisiones.md`](docs/decisiones.md).

La matriz de confusión del modelo base muestra dos problemas distintos: las abolladuras leves casi no se detectan (el modelo no las ve), y los rayones tienen muchos falsos positivos (marca reflejos o suciedad como rayón). Para el precio, el segundo es más grave: inventar un daño le baja el valor a un carro sano.

## Estructura

```
data/raw/          datos originales (no se suben al repo)
data/processed/    datos limpios (no se suben al repo)
notebooks/         una carpeta por fase: fase1_valor_base, fase2_km_region, fase3_detector_danos
src/               código reutilizable (limpieza, modelos, entrenamiento, costos de reparación)
tests/             pruebas de la limpieza y de la app
vision/            experimento de precio por foto
app/               aplicación web
reports/figures/   gráficos que usa este README
docs/              decisiones del proyecto y su porqué
```

## Limitaciones conocidas

- Las fotos solo muestran daños **visibles** de carrocería, vidrios, farolas y llantas. El estado mecánico no se puede inferir de una foto.
- El modelo aprende precios **publicados**, no de cierre. El descuento por daños es el costo de repararlos, no lo que baja el precio en ventas reales.
- El dataset de anuncios es una muestra recolectada a mano, no el mercado completo.

## Fuentes de datos y licencias

- **Fasecolda**, Guía de Valores: uso sujeto a autorización. Los archivos originales no se redistribuyen en este repositorio.
- **Daños de vehículos**: [Car Damaged Severity Detection](https://universe.roboflow.com/car-damaged-detection-e66m0/car-damaged-severity-detection), Roboflow Universe, licencia CC BY 4.0.
- **Fotos con precio**: [DVM-CAR](https://deepvisualmarketing.github.io), licencia CC BY-NC 4.0 (solo uso no comercial). No se redistribuyen las fotos y la app no usa ese modelo.
- **Anuncios**: recolección manual de anuncios públicos, sin datos personales de los vendedores ni fotos de los anuncios.
