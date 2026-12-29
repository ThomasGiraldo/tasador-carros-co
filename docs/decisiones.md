# Bitácora de decisiones

Registro de las decisiones del proyecto y por qué se tomaron. Sirve para entender el proyecto y para explicarlo en una entrevista.

## 2026-11-28 · Por qué no Craigslist (Kaggle)

El primer intento usó el dataset de Craigslist de EE. UU. Se descartó como proyecto principal: es uno de los datasets más usados en portafolios, y el mercado de EE. UU. no responde la pregunta que interesa (el mercado colombiano). El trabajo hecho queda como práctica.

## 2026-11-28 · Por qué no la API de Mercado Libre

Mercado Libre cerró la búsqueda pública de su API para terceros, y sus términos para desarrolladores limitan el uso del contenido a integraciones con su propio sitio. Tampoco se hace scraping de Mercado Libre ni TuCarro: va contra sus términos.

## 2026-11-28 · Valor base: Fasecolda

La Guía de Valores de Fasecolda es la referencia que usan las aseguradoras en Colombia. El portal público ya no ofrece la descarga completa (quedó en un módulo para aseguradoras), así que se pidió acceso para uso académico por el formulario de contacto. Hay un repositorio en GitHub con la guía extraída, pero se obtuvo con un token sacado de las herramientas del navegador, así que no se usa.

**Plan B** si no responden: consultar a mano en el portal unas 50-80 referencias populares, según lo que permitan sus términos de uso.

## 2026-11-28 · Ajuste por km y región: dataset propio

Ninguna fuente abierta tiene precio, kilometraje y ciudad de carros usados en Colombia. Se recolectan a mano unos 400 anuncios públicos, con variedad de regiones a propósito (costa, Eje Cafetero, Bogotá, Medellín, Cali). No se guardan datos personales ni fotos de los anuncios.

## 2026-11-28 · Daños: Roboflow (CC BY 4.0) en lugar de CarDD

CarDD es el dataset académico de mejor calidad (4.000 imágenes, 6 tipos de daño), pero exige permiso previo de sus autores y prohíbe redistribuirlo, lo que complica una demo pública. Se usa "Car Damaged Severity Detection" de Roboflow Universe (CC BY 4.0), que además separa la gravedad (leve, moderado, severo), justo lo que necesita el ajuste de precio.

## 2026-11-29 · Protocolo de recolección de anuncios

La recolección se estandarizó para que todas las ciudades sean comparables:

- **Fuente:** resultados de búsqueda de Mercado Libre, capturados en pantalla y transcritos. No se recorre el sitio de forma automática.
- **Ciudades (10):** Barranquilla, Cartagena, Santa Marta (Caribe); Manizales, Pereira, Armenia (Eje Cafetero); Bogotá; Medellín; Cali; Bucaramanga.
- **Categorías por ciudad:** gasolina automática (2 páginas), gasolina mecánica (2 páginas), diésel (1 página) e híbrido (1 página). Gas y eléctrico no se recolectan porque hay muy pocos anuncios.
- **Filtros fijos:** usado, sin el filtro de dueño directo, orden "Más relevantes".
- **Lote:** cada anuncio guarda la búsqueda de la que salió (ciudad-combustible-caja-página), para rastrearlo y detectar duplicados entre búsquedas.
- **Tamaño:** entre 1.500 y 2.000 anuncios como techo. Alcanza para medir el efecto de región, caja y combustible, y sigue siendo un muestreo para un estudio, no una copia del sitio.

Consecuencias que hay que tener en cuenta en el análisis:

- La muestra está **balanceada a propósito** (el mismo número de automáticos y mecánicos por ciudad), así que no refleja la proporción real del mercado. Sirve para medir efectos, no para describir el mercado.
- "Más relevantes" prioriza anuncios destacados, muchas veces de concesionarios. Puede sesgar los precios hacia arriba.
- Una primera tanda de prueba (47 anuncios de Manizales sin filtro de combustible) se descartó por no cumplir el estándar.

## 2026-11-29 · Detector de daños: un modelo más grande no mejora

