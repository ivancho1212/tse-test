"""Datos de la Parte A. Solo campos, sin lógica."""
from dataclasses import dataclass
from datetime import datetime, timedelta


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


@dataclass(frozen=True)
class Rechazo:
    """Un evento rechazado y su motivo (una fila de rechazados.csv)."""
    evento: Evento
    motivo: str


@dataclass(frozen=True)
class Config:
    """Los parámetros del negocio: config.json más los festivos."""
    dias_habiles_usuario: int
    horas_eps: int
    rojo_horas_eps: int
    rojo_dias_habiles: int
    amarillo_dias_habiles: int
    dominios_eps: list[str]
    festivos: set


@dataclass(frozen=True)
class Escenario:
    nombre: str
    evaluar_en: datetime     # en hora de Bogotá
    mes_indicador: str       # "YYYY-MM"


@dataclass(frozen=True)
class Evaluacion:
    """Las conclusiones sobre un caso en el instante evaluar_en (reglas 10 y 11). El Caso no se modifica."""
    caso: Caso
    estado: str                                  # "respondida" | "abierta"
    a_tiempo: str | None                         # "si" | "no" para respondidas; None si está abierta
    semaforo: str | None                         # "vencida" | "rojo" | "amarillo" | "verde"; None si respondida
    tiempo_restante: timedelta | None = None     # solo abiertas EPS: plazo - evaluar_en (negativo si venció)
    dias_habiles_restantes: int | None = None    # solo abiertas de usuario: los mismos días que usa el semáforo
