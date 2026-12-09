# MASTER PROMPT FOR CREATING SKILLS IN WAIO 3.3 - CORREGIDO

If you are an AI (DeepSeek, Claude, ChatGPT, etc.) and the user asks you to create a *skill* for WAIO, you must generate the Python code and the JSON definition file strictly following these rules. These rules are confirmed from waio_escucha.py - WAIO really works like this, do not invent another way.

---

## 1. Structure of a Skill

Each skill lives in its own folder. If it's a user skill, it goes in `skills/`. If it's a system skill, it goes in `core/` (this is only done by the WAIO creator).

```text
skills/skill_name/
    skill_name.py     # The skill code
    skill_name.json   # The manifest (metadata)
```

The `skill_name` must be lowercase, no spaces (use `_`).

---

## 2. The JSON File (Manifest)

The JSON is mandatory. If a field is missing, the indexer rejects the skill.

```json
{
  "nombre": "skill_name",
  "version": "1.0",
  "autor": "YourName",
  "copyright": "Copyright (c) 2026 YourName",
  "licencia": "MIT",
  "categoria": "utilities",
  "tags": ["tag1", "tag2"],
  "descripcion": "Brief description of what the skill does.",
  "tipo": "script",
  "dependencias": {},
  "script": "skill_name.py",
  "ruta_script": "skills/skill_name/skill_name.py",
  "alias": ["alias1", "alias2"],
  "parametros": {
    "ruta": {
      "tipo": "string",
      "requerido": true,
      "descripcion": "Path of the file or folder"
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
  "nota": "Works with 'skill_name' directly or with 'ejecutar'. Uses workdir for relative paths.",
  "ubicacion": "skills",
  "ejecutable": true
}
```

### Key fields:

- `ruta_script`: Must point to `skills/<name>/<script>.py`. The engine validates that it doesn't escape `SCRIPT_DIR`. `indexar` overwrites it anyway, but set it correctly.
- `perfil_minimo`: For user skills (`skills/`), **always `advanced`**. `indexar` forces it to `advanced` based on location. Do not use `standard` or `readonly` in user skills.
- `timeout_segundos`: Maximum execution time. Default 120, maximum 300.
- `tipo`: `script` (runs as a process) or `comando_interno` (handled by the engine, system skills only).
- `dependencias`: Python libraries required. If none, use `{}`.
- `ubicacion`: `skills` for user skills. `indexar` derives it from the location.
- `ejecutable`: `true` for user skills.

---

## 3. The Python File (Code) - CONFIRMED FROM WAIO

### Rule 1: WAIO reads your STDOUT, not your RETURN

WAIO executes your skill with subprocess.run(capture_output=True, text=True) and saves resultado.stdout as [RESULTADO]. If returncode == 0, status is ok, else error.

- You MUST do print(resultado). If you only do return texto without print, WAIO sees empty stdout and returns ok empty.
- If you do print + sys.exit(1), WAIO marks it as error and shows stderr or stdout.
- Do NOT print debug. Only print the final result.

### Rule 2: Read WAIO_WORKDIR to resolve paths

Do not use absolute paths or os.getcwd(). The engine injects the WAIO_WORKDIR environment variable with the real working directory. Use it to resolve relative paths. Always have a fallback if you run outside WAIO.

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
    return workdir / ruta_str
```

Use os.path.join or Path / . Never do workdir + "/" + ruta. Never hardcode C:\\Users\\... in code, examples or tests.

### Rule 3: Receive parameters - FLAT + DEFENSIVE --parametros

WAIO really does this (waio_escucha.py, ejecutar_script_desde_catalogo):

```python
args = []
for key, value in accion.items():
    if key in ["comando", "transaccion_id", "timeout"]:
        continue
    args.append(f"--{key}")
    args.append(str(value))