Experimento 03b: `yolo11s` (9,4 M parámetros, 100 épocas) frente al modelo base `yolo11n` (2,6 M parámetros, 50 épocas), comparados en validación.

| | Base (yolo11n) | yolo11s |
|---|---|---|
| mAP50 | 0,513 | 0,523 |
| Precisión | 0,574 | 0,581 |
| Recall | 0,505 | 0,480 |

Con 3,6 veces más parámetros y el doble de épocas, la mejora es de un punto, dentro del ruido. Las clases difíciles siguen igual: abolladura leve (0,07), grieta en pieza (0,17), abolladura moderada (0,23), rayón (0,29). La única subida grande (espejo roto, de 0,81 a 0,95) no es confiable: solo hay 4 ejemplos en validación.

**Conclusión:** el límite no es la capacidad del modelo sino los datos. Las tres gravedades de abolladura las definió a ojo quien etiquetó el dataset, y la matriz de confusión ya mostraba que el modelo las confunde entre sí o no las ve. El siguiente experimento cambia el problema, no el modelo. Se mantiene `yolo11n`: es igual de bueno, tres veces más liviano y más rápido para la app.

## 2026-11-29 · Detector de daños: unir las gravedades de abolladura

Experimento 03c. Hipótesis: las gravedades de abolladura (leve, moderada, severa) están etiquetadas de forma inconsistente.

Al revisar las etiquetas, la hipótesis se descartó en parte. El tamaño del daño separa bien las gravedades (medianas de 2 %, 10 % y 31 % de la foto), así que quien etiquetó siguió un criterio bastante consistente. Las abolladuras leves fallan por ser pequeñas y sutiles.

Al unir las tres gravedades en una clase y reentrenar `yolo11n` con los mismos parámetros:

| | Base (tres gravedades, ponderadas) | Clase unida |
|---|---|---|
| mAP50 | 0,232 | 0,275 |
| Recall | 0,214 | 0,277 |

**Decisión:** se usa el modelo de clases unidas, y la gravedad se calcula aparte con el área del daño. Es más simple y más explicable en la app. El detector queda en pausa para avanzar con el modelo de precios. Si se retoma, la opción con mejor justificación es segmentación (`yolo11n-seg`): 624 de 625 abolladuras en train ya están etiquetadas como polígonos.

## 2026-11-29 · Detector de daños: segmentación en vez de cuadros

Experimento 03d. Todas las etiquetas del dataset son polígonos (salvo una), así que se probó `yolo11n-seg`, que aprende el contorno del daño, con las mismas clases y parámetros del 03c.

| | Detector 03c | Segmentación |
|---|---|---|
| mAP50 abolladura (cuadro) | 0,275 | 0,277 |
| Recall abolladura | 0,277 | 0,305 |
| mAP50 abolladura (máscara) | - | 0,263 |

La detección no cambia. La medición sí: una abolladura ocupa en promedio el 62 % de su cuadro, así que medir con cuadros sobreestima el daño. En las predicciones, los choques fuertes se detectan bien y los daños sutiles (pliegues finos, carros oscuros) se escapan.

**Decisión:** se usa el modelo de segmentación para la app. En cuatro experimentos la detección de abolladuras se movió entre 0,23 y 0,28, lo que apunta a un límite de los datos y no del modelo. El detector queda en pausa para avanzar con el modelo de precios. Si se retoma: segmentación con `imgsz=960` para daños pequeños, y RT-DETR como comparación de arquitectura.

## 2026-11-30 · Recolección de anuncios: cierre en 2.541

La meta inicial era 3.000 anuncios de Mercado Libre en 10 ciudades. El protocolo fue el mismo en todas: gasolina automática 2 páginas, gasolina mecánica 2, diésel 1 e híbrido 1. En Cartagena y Santa Marta salieron menos anuncios porque son mercados pequeños. Cuando los anuncios de la ciudad se acaban, Mercado Libre rellena con otras ciudades, sobre todo Bogotá, y algunos de esos ya estaban en la hoja. Esos anuncios de relleno no se cargaron.

Se evaluó completar con más páginas de Bogotá y Medellín, o con otra ciudad de la costa. Se descartó San Andrés porque es puerto libre y sus precios no se forman como en el continente.

