"""Indicadores SST del mes (reglas 9, 10, 11, 13, 14 y 15).

Solo consumen resultados ya calculados: el detalle por trabajador (detalle.py) y los accidentes aceptados
(validaciones.py). Aquí no se mira el calendario ni el empleo: eso ya está resuelto en el detalle.
"""
from dataclasses import dataclass
from decimal import Decimal

from comun.redondeo import porcentaje
from sst.detalle import DetallePersona
from sst.modelo import Accidente

FORMULA_FRECUENCIA = "accidentes del mes / trabajadores del mes × 100"
FORMULA_SEVERIDAD = ("(días de incapacidad por AT del mes + días cargados de los accidentes del mes) "
                     "/ trabajadores del mes × 100")
FORMULA_MORTALIDAD = ("accidentes mortales del 1 de enero al fin del mes "
                      "/ accidentes del 1 de enero al fin del mes × 100")
FORMULA_AUSENTISMO = "días de ausencia por causa médica / días programados del mes × 100"


@dataclass(frozen=True)
class Frecuencia:
    accidentes: int
    trabajadores: int
    valor: Decimal | None   # None si el denominador es 0 (regla 15)


@dataclass(frozen=True)
class Severidad:
    dias_incapacidad_at: int
    dias_cargados: int
    trabajadores: int
    valor: Decimal | None


@dataclass(frozen=True)
class Mortalidad:
    mortales: int
    accidentes_del_ano: int
    valor: Decimal | None


@dataclass(frozen=True)
class Ausentismo:
    dias_ausencia: int
    dias_programados: int
    valor: Decimal | None


@dataclass(frozen=True)
class IndicadoresSST:
    trabajadores_del_mes: int
    dias_programados_del_mes: int
    frecuencia: Frecuencia
    severidad: Severidad
    mortalidad: Mortalidad
    ausentismo: Ausentismo


def calcular_indicadores(detalle: list[DetallePersona], accidentes_aceptados: list[Accidente], mes: str,
                         decimales: int) -> IndicadoresSST:
    del_mes = accidentes_del_mes(accidentes_aceptados, mes)
    return IndicadoresSST(
        trabajadores_del_mes=len(detalle),   # el detalle tiene una fila por trabajador del mes
        dias_programados_del_mes=sum(d.dias_programados for d in detalle),
        frecuencia=frecuencia(del_mes, detalle, decimales),
        severidad=severidad(del_mes, detalle, decimales),
        mortalidad=mortalidad(accidentes_aceptados, mes, decimales),
        ausentismo=ausentismo(detalle, decimales),
    )


def accidentes_del_mes(accidentes: list[Accidente], mes: str) -> list[Accidente]:
    """Regla 10: aceptados con fecha en el mes "YYYY-MM"."""
    return [a for a in accidentes if f"{a.fecha:%Y-%m}" == mes]


def accidentes_del_ano_hasta_el_mes(accidentes: list[Accidente], mes: str) -> list[Accidente]:
    """Regla 14: del 1 de enero del año del mes hasta el último día del mes (los posteriores no entran)."""
    anio = mes[:4]
    return [a for a in accidentes if f"{a.fecha:%Y}" == anio and f"{a.fecha:%Y-%m}" <= mes]


def frecuencia(accidentes_del_mes: list[Accidente], detalle: list[DetallePersona], decimales: int) -> Frecuencia:
    """Regla 11: accidentes del mes / trabajadores del mes × 100."""
    accidentes, trabajadores = len(accidentes_del_mes), len(detalle)
    return Frecuencia(accidentes, trabajadores, porcentaje(accidentes, trabajadores, decimales))


def severidad(accidentes_del_mes: list[Accidente], detalle: list[DetallePersona], decimales: int) -> Severidad:
    """Regla 13: (días AT del mes + días cargados de los accidentes DEL MES) / trabajadores × 100.

    Los días AT vienen del detalle y pueden ser de un accidente anterior; los cargados, solo de accidentes del mes.
    """
    dias_at = sum(d.dias_incapacidad_at for d in detalle)
    cargados = sum(a.dias_cargados for a in accidentes_del_mes)
    trabajadores = len(detalle)
    return Severidad(dias_at, cargados, trabajadores, porcentaje(dias_at + cargados, trabajadores, decimales))


def mortalidad(accidentes_aceptados: list[Accidente], mes: str, decimales: int) -> Mortalidad:
    """Regla 14: mortales / todos los aceptados, ambos del 1 de enero al fin del mes × 100."""
    del_ano = accidentes_del_ano_hasta_el_mes(accidentes_aceptados, mes)
    mortales = sum(1 for a in del_ano if a.mortal)
    return Mortalidad(mortales, len(del_ano), porcentaje(mortales, len(del_ano), decimales))


def ausentismo(detalle: list[DetallePersona], decimales: int) -> Ausentismo:
    """Regla 9: días de ausencia / días programados del mes × 100 (sumas del detalle)."""
    ausencia = sum(d.dias_ausencia for d in detalle)
    programados = sum(d.dias_programados for d in detalle)
    return Ausentismo(ausencia, programados, porcentaje(ausencia, programados, decimales))
