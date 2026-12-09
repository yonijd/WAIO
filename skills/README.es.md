# Skills de WAIO

En esta carpeta están las skills de WAIO: las que ya vienen de la versión 3.3 y las nuevas que se están curando o creando.

## Estado actual
- **Skills de la 3.3:** 14 skills que ya están en el release 3.3. Se conservan acá para tener el conjunto visible y seguir curándolas sin tocar el release.
- **Skills nuevas en trabajo:** `listlog` y `leer_github`, cada una con su `README.md` y ejemplos.

## Organización
- Cada skill vive en su propia carpeta, con su definición (`.json`) y su script (`.py`).
- En lo posible, cada skill incluye su propio `README.md` con parámetros, comportamiento y ejemplos JSON listos para ejecutar.
- Antes de que una skill nueva entre a una versión estable, se documenta su estado y sus pruebas.

## Cómo incorporar una skill
1. Descargá la carpeta de la skill desde este directorio `skills/`.
2. Copiala dentro de la carpeta `skills` de WAIO.
3. Activá WAIO en cualquier carpeta: hace el indexado automático y la agrega al `index.json`.
