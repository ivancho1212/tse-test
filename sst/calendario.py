"""Calendario y empleo (reglas 1 y 3 de la Parte B, y la definición de fecha válida)."""
import calendar
import re
from datetime import date

from sst.modelo import Persona

FORMATO_FECHA = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")   # [0-9] y no \d: \d acepta dígitos de otros alfabetos
DOMINGO = 6
# Días de la semana que trabaja cada jornada (lunes = 0). Nadie trabaja el domingo.
DIAS_DE_LA_JORNADA = {"L-V": range(0, 5), "L-S": range(0, 6)}


def fecha_valida(texto: str) -> bool:
    """Exactamente YYYY-MM-DD con dígitos 0-9 y una fecha que exista en el calendario.

    El formato se revisa antes porque date.fromisoformat() también acepta '20261005' o '2026-W41-1'.
    """
    if not FORMATO_FECHA.fullmatch(texto):
        return False
    try:
        date.fromisoformat(texto)
    except ValueError:   # 2026-02-30, mes 13, año 0000...
        return False
    return True


def dias_del_mes(mes: str) -> list[date]:
    """Todos los días de un mes 'YYYY-MM' (el mes viene de escenario.json, que siempre es correcto)."""
    anio, numero = (int(parte) for parte in mes.split("-"))
    return [date(anio, numero, dia) for dia in range(1, calendar.monthrange(anio, numero)[1] + 1)]


def esta_empleada(persona: Persona, dia: date) -> bool:
    """Regla 1: el día de ingreso cuenta; el de retiro ya no."""
    return persona.fecha_ingreso <= dia and (persona.fecha_retiro is None or dia < persona.fecha_retiro)


def toca_por_jornada(jornada: str, dia: date) -> bool:
    return dia.weekday() in DIAS_DE_LA_JORNADA[jornada]


def es_dia_programado(persona: Persona, jornada: str, dia: date, festivos: set[date]) -> bool:
    """Regla 3: empleada ese día, le toca por su jornada y no es festivo."""
    return esta_empleada(persona, dia) and toca_por_jornada(jornada, dia) and dia not in festivos
