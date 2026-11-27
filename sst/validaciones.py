"""Validación de accidentes (regla 4) y ausencias (regla 5), en el orden exacto del enunciado.

La primera validación que falla da el motivo. Lo aceptado sale ya convertido (Accidente / Ausencia);
lo rechazado sale como Rechazo y no vuelve a usarse.
"""
import re
from datetime import date

from sst.calendario import esta_empleada, fecha_valida
from sst.modelo import Accidente, Ausencia, FilaAccidente, FilaAusencia, Persona, Rechazo

PERSONA_DESCONOCIDA = "persona_desconocida"
FECHA_INVALIDA = "fecha_invalida"
FUERA_DE_CONTRATO = "fuera_de_contrato"
VALOR_INVALIDO = "valor_invalido"
TIPO_INVALIDO = "tipo_invalido"
FECHAS_INVALIDAS = "fechas_invalidas"
SIN_ACCIDENTE = "sin_accidente"
ACCIDENTE_DE_OTRA_PERSONA = "accidente_de_otra_persona"

VALORES_MORTAL = ("si", "no")
ENTERO_NO_NEGATIVO = re.compile(r"[0-9]+")   # '007' sí; '+7', ' 7', '7.0', '-1', '' y dígitos no ASCII no
INCAPACIDAD_LABORAL = "incapacidad_laboral"
TIPOS_DE_AUSENCIA = ("incapacidad_comun", INCAPACIDAD_LABORAL, "vacaciones", "permiso", "licencia")


# ---------- Accidentes (regla 4) ----------

def motivo_accidente(fila: FilaAccidente, personas: dict[str, Persona]) -> str | None:
    if fila.persona not in personas:
        return PERSONA_DESCONOCIDA
    if not fecha_valida(fila.fecha):
        return FECHA_INVALIDA
    if not esta_empleada(personas[fila.persona], date.fromisoformat(fila.fecha)):
        return FUERA_DE_CONTRATO
    if fila.mortal not in VALORES_MORTAL or not ENTERO_NO_NEGATIVO.fullmatch(fila.dias_cargados):
        return VALOR_INVALIDO
    return None


def validar_accidentes(filas: list[FilaAccidente], personas: dict[str, Persona]
                       ) -> tuple[dict[str, Accidente], list[Rechazo]]:
    """Devuelve los accidentes aceptados (por id en texto) y los rechazos."""
    aceptados, rechazos = {}, []
    for fila in filas:
        motivo = motivo_accidente(fila, personas)
        if motivo:
            rechazos.append(Rechazo("accidentes", fila.id, motivo))
        else:
            aceptados[fila.id] = Accidente(fila.id, fila.persona, date.fromisoformat(fila.fecha),
                                           fila.mortal == "si", int(fila.dias_cargados))
    return aceptados, rechazos


# ---------- Ausencias (regla 5) ----------

def motivo_ausencia(fila: FilaAusencia, personas: dict[str, Persona],
                    accidentes_aceptados: dict[str, Accidente]) -> str | None:
    if fila.persona not in personas:
        return PERSONA_DESCONOCIDA
    if fila.tipo not in TIPOS_DE_AUSENCIA:
        return TIPO_INVALIDO
    if not (fecha_valida(fila.desde) and fecha_valida(fila.hasta)) or fila.hasta < fila.desde:
        return FECHAS_INVALIDAS   # con el formato ya comprobado, comparar los textos es comparar las fechas
    if fila.tipo == INCAPACIDAD_LABORAL:
        # Vacío, inexistente o rechazado: en los tres casos no está entre los aceptados. Se compara como texto.
        if fila.accidente_id not in accidentes_aceptados:
            return SIN_ACCIDENTE
        if accidentes_aceptados[fila.accidente_id].persona != fila.persona:
            return ACCIDENTE_DE_OTRA_PERSONA
    if not tiene_algun_dia_empleado(personas[fila.persona], date.fromisoformat(fila.desde),
                                    date.fromisoformat(fila.hasta)):
        return FUERA_DE_CONTRATO
    return None


def tiene_algun_dia_empleado(persona: Persona, desde: date, hasta: date) -> bool:
    """¿Algún día de desde..hasta (cualquier día, también domingos y festivos) está empleada?

    Basta mirar el primer día posible: el más tardío entre `desde` y el ingreso. Si ese día cae dentro del
    intervalo y está empleada, hay al menos uno; si no lo está, ya pasó su retiro y ningún día siguiente sirve.
    """
    primer_dia = max(desde, persona.fecha_ingreso)
    return primer_dia <= hasta and esta_empleada(persona, primer_dia)


def validar_ausencias(filas: list[FilaAusencia], personas: dict[str, Persona],
                      accidentes_aceptados: dict[str, Accidente]) -> tuple[list[Ausencia], list[Rechazo]]:
    """Va después de validar_accidentes: necesita saber qué accidentes quedaron aceptados."""
    aceptadas, rechazos = [], []
    for fila in filas:
        motivo = motivo_ausencia(fila, personas, accidentes_aceptados)
        if motivo:
            rechazos.append(Rechazo("ausencias", fila.id, motivo))
        else:
            accidente_id = fila.accidente_id if fila.tipo == INCAPACIDAD_LABORAL else None
            aceptadas.append(Ausencia(fila.id, fila.persona, fila.tipo, date.fromisoformat(fila.desde),
                                      date.fromisoformat(fila.hasta), accidente_id))
    return aceptadas, rechazos
