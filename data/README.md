# Datos

Los archivos de datos no se suben al repositorio (ver `.gitignore`). Están en Google Drive, en `MyDrive/tasador-carros-co/data/`, con la misma estructura de carpetas que aquí. Los notebooks corren en Colab y los leen desde Drive.

```
data/
├── raw/         anuncios tal como se recolectaron
└── processed/   anuncios limpios, listos para el modelo
```

## raw/anuncios_2026-11-30.csv

2.541 anuncios de carros usados publicados en Mercado Libre Colombia, recolectados entre el 29 y el 30 de noviembre de 2026.

**Cómo se recolectaron.** Navegación manual por los resultados, con los mismos filtros en todas las ciudades (usado, orden "Más relevantes"). En cada ciudad: gasolina automática, 2 páginas; gasolina mecánica, 2; diésel, 1; híbrido, 1. Los datos de cada tarjeta se pasaron a una hoja de cálculo. Ninguna página se recorrió de forma automática.

**Ciudades.** Bogotá, Medellín, Cali, Barranquilla, Cartagena, Santa Marta, Bucaramanga, Manizales, Pereira y Armenia. Cartagena y Santa Marta tienen menos anuncios porque son mercados más pequeños.

**Qué no se guardó.** Enlaces, nombres, teléfonos, placas y fotos de los anuncios.

| Columna | Descripción |
|---|---|
| Marca, Línea, Versión | Identificación del carro, con nombres normalizados |
| Año, Km, Precio | Año modelo, kilometraje y precio publicado en COP |
| Ciudad, Departamento | Ubicación del anuncio |
| Transmisión, Combustible | Vacío si el anuncio no lo indica |
| Tipo de vendedor | "Concesionario" o vacío |
| Fuente, Fecha | Mercado Libre y fecha de recolección |
| Notas | Blindaje, tipo de híbrido, utilitario, taxi, posibles duplicados y datos por verificar |
| Lote | Ciudad-Combustible-Caja-página |

La limpieza está en `notebooks/fase2_km_region/01_limpieza_anuncios.ipynb`.
