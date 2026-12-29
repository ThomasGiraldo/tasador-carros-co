# Cuánto baja el precio por cada daño

El descuento es lo que cuesta arreglar el daño en Colombia. Es una **estimación**: no hay datos públicos de cuánto baja el precio de venta por cada daño, y los anuncios del proyecto no lo dicen.

## Tabla

Costo medio en pesos, con el rango bajo a alto entre paréntesis, en millones. El porcentaje es el costo medio sobre el precio de referencia de la gama.

| Daño | Económica (40 M) | Media (90 M) | Alta (200 M) | Respaldo |
|---|---|---|---|---|
| Farola rota | 0,95 (0,50 a 1,70), 2,4 % | 2,20 (1,20 a 3,80), 2,4 % | 5,10 (3,00 a 9,80), 2,5 % | bueno |
| Espejo roto | 0,50 (0,20 a 1,30), 1,2 % | 1,10 (0,50 a 2,00), 1,2 % | 2,50 (1,20 a 3,80), 1,2 % | bueno |
| Vidrio roto | 0,40 (0,30 a 1,60), 1,0 % | 0,78 (0,40 a 1,80), 0,9 % | 1,80 (0,75 a 5,20), 0,9 % | bueno |
| Llanta pinchada | 0,28 (0,17 a 0,45), 0,7 % | 0,45 (0,22 a 0,70), 0,5 % | 0,90 (0,60 a 2,00), 0,4 % | medio |
| Pieza agrietada | 0,70 (0,35 a 1,60), 1,8 % | 1,00 (0,45 a 2,30), 1,1 % | 1,50 (0,65 a 3,50), 0,8 % | medio |
| Rayón leve | 0,15 (0,10 a 0,25), 0,4 % | 0,20 (0,12 a 0,30), 0,2 % | 0,30 (0,15 a 0,50), 0,1 % | medio |
| Rayón moderado | 0,30 (0,20 a 0,45), 0,8 % | 0,40 (0,25 a 0,50), 0,4 % | 0,50 (0,35 a 0,80), 0,2 % | medio |
| Rayón severo | 0,50 (0,35 a 0,80), 1,2 % | 0,70 (0,45 a 1,20), 0,8 % | 1,00 (0,65 a 1,50), 0,5 % | medio |
| Abolladura leve | 0,20 (0,15 a 0,40), 0,5 % | 0,30 (0,15 a 0,50), 0,3 % | 0,40 (0,20 a 0,80), 0,2 % | medio |
| Abolladura moderada | 0,80 (0,40 a 1,30), 2,0 % | 1,10 (0,60 a 2,00), 1,2 % | 1,50 (0,80 a 2,50), 0,8 % | medio |
| Abolladura severa | 2,20 (1,20 a 4,50), 5,5 % | 3,20 (1,60 a 5,00), 3,6 % | 5,00 (2,50 a 8,00), 2,5 % | medio |

**Respaldo bueno:** hay precios de esa pieza en varias fuentes. **Respaldo medio:** los rangos publicados son de talleres o tiendas y no separan por gama, así que el reparto entre gamas es criterio propio.

## Reglas

| Regla | Valor | De dónde sale |
|---|---|---|
| Gama | Hasta 60 M económica, hasta 135 M media, más de 135 M alta | Criterio propio |
| Costo entre gamas | Se interpola entre 40, 90 y 200 M | Evita que un carro de 61 M descuente mucho más que uno de 59 M |
| Gravedad de abolladura | Cortes en 4,5 % y 17,6 % del área de la foto | Punto medio (geométrico) entre las medianas del dataset: 2 %, 10 % y 31 % |
| Gravedad corregida | La que elija la persona manda sobre el área | Una foto de lejos hace ver leve un golpe fuerte |
| Gravedad de rayón | Cortes en 1 % y 5 % del área | **Supuesto**: el dataset no trae gravedad de rayones |
| Varias fotos | Por cada clase cuenta la foto donde más cuesta | No se puede saber si es el mismo daño, y es peor inventar un daño que omitirlo |
| Daños que se tocan | Entre rayón, abolladura y pieza agrietada cuenta el más caro | Pintar la pieza arregla los dos |
| Tope | 30 % del valor | **Supuesto**: por encima hace falta un peritaje, no una foto |

