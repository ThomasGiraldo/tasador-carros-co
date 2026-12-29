# Tasador de carros usados en Colombia

**[Probar la app](https://thomasgiraldo.github.io/tasador-carros-co/app/)**: calcula el precio de tu carro y dice si un anuncio está caro o barato.

[![Captura de la app: precio estimado de un Mazda CX-30, su rango, el veredicto de un anuncio caro y el descuento por daños](reports/figures/app.png)](https://thomasgiraldo.github.io/tasador-carros-co/app/)

¿Cuánto vale mi carro, aquí y en este estado? Este proyecto estima el valor comercial de un carro usado en Colombia y explica de dónde sale cada peso. Aprende de 4.346 anuncios colombianos recolectados para el proyecto, no de un dataset de Kaggle.

- **Error mediano de 6,6 %** en anuncios que el modelo nunca vio, frente a 9,0 % de comparar con la mediana de la misma línea y año.
- **La explicación es el modelo mismo:** cada dato suma o resta un porcentaje, sin aproximaciones por encima.
- **Corre en el navegador**, sin servidor, y una prueba verifica que JavaScript y Python den el mismo precio.

La app también busca daños en las fotos del carro y descuenta lo que cuesta arreglarlos en Colombia, para que un precio bajo no parezca una ganga cuando no lo es. Las fotos se analizan en el dispositivo y no se envían a ningún lado.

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

La app recibe los datos del carro y devuelve un **rango de precio** con el desglose de cada ajuste. Los daños salen de las fotos o se agregan a mano, y siempre se pueden corregir.

## Estado

| Fase | Estado |
|---|---|
| 0. Validar fuentes de datos | Hecha (ver [`docs/decisiones.md`](docs/decisiones.md)) |
| 1. Valor base con Fasecolda | Esperando respuesta; mientras tanto sale de los anuncios propios |
| 2. Modelo de precio con km y región | Hecha: 4.346 anuncios limpios, error mediano de 6,6 % en test |
| 3. Detector de daños | Hecha: avisa el 66 % de los rayones y abolladuras grandes en test |
| 4. App | [Publicada](https://thomasgiraldo.github.io/tasador-carros-co/app/), con precio, daños en fotos y aviso de falsas gangas |

## Resultados del modelo de precio

El modelo es una regresión Ridge sobre el logaritmo del precio, así que cada dato (línea, año, kilometraje, ciudad) suma o resta un porcentaje que la app puede mostrar.

En **test** (488 anuncios que el modelo nunca vio), el error mediano es de **6,6 %**, frente a 9,0 % de la línea base (la mediana de la misma línea y año). El 91,2 % de las estimaciones queda a menos de 20 % del precio publicado, frente a 75,6 %.

El test sale solo de la primera muestra (2.441 anuncios limpios de 10 ciudades). Una segunda muestra de 1.905, buscada en las marcas y líneas con menos anuncios, se usa solo para entrenar. En 40 divisiones distintas baja el error mediano de 6,6 % a 6,4 % en total, y de 10,8 % a 8,8 % en las líneas que tenían menos de 5 anuncios.

La elección se hizo antes, con validación cruzada en train:

| Modelo | Error mediano | Error absoluto medio | A menos de 20 % |
|---|---|---|---|
| Mediana por referencia y año | 9,8 % | 16,8 M | 73,7 % |
| Ridge | 7,1 % | 9,9 M | 88,1 % |
| Extra Trees | 9,4 % | 13,0 M | 79,3 % |
| Gradient boosting | 10,1 % | 13,1 M | 78,8 % |
| Combinado (Ridge + árboles) | 7,9 % | 10,7 M | 85,3 % |

El error depende de cuántos otros anuncios hay de la línea. Por eso el rango es más ancho en las líneas con pocos anuncios, y también en carros de 15 años o más, cuyos precios son más dispersos. El rango busca cubrir el 80 % de los precios. Repitiendo la prueba con 40 divisiones distintas cubre en promedio el 83,1 % (82,2 % en los carros de 15 años o más).

| Otros anuncios de la línea | Casos en test | Error mediano en test | Precios dentro del rango (promedio de 40 pruebas) |
|---|---|---|---|
| Ninguno | 11 | 37,5 % | 86,9 % |
| 1 a 4 | 18 | 8,0 % | 86,8 % |
| 5 a 14 | 87 | 6,9 % | 84,1 % |
| 15 o más | 372 | 6,1 % | 82,5 % |

Si se escribe el precio que piden por un carro, la app lo compara con ese rango: por encima está caro, por debajo parece barato. Pero un precio bajo suele esconder algo, así que la app no lo llama ganga hasta que se revisen los daños: si arreglarlos explica el precio, lo dice.

**¿Importa la región?** Sí, pero poco. Efecto de cada ciudad frente al promedio, con el mismo carro y kilometraje:

| Ciudad | Efecto | Intervalo del 95 % |
|---|---|---|
| Bucaramanga | 2,6 % | 1,5 % a 3,9 % |
| Bogotá | 1,7 % | 0,9 % a 2,7 % |
| Manizales | 1,6 % | 0,4 % a 2,8 % |
| Pereira | 1,5 % | 0,5 % a 2,6 % |
| Medellín | 0,8 % | -0,2 % a 2,1 % |
| Armenia | 0,3 % | -1,0 % a 1,6 % |
| Cali | 0,1 % | -0,9 % a 1,0 % |
| Barranquilla | -0,7 % | -2,0 % a 0,3 % |
| Santa Marta | -3,3 % | -5,2 % a -1,1 % |
| Cartagena | -4,4 % | -5,7 % a -3,3 % |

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

El quinto experimento ([`03f`](notebooks/fase3_detector_danos/03f_detector_danos_mas_datos.ipynb)) agregó 814 fotos con daños pequeños y 800 de carros sanos, y subió la resolución a 960. Es el que usa la app. Se eligió por lo que más le sirve a quien compra: avisar los daños grandes sin inventarlos en carros sanos.

| Test, con el umbral de cada modelo | Segmentación (`03d`) | Final (`03f`) |
|---|---|---|
| Rayones grandes avisados (52) | 25,0 % | **73,1 %** |
| Abolladuras grandes avisadas (114) | 28,1 % | **62,3 %** |
| Carros sanos señalados, de otra fuente (300) | 4,0 % | 7,0 % |
| mAP50 global | 0,570 | 0,569 |

El mAP50 no cambia porque ese test no tiene carros sanos. Aun así, **se le escapa cerca de 1 de cada 3 daños grandes** y la mayoría de los pequeños, y no se ha probado con fotos de anuncios colombianos. Por eso la app nunca dice que un carro está sano: pide revisarlo.

![Daños encontrados en una foto, con la gravedad de cada uno para corregirla](reports/figures/app_fotos.png)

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
- El dataset de anuncios es una muestra, no el mercado completo. La segunda parte se buscó a propósito en líneas con pocos anuncios.
- La app solo tasa en 10 ciudades. Los anuncios de otras ciudades ayudan a entrenar, pero son muy pocos para estimar su efecto.

## Fuentes de datos y licencias

- **Fasecolda**, Guía de Valores: uso sujeto a autorización. Los archivos originales no se redistribuyen en este repositorio.
- **Daños de vehículos**: [Car Damaged Severity Detection](https://universe.roboflow.com/car-damaged-detection-e66m0/car-damaged-severity-detection), Roboflow Universe, licencia CC BY 4.0.
- **Más fotos de daños**: [Car Parts and Car Damages](https://www.kaggle.com/datasets/humansintheloop/car-parts-and-car-damages), Humans in the Loop, CC0. La foto de ejemplo de este README sale de ahí.
- **Carros sanos**: [Comprehensive Car Damage Detection](https://www.kaggle.com/datasets/samwash94/comprehensive-car-damage-detection), declarado CC0, pero muchas fotos llevan el logo de Encar. Se usaron para entrenar y no se redistribuyen.
- **Detector**: `app/detector.onnx` se entrenó a partir de YOLO11 de [Ultralytics](https://github.com/ultralytics/ultralytics), con licencia AGPL-3.0, y queda bajo esa misma licencia.
- **Fotos con precio**: [DVM-CAR](https://deepvisualmarketing.github.io), licencia CC BY-NC 4.0 (solo uso no comercial). No se redistribuyen las fotos y la app no usa ese modelo.
- **Anuncios**: Mercado Libre (transcritos a mano) y CarroYa, WCAR y Automax (leídos con un navegador automatizado, donde robots.txt lo permite). No incluyen datos personales de los vendedores ni fotos, y no se redistribuyen. Los términos de CarroYa limitan el uso a personal y no comercial, así que este proyecto es educativo y sin fines comerciales.
