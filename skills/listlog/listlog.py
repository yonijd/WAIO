import os
import sys
import ast
import argparse
import locale
import unicodedata
from pathlib import Path
from datetime import datetime

__version__ = "1.2.0"

KIND_LABELS = {"dir": "CARPETA", "link": "ENLACE", "file": "ARCHIVO"}


def ext_path(path):
    s = str(path)
    if os.name != "nt" or s.startswith("\\\\?\\"):
        return s
    s = os.path.abspath(s)
    if s.startswith("\\\\"):
        return "\\\\?\\UNC\\" + s[2:]
    return "\\\\?\\" + s


def clean_text(text):
    text = text.encode("utf-8", errors="replace").decode("utf-8")
    return "".join("?" if unicodedata.category(c) == "Cc" else c for c in text)


def sort_key(el):
    base = unicodedata.normalize("NFD", el["name"].lower())
    stripped = "".join(c for c in base if not unicodedata.combining(c))
    return (el["kind"] == "file", stripped)


def format_size(bytes_size):
    if bytes_size < 1024:
        return f"{bytes_size} B"
    elif bytes_size < 1024 * 1024:
        return f"{bytes_size / 1024:.2f} KB"
    elif bytes_size < 1024 * 1024 * 1024:
        return f"{bytes_size / (1024 * 1024):.2f} MB"
    else:
        return f"{bytes_size / (1024 * 1024 * 1024):.2f} GB"


def entry_kind(entry):
    if entry.is_symlink():
        return "link"
    try:
        attrs = getattr(entry.stat(follow_symlinks=False), "st_file_attributes", 0)
    except OSError:
        attrs = 0
    if attrs & 0x400:
        return "link"
    if entry.is_dir(follow_symlinks=False):
        return "dir"
    return "file"


def count_items(path):
    try:
        with os.scandir(path) as it:
            return sum(1 for _ in it)
    except OSError:
        return None


def get_directory_info(target_path):
    elements = []
    totals = {"files": 0, "dirs": 0, "links": 0, "pdfs": 0, "size": 0, "errors": 0}

    with os.scandir(ext_path(target_path)) as it:
        entries = list(it)

    for entry in entries:
        name = clean_text(entry.name)
        try:
            kind = entry_kind(entry)
        except OSError:
            kind = "file"
            totals["errors"] += 1

        size = None
        mtime = None
        try:
            stat_info = entry.stat(follow_symlinks=False)
            size = stat_info.st_size
            mtime = datetime.fromtimestamp(stat_info.st_mtime).strftime("%Y-%m-%d %H:%M")
        except (OSError, ValueError, OverflowError):
            totals["errors"] += 1

        items = None
        if kind == "dir":
            totals["dirs"] += 1
            items = count_items(entry.path)
            if items is None:
                totals["errors"] += 1
        elif kind == "link":
            totals["links"] += 1
        else:
            totals["files"] += 1
            if size is not None:
                totals["size"] += size
            if name.lower().endswith(".pdf"):
                totals["pdfs"] += 1

        elements.append({"kind": kind, "name": name, "size": size, "items": items, "mtime": mtime})

    elements.sort(key=sort_key)
    return elements, totals


def row_text(el):
    kind = el["kind"]
    if kind == "file":
        size = "?" if el["size"] is None else str(el["size"])
        items = "-"
    elif kind == "dir":
        size = "-"
        items = "?" if el["items"] is None else str(el["items"])
    else:
        size = "-"
        items = "-"
    mtime = el["mtime"] if el["mtime"] else "?"
    return f"{KIND_LABELS[kind]} | {el['name']} | {size} | {items} | {mtime}"