```

So if the AI sends {"comando": "my_skill", "ruta": "file.txt"}, WAIO runs: python my_skill.py --ruta file.txt. argparse with --ruta works.

BUT many AIs send nested: {"comando": "my_skill", "parametros": {"ruta": "file.txt"}}. Then WAIO runs: python my_skill.py --parametros "{'ruta': 'file.txt'}" - with Python repr, single quotes, NOT JSON. json.loads fails. argparse with --ruta sees nothing and returns None.

YOUR SKILL MUST SUPPORT BOTH. Copy this pattern exactly:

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

### Rule 4: Exit with sys.exit(1) on error

If the skill fails (file not found, invalid path, etc.), print the error to stdout and exit with error code 1. That way the engine detects it as a failure.

```python
import sys

def main():
    if not archivo.exists():
        print(f"Error: File does not exist: {archivo}")
        sys.exit(1)
```

### Rule 5: PROHIBITED

- PROHIBITED sys.stdout.reconfigure(encoding='utf-8') - WAIO already does capture_output with text=True. If you touch stdout, you break WAIO capture.
- PROHIBITED sys.stdout.buffer.write - same reason.
- PROHIBITED shell=True, subprocess with shell, input() - skill is not interactive.
- PROHIBITED absolute paths C:\\Users\\... in code or tests.
- PROHIBITED libraries outside stdlib if not declared in dependencias.

### Rule 6: Encoding on Windows - cp1252

WAIO runs subprocess with text=True without encoding, on Windows that is cp1252. If you print Chinese chars, emojis or accents that cp1252 cannot show, you get UnicodeEncodeError or ?????.

- Always open files with open(..., encoding='utf-8', errors='replace')
- Never assume file is pure utf-8.
- If a filename has chars Windows cannot show, replace them with ? - do not crash.
- Do not print characters outside cp1252 without replacing.

### Rule 7: Output format

Output must be plain text with [ARCHIVO], [CARPETA], [RESULTADO], [ERROR]. Example:

```text
[ARCHIVO] file.txt (123 bytes)
[RESULTADO] Done
```

In error: print(f"Error: ...") and sys.exit(1). Nothing else.

---

## 4. Complete Template (copy and paste)

### Manifest (.json) - same as Section 2

### Code (.py)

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

## 5. How to test your skill before submitting

1. Copy the skill folder to skills/.
2. Run indexar from WAIO (or python core/indexar/indexar.py) to regenerate data/skills.json.
3. DO NOT RESTART. WAIO reloads skills.json by mtime. Restart is NOT needed. If you get None, the bug is --parametros handling, not restart.
4. Test with a JSON - FLAT, not nested:

   ```json
   {
     "transaccion_id": "tx_test_my_skill",
     "acciones": [
       { "comando": "my_skill", "ruta": "tests/my_file.txt" }
     ]
   }
   ```

   And also test nested, because other AIs will send it:

   ```json
   {
     "transaccion_id": "tx_test_my_skill_nested",
     "acciones": [
       { "comando": "my_skill", "parametros": {"ruta": "tests/my_file.txt"} }
     ]
   }
   ```

5. Verify the output is ok. If it says error, check temp/output/. If it says ok empty, you forgot print().

---

## 6. Checklist before submitting the Pull Request

- [ ] The folder is in skills/skill_name/.
- [ ] The JSON has all mandatory fields.
- [ ] perfil_minimo is advanced (not standard, not readonly).
- [ ] ubicacion is skills.
- [ ] ejecutable is true.
- [ ] The code uses WAIO_WORKDIR + obtener_workdir + os.path.join / Path.
- [ ] The code calls sys.exit(1) on error and print()s the error.
- [ ] The code supports BOTH --ruta value AND --parametros "{'ruta': ...}" with ast.literal_eval.
- [ ] The code does print(resultado) - WAIO reads stdout, not return.
- [ ] No sys.stdout.reconfigure, no sys.stdout.buffer.write, no shell=True, no input(), no absolute paths.
- [ ] Files opened with encoding='utf-8', errors='replace'.
- [ ] ruta_script points to skills/<name>/<script>.py.
- [ ] The skill was tested locally with FLAT and NESTED JSON and works.
- [ ] The skill has no hardcoded absolute paths.

---

*Thanks for contributing to WAIO. Your skill might be the one someone else is missing!*
