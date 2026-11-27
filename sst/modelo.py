"""Datos de la Parte B. Por ahora solo Persona; el resto llega con las validaciones."""
from dataclasses import dataclass
from datetime import date


@dataclass(frozen=True)
class Persona:
    codigo: str
    cargo: str
    fecha_ingreso: date
    fecha_retiro: date | None   # primer día en que ya NO está empleada; None si sigue
