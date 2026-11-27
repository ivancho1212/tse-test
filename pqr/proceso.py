"""El recorrido completo de un escenario: lectura -> motor -> evaluación -> indicadores.

Lo usan el comando run-pqr y, más adelante, la página: así los dos parten del mismo resultado.
"""
from dataclasses import dataclass
from pathlib import Path

from pqr.evaluacion import evaluar_casos
from pqr.indicadores import Indicadores, calcular_indicadores
from pqr.lectura import leer_config, leer_escenario, leer_eventos
from pqr.modelo import Escenario, Evaluacion, Rechazo
from pqr.motor import procesar_eventos


@dataclass(frozen=True)
class ResultadoPQR:
    escenario: Escenario
    evaluaciones: list[Evaluacion]
    rechazos: list[Rechazo]
    indicadores: Indicadores


def procesar_escenario(carpeta_escenario: Path, carpeta_data: Path) -> ResultadoPQR:
    config = leer_config(carpeta_data)
    escenario = leer_escenario(carpeta_escenario)
    motor = procesar_eventos(leer_eventos(carpeta_escenario), escenario.evaluar_en, config)
    evaluaciones = evaluar_casos(motor.casos, escenario.evaluar_en, config)
    indicadores = calcular_indicadores(evaluaciones, escenario.mes_indicador)
    return ResultadoPQR(escenario, evaluaciones, motor.rechazos, indicadores)
