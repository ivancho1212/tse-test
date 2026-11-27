"""Tiempo en la Parte A: hora de Bogotá, formato de salida y días hábiles (reglas 1 y 2)."""
from datetime import date, datetime, timedelta, timezone

# Regla 1: Bogotá es UTC-5 todo el año (no tiene horario de verano), así que basta un desfase fijo.
BOGOTA = timezone(timedelta(hours=-5))


def a_bogota(texto: str) -> datetime:
    """Lee un instante ISO 8601 con offset (incluido 'Z') y lo expresa en hora de Bogotá."""
    instante = datetime.fromisoformat(texto)
    if instante.tzinfo is None:
        raise ValueError(f"El instante no tiene zona horaria: {texto}")
    return instante.astimezone(BOGOTA)


def formatear(instante: datetime) -> str:
    """Formato de salida: hora de Bogotá con offset y segundos, p. ej. 2026-10-22T11:15:42-05:00."""
    return instante.astimezone(BOGOTA).isoformat(timespec="seconds")


def es_dia_habil(dia: date, festivos: set[date]) -> bool:
    """Regla 2: lunes a viernes, excepto festivos. El sábado no es hábil."""
    return dia.weekday() < 5 and dia not in festivos


def sumar_dias_habiles(desde: date, cantidad: int, festivos: set[date]) -> date:
    """El día hábil número `cantidad` contado estrictamente después de `desde` (`desde` nunca cuenta)."""
    dia = desde
    contados = 0
    while contados < cantidad:
        dia += timedelta(days=1)
        if es_dia_habil(dia, festivos):
            contados += 1
    return dia


def contar_dias_habiles(desde: date, hasta: date, festivos: set[date]) -> int:
    """Cuántos días hábiles d cumplen desde < d <= hasta (0 si hasta <= desde)."""
    total = 0
    dia = desde + timedelta(days=1)
    while dia <= hasta:
        if es_dia_habil(dia, festivos):
            total += 1
        dia += timedelta(days=1)
    return total