def build_report(target_path, elements, totals, avisos, now):
    sep = "-" * 60
    lines = [
        f"REPORTE DE DIRECTORIO - LISTLOG v{__version__}",
        f"Carpeta: {clean_text(str(target_path))}",
        f"Fecha/Hora: {now.strftime('%Y-%m-%d %H:%M:%S')}",
        "Alcance: solo el primer nivel; el contenido de las subcarpetas no esta en este listado ni en los totales",
        "Campos: TIPO | NOMBRE | BYTES | ELEMENTOS | MODIFICADO",
        "Notas: BYTES solo aplica a ARCHIVO; ELEMENTOS es la cantidad de elementos directos de una CARPETA; ? = no se pudo leer; - = no aplica",
        sep,
    ]
    if elements:
        lines.extend(row_text(el) for el in elements)
    else:
        lines.append("(carpeta vacia: 0 elementos)")
    lines.append(sep)
    lines.append(
        f"RESUMEN: {totals['files']} archivos ({totals['pdfs']} PDF) | "
        f"{totals['dirs']} carpetas | {totals['links']} enlaces | "
        f"Tamano de los archivos de este nivel: {totals['size']} B ({format_size(totals['size'])})"
    )
    if totals["errors"]:
        lines.append(f"AVISO: {totals['errors']} elementos no se pudieron leer por completo (marcados con ?)")
    for aviso in avisos:
        lines.append(f"AVISO: {aviso}")
    return "\n".join(lines) + "\n"


def write_log(target_path, report, now):
    try:
        folder_name = target_path.name if target_path.name else "raiz"
        folder_clean = "".join([c if c.isalnum() else "_" for c in folder_name])[:40]
        base = os.environ.get("USERPROFILE") or str(Path.home())
        log_dir = Path(base) / ".ialogpack" / "logs"
        log_dir.mkdir(parents=True, exist_ok=True)
        log_filename = f"listlog_{folder_clean}_{now.strftime('%Y-%m-%d_%H-%M-%S')}.log"
        log_filepath = log_dir / log_filename
        with open(log_filepath, "w", encoding="utf-8", errors="replace") as f:
            f.write(report)
        print(f"\n[+] Log guardado: {log_filepath}")
    except Exception as e:
        print(f"\n[!] No se pudo guardar log: {e}")


def obtener_workdir():
    try:
        with open(os.path.join("temp", "workdir.txt"), "rb") as f:
            raw = f.read()
    except OSError:
        return os.getcwd(), True
    try:
        text = raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        text = raw.decode(locale.getpreferredencoding(False), errors="replace")
    text = text.strip()
    if not text:
        return os.getcwd(), True
    return text, False


def resolver_ruta(ruta):
    if os.path.isabs(ruta):
        return ruta, None
    workdir, fallo = obtener_workdir()
    aviso = None
    if fallo:
        aviso = "no se pudo leer temp/workdir.txt; la ruta relativa se resolvio desde la carpeta actual"
    return os.path.join(workdir, ruta), aviso


def leer_parametros(argv):
    args_list = argv[1:]
    if args_list and args_list[0] == "--parametros":
        if len(args_list) < 2:
            raise ValueError("--parametros no trae valor; se esperaba una lista como ['--ruta=./src']")
        try:
            parsed = ast.literal_eval(args_list[1])
        except (ValueError, SyntaxError) as e:
            raise ValueError(f"--parametros mal formado ({e}); se esperaba una lista como ['--ruta=./src']")
        if not isinstance(parsed, (list, tuple)):
            raise ValueError("--parametros debe ser una lista como ['--ruta=./src']")
        args_list = [str(a) for a in parsed]
    return args_list


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    args_list = leer_parametros(sys.argv)

    parser = argparse.ArgumentParser(description="Lista el contenido directo de un directorio", allow_abbrev=False)
    parser.add_argument("--ruta", default=".", help="Ruta del directorio a listar (default: .)")
    parser.add_argument("--recursive", action="store_true", help="Ya no existe; se ignora con un aviso")
    parser.add_argument("--guardar_log", action="store_true", help="Guardar log en .ialogpack/logs/")
    args, extra = parser.parse_known_args(args_list)

    ruta_resuelta, aviso_workdir = resolver_ruta(args.ruta)
    target_path = Path(ruta_resuelta)

    if not os.path.isdir(ext_path(target_path)):
        raise ValueError(f"'{clean_text(ruta_resuelta)}' no es una carpeta valida.")

    avisos = []
    if aviso_workdir:
        avisos.append(aviso_workdir)
    if args.recursive:
        avisos.append("--recursive ya no existe en listlog; solo se listo el primer nivel")
    if extra:
        avisos.append("argumentos ignorados: " + " ".join(clean_text(a) for a in extra))

    elements, totals = get_directory_info(target_path)
    now = datetime.now()
    report = build_report(target_path.absolute(), elements, totals, avisos, now)

    print(report, end="")

    if args.guardar_log:
        write_log(target_path, report, now)


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)
