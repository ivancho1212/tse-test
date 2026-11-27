"""El recorrido completo de la Parte B: lectura → validación → detalle → indicadores. Solo llama a los módulos."""
from dataclasses import dataclass
from pathlib import Path

from sst.detalle import DetallePersona, detalle_del_mes
from sst.indicadores import IndicadoresSST, calcular_indicadores
from sst.lectura import leer_accidentes, leer_ausencias, leer_datos_fijos, leer_escenario
from sst.modelo import Escenario, Rechazo
from sst.validaciones import validar_accidentes, validar_ausencias


@dataclass(frozen=True)
class ResultadoSST:
    escenario: Escenario
    detalle: list[DetallePersona]
    indicadores: IndicadoresSST
    rechazos: list[Rechazo]   # accidentes y ausencias, en el orden en que se validaron


def procesar_escenario(carpeta_escenario: Path, carpeta_data: Path) -> ResultadoSST:
    datos = leer_datos_fijos(carpeta_data)
    escenario = leer_escenario(carpeta_escenario)
    filas_accidentes = leer_accidentes(carpeta_escenario)
    filas_ausencias = leer_ausencias(carpeta_escenario)

    # Primero los accidentes: las ausencias necesitan saber cuáles quedaron aceptados.
    accidentes, rechazos_accidentes = validar_accidentes(filas_accidentes, datos.personas)
    ausencias, rechazos_ausencias = validar_ausencias(filas_ausencias, datos.personas, accidentes)

    detalle = detalle_del_mes(escenario.mes, datos, ausencias)
    indicadores = calcular_indicadores(detalle, list(accidentes.values()), escenario.mes, datos.decimales)
    return ResultadoSST(escenario, detalle, indicadores, rechazos_accidentes + rechazos_ausencias)
