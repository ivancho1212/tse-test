"""Datos de la Parte B. Solo estructuras: las reglas viven en calendario.py y validaciones.py.

Los accidentes y ausencias existen en dos formas:
- Fila*: el registro tal como viene del CSV, todo en texto, porque así se valida (nada se recorta ni se convierte).
- Accidente / Ausencia: solo los registros aceptados, ya con sus tipos. Los cálculos usan únicamente estos,
  así un registro rechazado no puede colarse en ningún indicador.
Los ids se guardan como texto (se comparan como texto: '011' no es '11'); solo se ordenan como número.
"""
from dataclasses import dataclass
from datetime import date


@dataclass(frozen=True)
class Cargo:
    codigo: str
    cargo: str
    jornada: str   # "L-V" o "L-S"


@dataclass(frozen=True)
class Persona:
    codigo: str
    cargo: str
    fecha_ingreso: date
    fecha_retiro: date | None   # primer día en que ya NO está empleada; None si sigue


@dataclass(frozen=True)
class DatosFijos:
    """Lo que viene de --data: siempre correcto según el enunciado."""
    decimales: int
    festivos: set[date]
    cargos: dict[str, Cargo]       # por código
    personas: dict[str, Persona]   # por código


@dataclass(frozen=True)
class Escenario:
    nombre: str
    mes: str   # "YYYY-MM"


@dataclass(frozen=True)
class FilaAccidente:
    id: str
    persona: str
    fecha: str
    mortal: str
    dias_cargados: str


@dataclass(frozen=True)
class FilaAusencia:
    id: str
    persona: str
    tipo: str
    desde: str
    hasta: str
    accidente_id: str


@dataclass(frozen=True)
class Accidente:
    id: str
    persona: str
    fecha: date
    mortal: bool
    dias_cargados: int


@dataclass(frozen=True)
class Ausencia:
    id: str
    persona: str
    tipo: str
    desde: date
    hasta: date              # incluido
    accidente_id: str | None   # solo en incapacidad_laboral; en los otros tipos se ignora


@dataclass(frozen=True)
class Rechazo:
    archivo: str   # "accidentes" o "ausencias"
    id: str
    motivo: str
