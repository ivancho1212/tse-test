"""Escribe los tres archivos de run-sst en el formato del enunciado. No calcula nada."""
from decimal import Decimal
from pathlib import Path

from comun.archivos import escribir_csv, escribir_json
from sst.detalle import DetallePersona
from sst.indicadores import (FORMULA_AUSENTISMO, FORMULA_FRECUENCIA, FORMULA_MORTALIDAD, FORMULA_SEVERIDAD,
                             IndicadoresSST)
from sst.modelo import Escenario, Rechazo
from sst.proceso import ResultadoSST

COLUMNAS_DETALLE = ["persona", "dias_programados", "dias_ausencia", "dias_incapacidad_at"]
COLUMNAS_RECHAZADOS = ["archivo", "id", "motivo"]
ORDEN_ARCHIVOS = {"accidentes": 0, "ausencias": 1}


def escribir_salidas(resultado: ResultadoSST, carpeta_salida: Path) -> None:
    escribir_json(carpeta_salida / "indicadores.json", como_json(resultado.indicadores, resultado.escenario))
    escribir_csv(carpeta_salida / "detalle.csv", COLUMNAS_DETALLE, filas_detalle(resultado.detalle))
    escribir_csv(carpeta_salida / "rechazados.csv", COLUMNAS_RECHAZADOS, filas_rechazados(resultado.rechazos))


def como_json(i: IndicadoresSST, escenario: Escenario) -> dict:
    return {
        "escenario": escenario.nombre,
        "mes": escenario.mes,
        "trabajadores_del_mes": i.trabajadores_del_mes,
        "dias_programados_del_mes": i.dias_programados_del_mes,
        "frecuencia": {"formula": FORMULA_FRECUENCIA, "accidentes": i.frecuencia.accidentes,
                       "trabajadores": i.frecuencia.trabajadores, "valor": numero(i.frecuencia.valor)},
        "severidad": {"formula": FORMULA_SEVERIDAD, "dias_incapacidad_at": i.severidad.dias_incapacidad_at,
                      "dias_cargados": i.severidad.dias_cargados, "trabajadores": i.severidad.trabajadores,
                      "valor": numero(i.severidad.valor)},
        "mortalidad": {"formula": FORMULA_MORTALIDAD, "mortales": i.mortalidad.mortales,
                       "accidentes_del_ano": i.mortalidad.accidentes_del_ano, "valor": numero(i.mortalidad.valor)},
        "ausentismo": {"formula": FORMULA_AUSENTISMO, "dias_ausencia": i.ausentismo.dias_ausencia,
                       "dias_programados": i.ausentismo.dias_programados, "valor": numero(i.ausentismo.valor)},
    }


def numero(valor: Decimal | None) -> float | None:
    """Decimal ya redondeado → número JSON (4.3); None → null."""
    return None if valor is None else float(valor)


def filas_detalle(detalle: list[DetallePersona]) -> list[list]:
    return [[d.persona, d.dias_programados, d.dias_ausencia, d.dias_incapacidad_at]
            for d in sorted(detalle, key=lambda d: d.persona)]


def filas_rechazados(rechazos: list[Rechazo]) -> list[list[str]]:
    """Accidentes primero, luego ausencias; dentro de cada archivo, id como número (9 antes que 10)."""
    ordenados = sorted(rechazos, key=lambda r: (ORDEN_ARCHIVOS[r.archivo], int(r.id)))
    return [[r.archivo, r.id, r.motivo] for r in ordenados]
