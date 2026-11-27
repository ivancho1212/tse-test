"""Regla 8: si un evento se acepta o con qué motivo se rechaza.

Cada tipo de evento tiene su función. Las comprobaciones se hacen de arriba abajo en el orden del enunciado
y la primera que falla devuelve su motivo. None significa que el evento se acepta.
Los valores se comparan exactamente como vienen: "Queja" o "SI" son inválidos.
"""
from pqr.modelo import Caso, Evento
from pqr.origen import ORIGENES_EPS, USUARIO

RADICADA = "radicada"
PROCEDENCIA = "procedencia"
CAMBIO_ORIGEN = "cambio_origen"
RESPUESTA = "respuesta"

TIPOS_VALIDOS = ("peticion", "queja", "reclamo", "sugerencia", "felicitacion")
TIPOS_CON_PROCEDENCIA = ("queja", "reclamo")
VALORES_PROCEDENCIA = ("si", "no")
ORIGENES_VALIDOS = (USUARIO,) + ORIGENES_EPS


def motivo_rechazo(evento: Evento, caso: Caso | None) -> str | None:
    """`caso` es el caso del radicado en el instante del evento, o None si todavía no existe."""
    if evento.evento == RADICADA:
        return _validar_radicada(evento, caso)
    if caso is None:
        return "no_existe"
    if evento.evento == RESPUESTA:
        return _validar_respuesta(caso)
    if evento.evento == PROCEDENCIA:
        return _validar_procedencia(evento, caso)
    if evento.evento == CAMBIO_ORIGEN:
        return _validar_cambio_origen(evento, caso)
    raise ValueError(f"Tipo de evento desconocido: {evento.evento}")


def _validar_radicada(evento: Evento, caso: Caso | None) -> str | None:
    if caso is not None:
        return "duplicada"
    if evento.tipo not in TIPOS_VALIDOS:
        return "tipo_invalido"
    return None


def _validar_respuesta(caso: Caso) -> str | None:
    if _ya_respondida(caso):
        return "ya_respondida"
    if caso.tipo in TIPOS_CON_PROCEDENCIA and caso.procedente is None:
        return "falta_procedencia"
    return None


def _validar_procedencia(evento: Evento, caso: Caso) -> str | None:
    if caso.tipo not in TIPOS_CON_PROCEDENCIA:
        return "no_aplica"
    if _ya_respondida(caso):
        return "ya_respondida"
    if evento.valor not in VALORES_PROCEDENCIA:
        return "valor_invalido"
    return None


def _validar_cambio_origen(evento: Evento, caso: Caso) -> str | None:
    if _ya_respondida(caso):
        return "ya_respondida"
    if evento.valor not in ORIGENES_VALIDOS:
        return "origen_invalido"
    return None


def _ya_respondida(caso: Caso) -> bool:
    return caso.respondida_el is not None
