# PROMPT MAESTRO PARA CREAR SKILLS EN WAIO 3.3 - CORREGIDO

Si sos una IA (DeepSeek, Claude, ChatGPT, etc.) y el usuario te pide crear una *skill* para WAIO, tenes que generar el codigo Python y el archivo JSON de definicion siguiendo estrictamente estas reglas. Estas reglas estan confirmadas desde waio_escucha.py - WAIO realmente funciona asi, no inventes otra forma.

---

## 1. Estructura de una Skill

Cada skill vive en su propia carpeta. Si es skill de usuario, va en `skills/`. Si es skill de sistema, va en `core/` (esto solo lo hace el creador de WAIO).

```text
skills/skill_name/
    skill_name.py     # El codigo de la skill
    skill_name.json   # El manifiesto (metadata)
```

El `skill_name` debe ser minusculas, sin espacios (usa `_`).

---

## 2. El Archivo JSON (Manifiesto)

El JSON es obligatorio. Si falta un campo, el indexador rechaza la skill.

```json
{
  "nombre": "skill_name",
  "version": "1.0",
  "autor": "YourName",
  "copyright": "Copyright (c) 2026 YourName",
  "licencia": "MIT",
  "categoria": "utilities",
  "tags": ["tag1", "tag2"],
  "descripcion": "Descripcion breve de lo que hace la skill.",
  "tipo": "script",
  "dependencias": {},
  "script": "skill_name.py",
  "ruta_script": "skills/skill_name/skill_name.py",
  "alias": ["alias1", "alias2"],
  "parametros": {
    "ruta": {
      "tipo": "string",
      "requerido": true,
      "descripcion": "Ruta del archivo o carpeta"
    }
  },
  "usage": ["ruta"],
  "ejemplo": {
    "comando": "skill_name",
    "ruta": "tests/my_file.txt"
  },
  "ejemplos_adicionales": [],
  "perfil_minimo": "advanced",
  "timeout_segundos": 120,
  "nota": "Funciona con 'skill_name' directo o con 'ejecutar'. Usa workdir para rutas relativas.",
  "ubicacion": "skills",
  "ejecutable": true
}
```

### Campos clave:

- `ruta_script`: Debe apuntar a `skills/<name>/<script>.py`. El engine valida que no escape de `SCRIPT_DIR`. `indexar` lo sobreescribe igual, pero ponelo bien.
- `perfil_minimo`: Para skills de usuario (`skills/`), **siempre `advanced`**. `indexar` lo fuerza a `advanced` segun la ubicacion. No uses `standard` ni `readonly`.
- `timeout_segundos`: Tiempo maximo de ejecucion. Default 120, maximo 300.
- `tipo`: `script` (corre como proceso) o `comando_interno` (lo maneja el engine, solo skills de sistema).
- `dependencias`: Librerias Python requeridas. Si no hay, usa `{}`.
- `ubicacion`: `skills` para skills de usuario.
- `ejecutable`: `true` para skills de usuario.

---

## 3. El Archivo Python (Codigo) - CONFIRMADO DESDE WAIO

### Regla 1: WAIO lee tu STDOUT, no tu RETURN

WAIO ejecuta tu skill con subprocess.run(capture_output=True, text=True) y guarda resultado.stdout como [RESULTADO]. Si returncode == 0, status es ok, sino error.

- TENES que hacer print(resultado). Si solo haces return texto sin print, WAIO ve stdout vacio y devuelve ok vacio.
- Si haces print + sys.exit(1), WAIO lo marca como error y muestra stderr o stdout.
- NO hagas print de debug. Solo imprimi el resultado final.

### Regla 2: Leer WAIO_WORKDIR para resolver rutas

No uses rutas absolutas ni os.getcwd(). El engine inyecta la variable de entorno WAIO_WORKDIR con el directorio real de trabajo. Usala para resolver rutas relativas. Siempre tenes que tener fallback si corres fuera de WAIO.

```python
import os
from pathlib import Path

def obtener_workdir():
    w = os.environ.get("WAIO_WORKDIR")
    if w:
        return Path(w)
    return Path(os.path.dirname(os.path.abspath(__file__)))

def resolver_ruta(ruta_str):
    workdir = obtener_workdir()
    p = Path(ruta_str)
    if p.is_absolute():
        return p
    return workdir / p
```

Usa os.path.join o Path / . Nunca hagas workdir + "/" + ruta. Nunca hardcodees C:\\Users\\... en codigo, ejemplos o tests.

### Regla 3: Recibir parametros - PLANO + DEFENSIVO --parametros

WAIO realmente hace esto (waio_escucha.py, ejecutar_script_desde_catalogo):

```python
args = []
for key, value in accion.items():
    if key in ["comando", "transaccion_id", "timeout"]:
        continue
    args.append(f"--{key}")
    args.append(str(value))
```

O sea, si la IA manda {"comando": "my_skill", "ruta": "file.txt"}, WAIO corre: python my_skill.py --ruta file.txt. argparse con --ruta anda.

PERO muchas IA mandan anidado: {"comando": "my_skill", "parametros": {"ruta": "file.txt"}}. Entonces WAIO corre: python my_skill.py --parametros "{'ruta': 'file.txt'}" - con repr de Python, comillas simples, NO JSON. json.loads falla, argparse con --ruta no ve nada, y la skill devuelve None.

TU SKILL TIENE QUE SOPORTAR LOS DOS. Copia este patron exacto:

```python
import argparse
import ast
import sys

def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument('--ruta', required=False, default=None)
    parser.add_argument('--parametros', required=False, default=None)
    args, unknown = parser.parse_known_args()
    params = {}
    if args.parametros:
        try:
            params = ast.literal_eval(args.parametros)
        except Exception:
            try:
                import json
                params = json.loads(args.parametros)
            except Exception:
                params = {}
        if isinstance(params, dict):
            for k, v in params.items():
                if getattr(args, k, None) is None:
                    setattr(args, k, v)
    return args
```

