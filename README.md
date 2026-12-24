# Tasador de carros usados en Colombia

**[Probar la app](https://thomasgiraldo.github.io/tasador-carros-co/app/)**: calcula el precio de tu carro y dice si un anuncio está caro o barato.

> **En construcción.** Este README se actualiza a medida que avanza el proyecto.

¿Cuánto vale mi carro, aquí y en este estado? Este proyecto estima el valor comercial de un carro usado en Colombia a partir de su referencia, año, kilometraje, región y **fotos del estado del vehículo**, y explica de dónde sale cada ajuste.

## Cómo funciona

El valor no sale de una caja negra, sino de tres piezas que se pueden explicar:

```
Valor estimado = Valor base × Ajuste por kilometraje y región × Ajuste por daños visibles
```

| Pieza | Qué responde | Datos | Técnica |
|---|---|---|---|
| **Valor base** | ¿Cuánto vale esta referencia y año en el mercado colombiano? | Guía de Valores de Fasecolda *(solicitud de acceso en trámite)* | Curvas de depreciación por marca y segmento |
| **Ajuste por km y región** | ¿Cuánto cambia el precio por kilometraje alto o por estar en la costa vs. el interior? | Dataset propio: anuncios reales recolectados a mano | Modelo de la desviación del precio respecto al valor base |
| **Ajuste por daños** | ¿Qué daños visibles tiene el carro y qué tan graves son? | Dataset público de daños con licencia CC BY 4.0 | Detección de objetos (YOLO) con transfer learning |

La app final recibe los datos del carro y sus fotos, y devuelve un **rango de precio** con el desglose de cada ajuste.

## Estado

| Fase | Estado |
|---|---|
| 0. Validar fuentes de datos | Hecha (ver [`docs/decisiones.md`](docs/decisiones.md)) |
| 1. Valor base (Fasecolda) | Esperando respuesta de Fasecolda |
| 2. Modelo de precio con km y región | Hecha: 2.441 anuncios limpios, error mediano de 7,2 % en test |
| 3. Detector de daños | En curso |
| 4. App | [Publicada](https://thomasgiraldo.github.io/tasador-carros-co/app/), sin el ajuste por daños |

## Resultados del modelo de precio

Mientras Fasecolda responde, el valor base también sale de los anuncios propios. El modelo es una regresión Ridge sobre el logaritmo del precio, así que cada dato (línea, año, kilometraje, ciudad) suma o resta un porcentaje que la app puede mostrar.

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

La matriz de confusión muestra dos problemas distintos: las abolladuras leves casi no se detectan (el modelo no las ve), y los rayones tienen muchos falsos positivos (marca reflejos o suciedad como rayón). Para el precio, el segundo es más grave: inventar un daño le baja el valor a un carro sano.

## Estructura

```
data/raw/          datos originales (no se suben al repo)
data/processed/    datos limpios (no se suben al repo)
notebooks/         una carpeta por fase: fase1_valor_base, fase2_km_region, fase3_detector_danos
src/               código reutilizable (limpieza, modelos, entrenamiento)
tests/             pruebas de la limpieza y de la app
vision/            detector de daños: configuración y pesos del modelo
app/               aplicación web
reports/figures/   gráficos que usa este README
docs/              decisiones del proyecto y su porqué
```

## Limitaciones conocidas

- Las fotos solo muestran daños **visibles** de carrocería, vidrios, farolas y llantas. El estado mecánico no se puede inferir de una foto.
- El modelo aprende precios **publicados**, no de cierre. Todavía no descuenta los daños.
- El dataset de anuncios es una muestra recolectada a mano, no el mercado completo.

## Fuentes de datos y licencias

- **Fasecolda**, Guía de Valores: uso sujeto a autorización. Los archivos originales no se redistribuyen en este repositorio.
- **Daños de vehículos**: [Car Damaged Severity Detection](https://universe.roboflow.com/car-damaged-detection-e66m0/car-damaged-severity-detection), Roboflow Universe, licencia CC BY 4.0.
- **Anuncios**: recolección manual de anuncios públicos, sin datos personales de los vendedores ni fotos de los anuncios.
