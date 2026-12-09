# Skills de WAIO

Carpeta destinada a incorporar las skills nuevas o auditadas desarrolladas para WAIO, ya sean definitivas o en etapa de prueba.

## Estado de las carpetas en este directorio
- **Skills nuevas incorporadas en este envio:** `listlog` y `leer_github` (cada una con su `README.md` y ejemplos de uso).
- **Skills ya presentes en el release 3.3:** el resto de las carpetas corresponden a skills ya incluidas en la version `3.3` de WAIO. Se conservan aqui para mantener el conjunto visible sin duplicar cambios ni dejar directorios vacios.

## Organizacion y convenciones
- Cada skill reside en su propia subcarpeta con su archivo de definicion (`.json`) y su script (`.py`).
- En lo posible, cada skill incluye su propio `README.md` detallando parametros, comportamiento, recomendaciones (como evitar rutas absolutas hardcodeadas o directorios restringidos) y ejemplos JSON listos para ejecutar.
- Antes de integrar una skill nueva al flujo estable, se documenta su estado y pruebas realizadas.

## Como incorporar una skill
1. Descarga la carpeta de la skill desde este directorio `skills/`.
2. Copia la carpeta dentro de la carpeta `skills` ubicada en el directorio de WAIO (ejemplo conceptual: `<usuario>/.waio/skills`, sin rutas fijas hardcodeadas).
3. Activa WAIO en cualquier carpeta de trabajo: se realizara el indexado automatico y se agregara al `index.json` para poder usarla.
