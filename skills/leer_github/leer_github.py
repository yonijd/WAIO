# Copyright (c) 2026 Yonijd
# Licensed under the MIT License.

import sys
import os
import argparse
import ast
import urllib.request
import json

def obtener_workdir():
    wd = os.environ.get("WAIO_WORKDIR")
    if not wd:
        raise RuntimeError("WAIO_WORKDIR no definida. Esta skill debe ejecutarse desde el motor de WAIO.")
    return wd

def resolver_ruta(ruta):
    workdir = obtener_workdir()
    if os.path.isabs(ruta):
        return ruta
    return os.path.join(workdir, ruta)

def listar_github(repo, ruta, rama):
    repo = repo.strip().strip('/')
    ruta = (ruta or '').strip().strip('/')
    rama = (rama or 'main').strip() or 'main'
    url = f"https://api.github.com/repos/{repo}/contents/{ruta}?ref={rama}" if ruta else f"https://api.github.com/repos/{repo}/contents?ref={rama}"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "WAIO-leer_github/1.0", "Accept": "application/vnd.github.v3+json"})
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.loads(resp.read().decode("utf-8", errors="replace"))
        if isinstance(data, dict) and data.get("message"):
            return f"ERROR: {data.get('message')} - {url}"
        if isinstance(data, dict):
            return f"Es un archivo, no una carpeta. Usa leer_github con ruta={ruta} para bajarlo."
        lineas = [f"Estructura de {repo}/{ruta or '(raiz)'} (rama {rama}):", ""]
        for item in data:
            tipo = "[CARPETA]" if item.get("type") == "dir" else "[ARCHIVO]"
            lineas.append(f"{tipo} {item.get('path')} ({item.get('size', 0)} bytes)")
        return "\n".join(lineas)
    except Exception as e:
        return f"ERROR al listar {repo}/{ruta}: {str(e)}"

def leer_github(repo, ruta, rama):
    repo = repo.strip().strip('/')
    ruta = ruta.strip().lstrip('/')
    rama = (rama or 'main').strip() or 'main'
    if not ruta or ruta.endswith('/'):
        return listar_github(repo, ruta, rama)
    reservados = {"CON","NUL","PRN","AUX"} | {f"COM{i}" for i in range(1,10)} | {f"LPT{i}" for i in range(1,10)}
    partes = [p.upper().split('.')[0] for p in ruta.split('/')]
    if any(p in reservados for p in partes):
        return f"ERROR: Nombre reservado de Windows en ruta: {ruta}"
    urls = [f"https://raw.githubusercontent.com/{repo}/{rama}/{ruta}", f"https://cdn.jsdelivr.net/gh/{repo}@{rama}/{ruta}"]
    ultimo_error = ""
    for url in urls:
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "WAIO-leer_github/1.0"})
            with urllib.request.urlopen(req, timeout=30) as resp:
                if resp.status != 200:
                    raise RuntimeError(f"HTTP {resp.status} en {url}")
                return resp.read().decode("utf-8", errors="replace")
        except Exception as e:
            ultimo_error = str(e)
            continue
    if "404" in ultimo_error:
        return listar_github(repo, ruta, rama) + f"\n\nNota: No se pudo bajar como archivo (404). Si es una carpeta, usa la lista de arriba."
    return f"ERROR: No se pudo descargar {repo}/{ruta} (rama {rama}). Ultimo error: {ultimo_error}"

def main():
    args_list = sys.argv[1:]
    if len(args_list) > 1 and args_list[0] == '--parametros':
        try:
            args_list = ast.literal_eval(args_list[1])
        except:
            args_list = []
    sys.argv = ['leer_github.py'] + args_list
    parser = argparse.ArgumentParser(description='Descarga un archivo o lista una carpeta de un repo publico de GitHub')
    parser.add_argument('--repo', required=True, help='Repo, ej: yonijd/WAIO')
    parser.add_argument('--ruta', default='', help='Ruta dentro del repo. Vacio = raiz. Si es carpeta, lista. Si es archivo, lo baja.')
    parser.add_argument('--rama', default='main', help='Rama, default main')
    parser.add_argument('--salida', default='', help='Donde guardar. Si esta vacio, solo imprime.')
    args = parser.parse_args()
    if args.salida:
        contenido = leer_github(args.repo, args.ruta, args.rama)
        if isinstance(contenido, str) and contenido.startswith("ERROR"):
            print(contenido)
            sys.exit(1)
        try:
            destino = resolver_ruta(args.salida)
            os.makedirs(os.path.dirname(destino) or ".", exist_ok=True)
            with open(destino, 'w', encoding='utf-8') as f:
                f.write(contenido)
            resultado = f"Guardado en: {destino} ({len(contenido)} caracteres)"
        except Exception as e:
            resultado = f"ERROR al guardar: {str(e)}"
    else:
        resultado = leer_github(args.repo, args.ruta, args.rama)
    try:
        print(resultado)
    except UnicodeEncodeError:
        print(resultado.encode('cp1252', errors='replace').decode('cp1252'))
    if isinstance(resultado, str) and resultado.startswith("ERROR"):
        sys.exit(1)

if __name__ == "__main__":
    main()
