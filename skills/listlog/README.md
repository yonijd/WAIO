# listlog

Lista el contenido directo (solo primer nivel, sin entrar en subcarpetas) de un directorio en un reporte de texto con filas `TIPO | NOMBRE | BYTES | ELEMENTOS | MODIFICADO`.

## Parametros
- `ruta` (opcional): ruta relativa al directorio de trabajo (`workdir`) que se desea listar (por defecto `.`).

## Caracteristicas
- Conserva nombres completos y tamanos en bytes exactos.
- Informa cuantos elementos contiene cada carpeta.
- Marca con `?` lo que no se pudo leer y agrega un aviso al final.

## Ejemplo de uso (JSON)
```json
{
  "transaccion_id": "tx_ejemplo_listlog_20261208_001",
  "acciones": [
    {
      "comando": "listlog",
      "ruta": "."
    }
  ]
}
```

## Uso y recomendaciones
- Utiliza rutas relativas al directorio de trabajo (`workdir`) y evita rutas absolutas hardcodeadas o directorios protegidos.