El tope queda por encima de las dos referencias encontradas en Colombia, que tampoco citan un estudio: [Delta Cars](https://deltacars.com.co/cuanto-valor-pierde-tu-carro-por-un-mal-golpe-guia-de-reventa-en-bogota/) habla de hasta 20 % por un golpe mal arreglado y [Avaluos.ai](https://avaluos.ai/blog/como-saber-el-precio-de-un-carro-usado) de más de 15 % entre un carro cuidado y uno golpeado.

## Cómo se armó cada costo

- **Repuestos originales (CESVI).** Las cestas dan precios sin IVA ni descuentos. Se sumó 19 % de IVA y se actualizaron con el IPC: 1,62 desde diciembre de 2018 y 1,12 desde finales de 2024. El factor encadena la inflación anual del DANE; las cifras de 2024, 2025 y 2026 se verificaron, las de 2019 a 2023 son las oficiales conocidas y no se volvieron a consultar. CESVI advierte que sus cestas no son un estudio de mercado.
- **Bajo, medio y alto.** El bajo suele ser un repuesto homologado o el taller más barato. El alto suele ser la pieza original o el concesionario. El medio es criterio propio dentro de ese rango.
- **Farola.** Los originales actualizados van de 0,8 a 1,7 M en hatchbacks pequeños, 2,2 M en un Arkana y 7,3 M en un Equinox EV. El promedio por marca va de 0,8 M en Renault a 5,1 M en Toyota y 9,8 M en BMW.
- **Espejo.** Original actualizado: de 0,4 a 1,3 M en hatchbacks, 1,25 M en el Arkana y 3,8 M en el Equinox EV.
- **Vidrio.** Panorámico instalado: 350.000 a 380.000 en Picanto, Aveo y Sandero, y 780.000 en CX-30 con sensor. El alto es el original. No se encontraron precios de vidrios laterales, así que se usa el del panorámico.
- **Llanta.** Una llanta nueva con montaje. Si solo hay que despincharla, cuesta mucho menos.
- **Pieza agrietada.** Se toma un bumper, la pieza plástica más común.
- **Abolladura severa.** El alto es cambiar una puerta y pintarla. No incluye daño de chasis, que una foto no muestra (C3 Care lo estima entre 1,5 y 5 M o más).

No se usaron precios de Mercado Libre, por la misma razón que en el resto del proyecto. Se descartaron dos tiendas de espejos (La Casa del Renault y Santoni) porque parecen ser argentinas.

## Limitaciones

- El descuento real se negocia, y puede ser mayor o menor que el arreglo.
- El área depende de qué tan cerca se tomó la foto: un rayón fotografiado de cerca parece grave.
- Los precios de los anuncios ya incluyen el desgaste normal, así que descontar un rayón leve en un carro viejo puede contarlo dos veces.
- Quedarse con una sola foto por clase subestima los carros golpeados por varios lados.
- Si un rayón toca una abolladura en una foto y sale solo en otra, se cobra aparte.
- Casi todos los daños sueltos valen menos que el error mediano del modelo de precio (7,2 %). Un rayón cambia poco el valor; varios golpes sí.

## Fuentes

- [CESVI, cesta básica de hatchbacks](https://www.revistaautocrash.com/wp-content/uploads/2018/12/CESTA_BASICA_COMPARATIVA_ED.52.pdf) (2018-12)
- [CESVI, Autocrash 74 (JMEV 2 y BYD Yuan Up)](https://www.revistaautocrash.com/wp-content/uploads/2024/10/Autocrash-Ed-74.pdf) (2024-09-01)
- [CESVI, Autocrash 75 (Renault Arkana y Chevrolet Equinox EV)](https://www.revistaautocrash.com/wp-content/uploads/2024/12/Autocrash-Edicion-75-.pdf) (2024-11-05)
- [El Espectador, costo promedio de farolas por marca](https://www.elespectador.com/autos/esto-es-lo-que-debe-saber-sobre-la-reparacion-de-farolas-en-un-carro/) (2024-11-07)
- [Pitts, pintar una parte del carro](https://pitts.app/es/blog/cuanto-cuesta-pintar-una-parte-del-carro-en-2026-y-por-que-los-rayones-pequenos-salen-caros-si-los-dejas) (2026-02-18)
- [C3 Care, latonería y pintura en Bogotá](https://www.c3carecarcenter.com/blog/latoneria-y-pintura-bogota-precios/) (2025-09-16)
- [C3 Care, reparación de golpes menores](https://www.c3carecarcenter.com/blog/reparacion-de-golpes-menores/) (2025-12-23)
- [C3 Care, pintar un parachoques](https://www.c3carecarcenter.com/blog/cuanto-cuesta-pintar-un-parachoques/) (2025-12-23)
- [C3 Care, robo de autopartes en Bogotá](https://www.c3carecarcenter.com/blog/micro-robo-autopartes-bogota-calles/) (2026-04-16)
- [C3 Care, espejo de Chevrolet Sail](https://www.c3carecarcenter.com/blog/precio-espejo-retrovisor-chevrolet-sail/) (2025-11-11)
- [C3 Care, cambio de llantas en Bogotá](https://www.c3carecarcenter.com/blog/cuanto-cuesta-cambio-de-llantas-bogota/) (2026-01-20)
- [Parabrisas y Polarizados, Medellín](https://parabrisasypolarizados.com/cambio-parabrisas-medellin/) (2026)
- [Parabrisas Medellín](https://parabrisasmedellin.com/) (2025-08-14)
- [Batericars, precios desde por rin](https://www.batericars.co/llantas/rin-16/) (consultado 2026-12-24)

## Uso

Los costos están en `src/descuentos.py`. `python -m src.descuentos` escribe `app/descuentos.js`, `app/danos.js` calcula el descuento y `node --test tests/danos.test.js` lo prueba.
