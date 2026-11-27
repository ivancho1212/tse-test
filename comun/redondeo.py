"""Redondeo half up y porcentajes.

Se usa Decimal porque los float no guardan exactamente valores como 6.25 o 81.25:
round(81.25, 1) puede dar 81.2. El enunciado exige half up (81.25 -> 81.3).
"""
from decimal import ROUND_HALF_UP, Decimal


def redondear_half_up(valor: Decimal, decimales: int) -> Decimal:
    return valor.quantize(Decimal(1).scaleb(-decimales), rounding=ROUND_HALF_UP)


def porcentaje(numerador: int, denominador: int, decimales: int) -> Decimal | None:
    """numerador / denominador x 100, redondeado half up. None si el denominador es 0."""
    if denominador == 0:
        return None
    return redondear_half_up(Decimal(numerador) * 100 / Decimal(denominador), decimales)
