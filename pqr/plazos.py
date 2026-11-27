"""Regla 6: el plazo para responder un caso según su origen.

Los números (15 días hábiles, 48 horas) llegan desde config.json; aquí está solo la forma de calcularlos.
"""
from datetime import date, datetime, time, timedelta

from pqr.fechas import BOGOTA, sumar_dias_habiles
from pqr.origen import ORIGENES_EPS, USUARIO

FIN_DEL_DIA = time(23, 59, 59)


def plazo_usuario(recibida: datetime, dias_habiles: int, festivos: set[date]) -> datetime:
    """El día hábil número `dias_habiles` estrictamente después de la fecha de recepción en Bogotá, a las 23:59:59."""
    dia_recepcion = recibida.astimezone(BOGOTA).date()
    dia_limite = sumar_dias_habiles(dia_recepcion, dias_habiles, festivos)
    return datetime.combine(dia_limite, FIN_DEL_DIA, tzinfo=BOGOTA)


def plazo_eps(recibida: datetime, horas: int) -> datetime:
    """El instante de recepción más `horas` exactas. Fines de semana y festivos no detienen este reloj."""
    return (recibida + timedelta(hours=horas)).astimezone(BOGOTA)


def calcular_plazo(origen: str, recibida: datetime, dias_habiles_usuario: int, horas_eps: int,
                   festivos: set[date]) -> datetime:
    if origen == USUARIO:
        return plazo_usuario(recibida, dias_habiles_usuario, festivos)
    if origen in ORIGENES_EPS:
        return plazo_eps(recibida, horas_eps)
    raise ValueError(f"Origen desconocido: {origen}")
