"""Regla 12: indicadores del mes, calculados a partir de las evaluaciones (no se recalcula nada del caso)."""
from dataclasses import dataclass
from decimal import Decimal

from comun.redondeo import porcentaje
from pqr.evaluacion import SI, VENCIDA
from pqr.fechas import BOGOTA, formatear
from pqr.modelo import Caso, Escenario, Evaluacion

DECIMALES_OPORTUNIDAD = 1
FORMULA_OPORTUNIDAD = "respondidas_a_tiempo / vencen_en_el_mes × 100"


@dataclass(frozen=True)
class Indicadores:
    vencen_en_el_mes: int
    respondidas_a_tiempo: int
    oportunidad_pct: Decimal | None     # None si ningún caso vence en el mes
    abiertas_vencidas: int


def calcular_indicadores(evaluaciones: list[Evaluacion], mes: str) -> Indicadores:
    del_mes = [e for e in evaluaciones if vence_en_el_mes(e.caso, mes)]
    a_tiempo = sum(1 for e in del_mes if e.a_tiempo == SI)   # un caso abierto tiene a_tiempo None: no cuenta
    return Indicadores(
        vencen_en_el_mes=len(del_mes),
        respondidas_a_tiempo=a_tiempo,
        oportunidad_pct=porcentaje(a_tiempo, len(del_mes), DECIMALES_OPORTUNIDAD),
        abiertas_vencidas=sum(1 for e in evaluaciones if e.semaforo == VENCIDA),   # solo los abiertos tienen semáforo
    )


def vence_en_el_mes(caso: Caso, mes: str) -> bool:
    """El plazo cae en el mes "YYYY-MM" según su fecha en Bogotá (respondido o no)."""
    return caso.plazo.astimezone(BOGOTA).strftime("%Y-%m") == mes


def como_json(indicadores: Indicadores, escenario: Escenario) -> dict:
    """El contenido exacto de indicadores.json."""
    valor = indicadores.oportunidad_pct
    return {
        "escenario": escenario.nombre,
        "evaluado_en": formatear(escenario.evaluar_en),
        "mes": escenario.mes_indicador,
        "oportunidad": {
            "formula": FORMULA_OPORTUNIDAD,
            "vencen_en_el_mes": indicadores.vencen_en_el_mes,
            "respondidas_a_tiempo": indicadores.respondidas_a_tiempo,
            "valor_pct": float(valor) if valor is not None else None,
        },
        "abiertas_vencidas": indicadores.abiertas_vencidas,
    }