**Decisión:** la recolección se cierra en 2.541 anuncios. El total no es el límite del modelo; lo que pesa son las líneas con pocos anuncios, y eso se resuelve en el modelado, agrupando por segmento o usando Fasecolda como valor base. Si la evaluación muestra errores altos en una ciudad o segmento, se recolecta solo eso.

## 2026-12-23 · Modelo de precio: Ridge en vez de árboles

Se compararon cinco modelos con validación cruzada de 5 partes. Ridge ganó (6,7 % de error mediano) a Extra Trees (8,9 %), a gradient boosting (9,1 %) y a combinarlos. Con 2.441 anuncios y casi 290 líneas distintas hay pocos datos por línea, y sirve más un modelo que comparte la información de marca, edad y kilometraje entre todas.

Además es aditivo en log(precio), así que la explicación de la app es el modelo mismo y no una aproximación.

- **Límite de la comparación:** los parámetros de Ridge se ajustaron en validación cruzada; los de los árboles se dejaron en valores razonables. Con más ajuste la distancia podría bajar.
- **Sin esperar a Fasecolda:** el valor base sale de los anuncios. Si la guía llega, entra como una variable más.
- **Anuncios repetidos:** el mismo carro publicado en dos ciudades queda siempre del mismo lado de la división, para no inflar los resultados.
- **Se quitó km por año de edad:** hacía que en carros casi nuevos más kilómetros subieran el precio. Hay una prueba que lo vigila.

## 2026-12-23 · App: página estática

El modelo se exporta a un archivo de coeficientes y el navegador hace la cuenta. No necesita servidor, así que se puede publicar gratis en GitHub Pages. Una prueba compara el precio de JavaScript con el de Python. `app/modelo.js` contiene coeficientes y conteos por línea, no anuncios.

## 2026-12-23 · Rango de precio: margen aparte para carros viejos

En la división de test el rango cubría el 75 % de los precios y no el 80 % buscado. Antes de ensancharlo se repitió la prueba con 40 divisiones: el promedio era 81 %, así que esa división había salido desfavorable. Ensanchar todo el rango para corregirla habría sido ajustarse al test.

El promedio sí escondía un problema: en carros de 15 años o más solo cubría el 61 %, y en líneas sin otros anuncios el 51 %. Ahora esos grupos tienen su propio margen. La cobertura sube a 81,8 % y 80,9 %, con un ancho promedio casi igual, y la total queda en 81,5 %. En la división de test original sigue en 75,4 %.

## 2026-12-23 · Caro o barato

La app compara el precio pedido con el rango. Como el rango cubre cerca del 80 % de los precios, más o menos uno de cada diez anuncios sale caro y uno de cada diez barato. Un precio bajo no se presenta como una ganga: puede reflejar daños que el modelo no ve.

## 2026-12-23 · Cuánto aporta la foto al precio

Los anuncios propios no tienen fotos, así que se usó DVM-CAR (Reino Unido, 61.166 fotos frontales con precio, CC BY-NC 4.0) para medir el aporte de la imagen.

| | Error mediano |
|---|---|
| Solo foto, 1.000 fotos de entrenamiento | 28,3 % |
| Solo foto, 48.923 fotos | 14,7 % |
| Datos básicos con modelo | 8,2 % |
| Datos básicos con modelo + foto | 7,8 % |

Con pocas fotos la red no sirve; con muchas supera a conocer el precio mediano del modelo (20,4 %). Pero si la ficha ya trae el modelo, la foto solo reduce el error medio un 5,4 % (IC 95 %: 3,4 a 7,4).

**Decisión:** el precio de la app sale de los datos del carro. La foto no se usa para fijar el precio: puede servir para reconocer el modelo y para detectar daños. Detalle en `vision/precio_por_foto/README.md`.

## 2026-12-24 · Daños: se descuenta el costo de reparación

Los anuncios propios no dicen si el carro está golpeado, así que el modelo no puede aprender cuánto baja el precio por un daño. En su lugar se resta lo que cuesta arreglarlo, con precios publicados. La tabla, las fuentes y los supuestos sin fuente (como el tope del 30 %) están en `descuento_danos.md`.

