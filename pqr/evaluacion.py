"""Reglas 10 y 11: cómo está cada caso en el instante evaluar_en.

Estado y a_tiempo son hechos sobre la respuesta; el semáforo es la urgencia de un caso abierto.
"""
from datetime import datetime, timedelta

from pqr.fechas import BOGOTA, contar_dias_habiles
from pqr.modelo import Caso, Config, Evaluacion
from pqr.origen import ORIGENES_EPS

RESPONDIDA = "respondida"
ABIERTA = "abierta"
SI = "si"
NO = "no"
VENCIDA = "vencida"
ROJO = "rojo"
AMARILLO = "amarillo"
VERDE = "verde"


def evaluar_casos(casos: dict[str, Caso], evaluar_en: datetime, config: Config) -> list[Evaluacion]:
    """Una evaluación por caso, en orden de radicado."""
    return [evaluar_caso(casos[radicado], evaluar_en, config) for radicado in sorted(casos)]


def evaluar_caso(caso: Caso, evaluar_en: datetime, config: Config) -> Evaluacion:
    if caso.respondida_el is not None:
        return Evaluacion(caso, RESPONDIDA, a_tiempo(caso), semaforo=None)
    if caso.origen in ORIGENES_EPS:
        restante = caso.plazo - evaluar_en
        return Evaluacion(caso, ABIERTA, None, semaforo_eps(evaluar_en, caso.plazo, restante, config),
                          tiempo_restante=restante)
    dias = dias_habiles_restantes(caso, evaluar_en, config)
    return Evaluacion(caso, ABIERTA, None, semaforo_usuario(evaluar_en, caso.plazo, dias, config),
                      dias_habiles_restantes=dias)


def a_tiempo(caso: Caso) -> str:
    """Regla 10: a tiempo si la respuesta llegó en o antes del plazo (comparando instantes, al segundo)."""
    return SI if caso.respondida_el <= caso.plazo else NO


def dias_habiles_restantes(caso: Caso, evaluar_en: datetime, config: Config) -> int:
    """Días hábiles d con fecha(evaluar_en) < d <= fecha(plazo), con las fechas en Bogotá."""
    return contar_dias_habiles(evaluar_en.astimezone(BOGOTA).date(), caso.plazo.astimezone(BOGOTA).date(),
                               config.festivos)


def esta_vencida(evaluar_en: datetime, plazo: datetime) -> bool:
    """Vencida solo si evaluar_en es estrictamente posterior al plazo (en el plazo exacto aún no ha vencido)."""
    return evaluar_en > plazo


def semaforo_eps(evaluar_en: datetime, plazo: datetime, restante: timedelta, config: Config) -> str:
    """Regla 11 para EPS: vencida, rojo (24 h o menos) o amarillo. Nunca verde."""
    if esta_vencida(evaluar_en, plazo):
        return VENCIDA
    return ROJO if restante <= timedelta(hours=config.rojo_horas_eps) else AMARILLO


def semaforo_usuario(evaluar_en: datetime, plazo: datetime, dias: int, config: Config) -> str:
    """Regla 11 para usuario: vencida, o según los días hábiles que quedan (límites incluidos)."""
    if esta_vencida(evaluar_en, plazo):
        return VENCIDA
    if dias <= config.rojo_dias_habiles:
        return ROJO
    if dias <= config.amarillo_dias_habiles:
        return AMARILLO
    return VERDE
