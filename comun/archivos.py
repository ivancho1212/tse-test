"""Lectura y escritura de archivos. Sin reglas de negocio."""
import csv
import json
from pathlib import Path


class ErrorDeEntrada(Exception):
    """Un archivo de entrada falta o no se puede leer."""


def leer_json(ruta: Path) -> dict:
    try:
        with open(ruta, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, json.JSONDecodeError) as e:
        raise ErrorDeEntrada(f"No se pudo leer {ruta}: {e}") from e


def leer_csv(ruta: Path) -> list[dict]:
    """Devuelve cada fila como diccionario {columna: texto}. Los valores no se modifican (ni se recortan)."""
    try:
        with open(ruta, encoding="utf-8-sig", newline="") as f:
            return list(csv.DictReader(f))
    except (OSError, csv.Error, UnicodeDecodeError) as e:
        raise ErrorDeEntrada(f"No se pudo leer {ruta}: {e}") from e


def escribir_csv(ruta: Path, columnas: list[str], filas: list[list]) -> None:
    """CSV en UTF-8, separado por comas, con encabezado y saltos de línea LF."""
    ruta.parent.mkdir(parents=True, exist_ok=True)
    with open(ruta, "w", encoding="utf-8", newline="") as f:
        escritor = csv.writer(f, lineterminator="\n")
        escritor.writerow(columnas)
        escritor.writerows(filas)


def escribir_json(ruta: Path, datos: dict) -> None:
    ruta.parent.mkdir(parents=True, exist_ok=True)
    with open(ruta, "w", encoding="utf-8", newline="\n") as f:
        json.dump(datos, f, ensure_ascii=False, indent=2)
        f.write("\n")