- **Funciona sin el detector:** la persona puede agregar los daños a mano. Cuando el detector esté listo, los que encuentre en las fotos se sumarán a la misma lista y se podrán quitar, porque se equivoca.
- **El rango se ensancha:** al rango del precio se le suma la incertidumbre del costo del arreglo.
- **Las fotos no salen del dispositivo:** `app/detector.js` está hecho para correr el modelo en el navegador. La sección de fotos queda oculta hasta que haya un modelo entrenado.

## 2026-12-24 · Más anuncios para las líneas con pocos datos

El error se concentraba en las líneas con menos de 5 anuncios. Se agregaron 1.905 anuncios limpios de CarroYa, WCAR y Automax, buscados sobre todo en esas líneas. Mercado Libre y TuCarro siguen sin recorrerse de forma automática, por sus términos.

Antes de usarlos se midió su efecto en 40 divisiones, siempre con test de la muestra original:

| | Sin los nuevos | Con los nuevos |
|---|---|---|
| Error mediano | 6,6 % | 6,4 % |
| Error medio | 9,4 % | 8,8 % |
| Error mediano, líneas con menos de 5 anuncios originales | 10,8 % | 8,8 % |
| Precios dentro del rango | 81,6 % | 83,4 % |

El error mediano bajó en 28 de las 40 divisiones y el medio en 37. La mejora total es pequeña porque las líneas comunes ya estaban bien cubiertas. En la división de test del README pasa de 7,2 % a 6,6 %, más que el promedio, así que parte de esa diferencia es azar.

- **Un mismo nivel de precio:** se probó una variable para la fuente del anuncio y no ayudó, así que no se agregó.
- **Combustible sin dato (768 anuncios):** queda como "Sin especificar", igual que la caja, en vez de adivinarlo.
- **Otras ciudades:** entran como "Otra" y la app no las ofrece.
- **Líneas ambiguas:** se excluyen "BMW M", "BMW i", "Mercedes-Benz AMG" y "Mitsubishi Wagon", que son títulos cortados y juntan carros muy distintos.
- **Uso no comercial:** los términos de CarroYa solo permiten el uso personal y no comercial. Si la app llegara a venderse o a tener publicidad, hay que quitar esos anuncios y volver a entrenar.

## 2026-12-26 · Una ganga se confirma revisando los daños

El uso más importante de las fotos es que un carro barato no engañe por un daño grande. Por eso la app compara el precio pedido dos veces, sin daños y con daños:

| Precio pedido | Daños | La app dice |
|---|---|---|
| Por debajo del rango | Sin revisar | Parece barato, falta revisar daños |
| Por debajo del rango | Marcados, y explican el precio | No es una ganga: tiene daños |
| Por debajo del rango | Marcados, y no alcanzan a explicarlo | Barato incluso con los daños |
| Por debajo del rango | La persona confirma que no hay | Está barato |

Que el detector no encuentre nada en las fotos no cuenta como revisado, porque se le escapan daños.

## 2026-12-29 · El detector entra a la app

Se conectó el modelo `mas_960` del notebook 03f, con umbral 0,29. Corre en el navegador con ONNX. En la foto de prueba da las mismas 7 detecciones que Python, con diferencias de confianza de menos de 0,01.

- **La gravedad la confirma la persona.** En la foto de prueba, un costado muy golpeado ocupaba menos del 1 % de la imagen y salía como "abolladura leve". Con esa gravedad, un carro golpeado seguía pareciendo barato. Ahora cada daño se puede corregir.
- **Lo visto en fotos no alcanza para decir "barato".** Si el precio está por debajo del rango y hay daños en las fotos, la app dice "Parece barato, pero vi daños" hasta que la persona confirme la lista. Si no encuentra ninguno, sigue pidiendo revisar.
- **Cuadros repetidos:** dos de la misma clase que coinciden más del 50 % cuentan como un solo daño.
- **Peso:** la primera foto descarga unos 16 MB, entre el modelo y el motor. Las siguientes tardan cerca de 1 segundo en un computador.
