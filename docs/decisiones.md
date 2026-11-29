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
