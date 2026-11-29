# Tasador de carros usados en Colombia

> 🚧 **En construcción.** Este README se actualiza a medida que avanza el proyecto.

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
| 0. Validar fuentes de datos | ✅ Hecha (ver [`docs/decisiones.md`](docs/decisiones.md)) |
| 1. Valor base (Fasecolda) | ⏳ Esperando respuesta de Fasecolda |
| 2. Ajuste por km y región | 🔄 Recolectando anuncios (meta: 400) |
| 3. Detector de daños | 🔄 En curso |
| 4. App | ⬜ Pendiente |

## Estructura

```
data/raw/          datos originales (no se suben al repo)
data/processed/    datos limpios (no se suben al repo)
notebooks/         análisis y entrenamiento, numerados en orden
src/               código reutilizable (limpieza, modelos)
vision/            detector de daños: configuración y pesos del modelo
app/               aplicación web
reports/figures/   gráficos que usa este README
docs/              decisiones del proyecto y su porqué
```

## Limitaciones conocidas

- Las fotos solo muestran daños **visibles** de carrocería, vidrios, farolas y llantas. El estado mecánico no se puede inferir de una foto.
- El dataset de anuncios es una muestra recolectada a mano, no el mercado completo.

## Fuentes de datos y licencias

- **Fasecolda**, Guía de Valores: uso sujeto a autorización. Los archivos originales no se redistribuyen en este repositorio.
- **Daños de vehículos**: [Car Damaged Severity Detection](https://universe.roboflow.com/car-damaged-detection-e66m0/car-damaged-severity-detection), Roboflow Universe, licencia CC BY 4.0.
- **Anuncios**: recolección manual de anuncios públicos, sin datos personales de los vendedores ni fotos de los anuncios.
