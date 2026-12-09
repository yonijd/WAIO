# leer_github

Lee la estructura de una carpeta o descarga un archivo de un repositorio publico de GitHub en vivo (raw + fallback jsDelivr y listado via API), sin depender de caches web.

## Parametros
- `repo` (requerido): repositorio en formato `usuario/repo` (ej. `yonijd/umbral`).
- `ruta` (opcional): ruta relativa dentro del repo. Vacia o con `/` al final lista la carpeta; si es un archivo, obtiene su contenido.
- `rama` (opcional): rama del repositorio (por defecto `main`).
- `salida` (opcional): ruta relativa al directorio de trabajo (`workdir`) para guardar el resultado. Si no se indica, solo imprime la salida.

## Ejemplo de uso (JSON)
```json
{
  "transaccion_id": "tx_ejemplo_leer_github_20261208_001",
  "acciones": [
    {
      "comando": "leer_github",
      "repo": "yonijd/umbral",
      "ruta": "README.md",
      "rama": "main"
    }
  ]
}
```

## Uso y recomendaciones
- Usa siempre rutas relativas al `workdir` en lugar de rutas absolutas fijas de equipo o carpetas restringidas.
- Requiere `WAIO_WORKDIR` definida cuando se utiliza `salida` relativa.
