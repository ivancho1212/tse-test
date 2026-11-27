"""Detalle por trabajador del mes (reglas 2, 3, 7, 8 y 12): una fila de detalle.csv por persona.

Se recorre día a día el mes de cada trabajador. Empleo, jornada y festivos se preguntan a calendario.py;
aquí solo se decide qué días se cuentan en cada columna.
"""
from dataclasses import dataclass
from datetime import date

from sst.calendario import dias_del_mes, es_dia_programado, esta_empleada
from sst.modelo import Ausencia, DatosFijos, Persona
from sst.validaciones import INCAPACIDAD_LABORAL

# Regla 7: solo estas dos ausencias cuentan. Vacaciones, permiso y licencia se aceptan pero no suman.
AUSENCIAS_QUE_CUENTAN = ("incapacidad_comun", INCAPACIDAD_LABORAL)


@dataclass(frozen=True)
class DetallePersona:
    persona: str
    dias_programados: int
    dias_ausencia: int
    dias_incapacidad_at: int


def detalle_del_mes(mes: str, datos: DatosFijos, ausencias_aceptadas: list[Ausencia]) -> list[DetallePersona]:
    """Una fila por trabajador del mes, ordenadas por código de persona."""
    dias = dias_del_mes(mes)
    return [
        detalle_persona(persona, datos.cargos[persona.cargo].jornada, dias, datos.festivos,
                        [a for a in ausencias_aceptadas if a.persona == persona.codigo])
        for persona in trabajadores_del_mes(datos.personas, dias)
    ]


def trabajadores_del_mes(personas: dict[str, Persona], dias: list[date]) -> list[Persona]:
    """Regla 2: empleadas al menos un día del mes, aunque ninguno sea programado."""
    trabajadores = [p for p in personas.values() if any(esta_empleada(p, dia) for dia in dias)]
    return sorted(trabajadores, key=lambda p: p.codigo)


def detalle_persona(persona: Persona, jornada: str, dias: list[date], festivos: set[date],
                    ausencias: list[Ausencia]) -> DetallePersona:
    programados = [dia for dia in dias if es_dia_programado(persona, jornada, dia, festivos)]
    empleados = [dia for dia in dias if esta_empleada(persona, dia)]
    cubiertos_por_incapacidad = dias_cubiertos([a for a in ausencias if a.tipo in AUSENCIAS_QUE_CUENTAN], dias)
    cubiertos_por_at = dias_cubiertos([a for a in ausencias if a.tipo == INCAPACIDAD_LABORAL], dias)
    return DetallePersona(
        persona=persona.codigo,
        dias_programados=len(programados),                                             # regla 3
        dias_ausencia=sum(1 for dia in programados if dia in cubiertos_por_incapacidad),  # regla 8
        dias_incapacidad_at=sum(1 for dia in empleados if dia in cubiertos_por_at),       # regla 12: calendario
    )


def dias_cubiertos(ausencias: list[Ausencia], dias: list[date]) -> set[date]:
    """Los días de `dias` cubiertos por al menos una ausencia (hasta incluido). Es un conjunto:
    un día cubierto por dos ausencias está una sola vez."""
    return {dia for dia in dias if any(a.desde <= dia <= a.hasta for a in ausencias)}
