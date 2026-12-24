# ¿Cuánto dice una foto sobre el precio de un carro?

El dataset propio de anuncios colombianos no tiene fotos, así que esta pregunta se responde con [DVM-CAR](https://deepvisualmarketing.github.io): anuncios reales de carros usados del Reino Unido, con foto y precio. Los precios están en libras y no se trasladan a Colombia. Lo que se busca es medir **cuánto aporta la imagen**, no tasar carros colombianos con este modelo.

![Error según el número de fotos y según los datos disponibles](../../reports/figures/precio_por_foto.png)

## Resultados

Conjunto de test: 6.153 fotos de carros que la red nunca vio. El error es la mediana de la diferencia entre el precio estimado y el publicado, en porcentaje.

### Solo con la foto

| Método | Error mediano | Error medio (MAE) |
|---|---|---|
| Precio mediano de todos los carros | 48,6 % | £10.657 |
| Red entrenada con 1.000 fotos | 28,3 % | £6.457 |
| Precio mediano del modelo (sin red, sabiendo el modelo) | 20,4 % | £4.541 |
| Red entrenada con 10.000 fotos | 19,6 % | £4.718 |
| **Red entrenada con 48.923 fotos** | **14,7 %** | **£3.505** |

Con todas las fotos, el 63 % de las estimaciones queda a menos del 20 % del precio publicado.

### Sumar la foto a los datos del carro

| Datos disponibles | Solo datos | Datos + foto | Reducción del MAE (IC 95 %) |
|---|---|---|---|
| Marca, año y km, sin el modelo | 21,3 % | 12,0 % | 40,9 % (38,4 a 43,2) |
| Marca, modelo, año, km, caja y combustible | 8,2 % | 7,8 % | 5,4 % (3,4 a 7,4) |
| Lo anterior más carrocería, color y motor | 7,3 % | 7,0 % | 4,3 % (2,4 a 6,1) |

**Conclusión:** la foto sirve sobre todo para reconocer qué carro es. Cuando la ficha ya dice el modelo, la foto aporta una mejora pequeña pero medible. Una explicación posible es que la foto muestra la versión o el equipamiento, pero este experimento no la comprueba.

## Cómo se hizo

- **Datos:** 61.827 fotos frontales; 61.166 quedan tras unirlas con su anuncio y dejar precios entre 500 y 250.000 libras.
- **Particiones:** 80/10/10. Las fotos del mismo anuncio, con la misma huella visual o con la misma ficha quedan siempre en la misma partición. Así un carro publicado dos veces no infla el resultado.
- **Red:** ViT-S/32 preentrenado en ImageNet-21k. Predice log(precio) y, como tareas auxiliares, el modelo y el año.
- **Comparación justa:** los dos correctores finales (con y sin foto) se ajustan con las mismas filas de validación y se miden en test.

## Limitaciones

- Las fotos vienen recortadas, de frente y sin fondo. Con fotos de celular el error puede ser mayor.
- La red falla más en carros viejos y baratos: 34 % de error por debajo de 3.000 libras, y tiende a sobrestimarlos.
- Solo se probó con modelos de carro que también están en entrenamiento. No se midió con modelos nunca vistos.
- El precio es el publicado, no el de venta.
- Cada red se entrenó una sola vez, con una semilla. Las de 1.000, 10.000 y 48.923 fotos usaron 15, 5 y 4 épocas.
- Las tareas auxiliares no mejoraron el resultado con 1.000 fotos (28,3 % con ellas, 27,6 % sin ellas). Con más fotos no se probó quitarlas.

## Reproducir

1. Descargar de [Figshare](https://figshare.com/articles/figure/DVM-CAR_Dataset/19586296/1) las fotos frontales (`Confirmed_fronts.zip`, 730 MB) y las tablas (`tables_V2.0.zip`, [versión 2](https://figshare.com/articles/figure/DVM-CAR_Dataset/19586296/2)), y descomprimirlas.
2. Ejecutar desde la raíz del repositorio:

```
pip install -r vision/precio_por_foto/requirements.txt
python vision/precio_por_foto/preparar.py --tablas RUTA_TABLAS --fotos RUTA/confirmed_fronts
python vision/precio_por_foto/entrenar.py --nombre completo
python vision/precio_por_foto/comparar.py --red completo
```

El entrenamiento completo tardó unos 50 minutos en 4 núcleos de CPU. Para las redes pequeñas: `--fotos 1000 --epocas 15` y `--fotos 10000 --epocas 5`. `particiones.csv.gz` guarda las particiones usadas en estos resultados.

## Licencia de los datos

DVM-CAR tiene licencia [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/): solo uso no comercial y con atribución. Las fotos no se incluyen en este repositorio. Referencia: Huang et al., [DVM-CAR: A large-scale automotive dataset for visual marketing research and applications](https://arxiv.org/abs/2109.00881).