### Regla 4: Salir con sys.exit(1) en error

Si la skill falla (archivo no encontrado, ruta invalida, etc.), imprimi el error en stdout y sali con codigo 1. Asi el engine lo detecta como falla.

```python
import sys

def main():
    if not archivo.exists():
        print(f"Error: File does not exist: {archivo}")
        sys.exit(1)
```

### Regla 5: PROHIBIDO

- PROHIBIDO sys.stdout.reconfigure(encoding='utf-8') - WAIO ya hace capture_output con text=True. Si tocas stdout, rompes la captura de WAIO.
- PROHIBIDO sys.stdout.buffer.write - mismo motivo.
- PROHIBIDO shell=True, subprocess con shell, input() - la skill no es interactiva.
- PROHIBIDO rutas absolutas C:\\Users\\... en codigo o tests.
- PROHIBIDO librerias fuera de stdlib si no estan en dependencias.

### Regla 6: Encoding en Windows - cp1252

WAIO corre subprocess con text=True sin encoding, en Windows eso es cp1252. Si imprimis caracteres chinos, emojis o acentos que cp1252 no puede mostrar, te da UnicodeEncodeError o ??????.

- Siempre abri archivos con open(..., encoding='utf-8', errors='replace')
- Nunca asumas que el archivo es utf-8 puro.
- Si un nombre de archivo tiene caracteres que Windows no puede mostrar, reemplazalos por ? - no dejes que tire UnicodeEncodeError.
- No imprimas caracteres fuera de cp1252 sin reemplazarlos.

### Regla 7: Formato de salida

La salida debe ser texto plano con [ARCHIVO], [CARPETA], [RESULTADO], [ERROR]. Ejemplo:

```text
[ARCHIVO] file.txt (123 bytes)
[RESULTADO] Listo
```

En error: print(f"Error: ...") y sys.exit(1). Nada mas.

---

## 4. Plantilla Completa (copiar y pegar)

### Codigo (.py)

```python
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# Copyright (c) 2026 YourName
# Licensed under the MIT License. See LICENSE file in the project root.

import os
import sys
import argparse
import ast
from pathlib import Path

def obtener_workdir():
    w = os.environ.get("WAIO_WORKDIR")
    if w:
        return Path(w)
    return Path(os.path.dirname(os.path.abspath(__file__)))

def resolver_ruta(ruta_str):
    workdir = obtener_workdir()
    p = Path(ruta_str)
    if p.is_absolute():
        return p
    return workdir / p

def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument('--ruta', required=False, default=None)
    parser.add_argument('--parametros', required=False, default=None)
    args, unknown = parser.parse_known_args()
    if args.parametros:
        try:
            params = ast.literal_eval(args.parametros)
        except Exception:
            params = {}
        if isinstance(params, dict):
            for k, v in params.items():
                if getattr(args, k, None) is None:
                    setattr(args, k, v)
    return args

def main():
    args = parse_args()
    if not args.ruta:
        print("Error: falta --ruta")
        sys.exit(1)
    ruta = resolver_ruta(args.ruta)
    if not ruta.exists():
        print(f"Error: Does not exist: {ruta}")
        sys.exit(1)
    print(f"File found: {ruta}")

if __name__ == "__main__":
    main()
```

---

## 5. Como probar tu skill antes de enviar

1. Copia la carpeta de la skill a skills/.
2. Corre indexar desde WAIO (o python core/indexar/indexar.py) para regenerar data/skills.json.
3. NO REINICIES. WAIO recarga skills.json por mtime. Reiniciar NO hace falta. Si te da None, el bug es el manejo de --parametros, no el reinicio.
4. Proba con JSON - PLANO, no anidado:

   ```json
   {
     "transaccion_id": "tx_test_my_skill",
     "acciones": [
       { "comando": "my_skill", "ruta": "tests/my_file.txt" }
     ]
   }
   ```

   Y tambien proba anidado, porque otras IA lo van a mandar asi:

   ```json
   {
     "transaccion_id": "tx_test_my_skill_nested",
     "acciones": [
       { "comando": "my_skill", "parametros": {"ruta": "tests/my_file.txt"} }
     ]
   }
   ```

5. Verifica que la salida sea ok. Si dice error, mira temp/output/. Si dice ok vacio, te olvidaste el print().

---

## 6. Checklist antes de enviar el Pull Request

- [ ] La carpeta esta en skills/skill_name/.
- [ ] El JSON tiene todos los campos obligatorios.
- [ ] perfil_minimo es advanced (no standard, no readonly).
- [ ] ubicacion es skills.
- [ ] ejecutable es true.
- [ ] El codigo usa WAIO_WORKDIR + obtener_workdir + os.path.join / Path.
- [ ] El codigo hace sys.exit(1) en error y print() del error.
- [ ] El codigo soporta AMBOS --ruta valor Y --parametros "{'ruta': ...}" con ast.literal_eval.
- [ ] El codigo hace print(resultado) - WAIO lee stdout, no return.
- [ ] No sys.stdout.reconfigure, no sys.stdout.buffer.write, no shell=True, no input(), no rutas absolutas.
- [ ] Archivos abiertos con encoding='utf-8', errors='replace'.
- [ ] ruta_script apunta a skills/<name>/<script>.py.
- [ ] La skill fue probada localmente con JSON PLANO y ANIDADO y anda.
- [ ] La skill no tiene rutas absolutas hardcodeadas.

---

*Gracias por contribuir a WAIO. Tu skill puede ser la que a otro le falta!*
