"""Lectura de los archivos de la Parte A. Convierte texto en objetos; no aplica reglas de negocio."""
from datetime import date
from pathlib import Path

from comun.archivos import leer_csv, leer_json
from pqr.fechas import a_bogota
from pqr.modelo import Config, Escenario, Evento


def leer_config(carpeta_data: Path) -> Config:
    datos = leer_json(carpeta_data / "config.json")
    festivos = {date.fromisoformat(f["fecha"]) for f in leer_csv(carpeta_data / "festivos_co.csv")}
    return Config(
        dias_habiles_usuario=datos["dias_habiles_usuario"],
        horas_eps=datos["horas_eps"],
        rojo_horas_eps=datos["rojo_horas_eps"],
        rojo_dias_habiles=datos["rojo_dias_habiles"],
        amarillo_dias_habiles=datos["amarillo_dias_habiles"],
        dominios_eps=datos["dominios_eps"],
        festivos=festivos,
    )


def leer_escenario(carpeta_escenario: Path) -> Escenario:
    datos = leer_json(carpeta_escenario / "escenario.json")
    return Escenario(nombre=datos["nombre"], evaluar_en=a_bogota(datos["evaluar_en"]),
                     mes_indicador=datos["mes_indicador"])


def leer_eventos(carpeta_escenario: Path) -> list[Evento]:
    """Cada fila tal como viene; solo se agrega el instante convertido a Bogotá."""
    return [
        Evento(
            id=int(fila["id"]),
            instante_texto=fila["instante"],
            instante=a_bogota(fila["instante"]),
            evento=fila["evento"],
            radicado=fila["radicado"],
            canal=fila["canal"],
            remitente=fila["remitente"],
            asunto=fila["asunto"],
            tipo=fila["tipo"],
            valor=fila["valor"],
        )
        for fila in leer_csv(carpeta_escenario / "eventos.csv")
    ]
