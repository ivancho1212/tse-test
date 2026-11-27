"""Lee los archivos de la Parte B. Los de --data se convierten a sus tipos; accidentes y ausencias quedan en texto."""
from datetime import date
from pathlib import Path

from comun.archivos import leer_csv, leer_json
from sst.modelo import Cargo, DatosFijos, Escenario, FilaAccidente, FilaAusencia, Persona


def leer_datos_fijos(carpeta_data: Path) -> DatosFijos:
    config = leer_json(carpeta_data / "config.json")
    festivos = {date.fromisoformat(f["fecha"]) for f in leer_csv(carpeta_data / "festivos_co.csv")}
    cargos = {c["codigo"]: Cargo(c["codigo"], c["cargo"], c["jornada"]) for c in leer_csv(carpeta_data / "cargos.csv")}
    personas = {p["codigo"]: _persona(p) for p in leer_csv(carpeta_data / "personas.csv")}
    return DatosFijos(int(config["redondeo_decimales"]), festivos, cargos, personas)


def _persona(fila: dict) -> Persona:
    retiro = fila["fecha_retiro"]
    return Persona(fila["codigo"], fila["cargo"], date.fromisoformat(fila["fecha_ingreso"]),
                   date.fromisoformat(retiro) if retiro else None)


def leer_escenario(carpeta: Path) -> Escenario:
    datos = leer_json(carpeta / "escenario.json")
    return Escenario(datos["nombre"], datos["mes"])


def leer_accidentes(carpeta: Path) -> list[FilaAccidente]:
    return [FilaAccidente(f["id"], f["persona"], f["fecha"], f["mortal"], f["dias_cargados"])
            for f in leer_csv(carpeta / "accidentes.csv")]


def leer_ausencias(carpeta: Path) -> list[FilaAusencia]:
    return [FilaAusencia(f["id"], f["persona"], f["tipo"], f["desde"], f["hasta"], f["accidente_id"])
            for f in leer_csv(carpeta / "ausencias.csv")]
