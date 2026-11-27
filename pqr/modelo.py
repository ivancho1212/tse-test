"""Datos de la Parte A. Solo campos, sin lógica."""
from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class Evento:
    """Una fila de eventos.csv. Los textos se guardan tal como vienen (sin recortar ni pasar a minúsculas)."""
    id: int
    instante_texto: str      # tal como vino: rechazados.csv lo copia sin cambios
    instante: datetime       # el mismo instante, en hora de Bogotá, para ordenar y calcular
    evento: str
    radicado: str
    canal: str = ""
    remitente: str = ""
    asunto: str = ""
    tipo: str = ""
    valor: str = ""


@dataclass
class Caso:
    """El estado de una PQR mientras se procesan sus eventos (los hechos, no las conclusiones)."""
    radicado: str
    origen: str
    tipo: str
    recibida: datetime
    plazo: datetime
    respondida_el: datetime | None = None
    procedente: str | None = None    # último valor de procedencia aceptado: "si", "no" o None
