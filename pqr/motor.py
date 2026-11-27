"""El motor de la Parte A: procesa los eventos en orden y construye los casos (reglas 3, 4, 7 y 9).

Para cada evento: buscar su caso -> validar (validaciones.py) -> aplicar o rechazar.
El origen y el plazo se calculan en origen.py y plazos.py; aquí solo se llaman.
"""
from dataclasses import dataclass
from datetime import datetime

from pqr.modelo import Caso, Config, Evento, Rechazo
from pqr.origen import detectar_origen
from pqr.plazos import calcular_plazo
from pqr.validaciones import CAMBIO_ORIGEN, PROCEDENCIA, RADICADA, RESPUESTA, motivo_rechazo


@dataclass
class ResultadoMotor:
    casos: dict[str, Caso]       # por radicado
    rechazos: list[Rechazo]      # en el orden en que se procesaron


def ordenar_eventos(eventos: list[Evento]) -> list[Evento]:
    """Regla 3: por instante real (el mismo momento aunque se escriba con otro offset); en empate, el id menor."""
    return sorted(eventos, key=lambda e: (e.instante, e.id))


def procesar_eventos(eventos: list[Evento], evaluar_en: datetime, config: Config) -> ResultadoMotor:
    casos: dict[str, Caso] = {}
    rechazos: list[Rechazo] = []
    for evento in ordenar_eventos(eventos):
        if evento.instante > evaluar_en:
            continue   # todavía no ha ocurrido en el "ahora" del escenario (uno exactamente en evaluar_en sí cuenta)
        caso = casos.get(evento.radicado)
        motivo = motivo_rechazo(evento, caso)
        if motivo is not None:
            rechazos.append(Rechazo(evento, motivo))   # un evento rechazado no cambia nada
        else:
            aplicar_evento(evento, caso, casos, config)
    return ResultadoMotor(casos, rechazos)


def aplicar_evento(evento: Evento, caso: Caso | None, casos: dict[str, Caso], config: Config) -> None:
    """Aplica un evento ya aceptado por las validaciones."""
    if evento.evento == RADICADA:
        casos[evento.radicado] = abrir_caso(evento, config)
    elif evento.evento == PROCEDENCIA:
        caso.procedente = evento.valor                      # regla 9: vale la última aceptada
    elif evento.evento == CAMBIO_ORIGEN:
        caso.origen = evento.valor                          # regla 7: siempre se recalcula,
        caso.plazo = plazo_del_caso(caso.origen, caso.recibida, config)   # desde la recepción original
    elif evento.evento == RESPUESTA:
        caso.respondida_el = evento.instante                # cierra el caso: no hay reaperturas


def abrir_caso(evento: Evento, config: Config) -> Caso:
    origen = detectar_origen(evento.canal, evento.remitente, evento.asunto, config.dominios_eps)
    return Caso(radicado=evento.radicado, origen=origen, tipo=evento.tipo, recibida=evento.instante,
                plazo=plazo_del_caso(origen, evento.instante, config))


def plazo_del_caso(origen: str, recibida: datetime, config: Config) -> datetime:
    return calcular_plazo(origen, recibida, config.dias_habiles_usuario, config.horas_eps, config.festivos)
