"""Escribe los tres archivos de run-pqr en el formato exacto del enunciado. No calcula nada."""
from pathlib import Path

from comun.archivos import escribir_csv, escribir_json
from pqr.fechas import formatear
from pqr.indicadores import como_json
from pqr.modelo import Evaluacion, Rechazo
from pqr.proceso import ResultadoPQR

COLUMNAS_CASOS = ["radicado", "origen", "tipo", "recibida", "plazo", "estado", "semaforo",
                  "respondida_el", "a_tiempo", "procedente"]
COLUMNAS_RECHAZADOS = ["id", "instante", "radicado", "evento", "motivo"]


def escribir_salidas(resultado: ResultadoPQR, carpeta_salida: Path) -> None:
    escribir_csv(carpeta_salida / "casos.csv", COLUMNAS_CASOS, filas_casos(resultado.evaluaciones))
    escribir_csv(carpeta_salida / "rechazados.csv", COLUMNAS_RECHAZADOS, filas_rechazados(resultado.rechazos))
    escribir_json(carpeta_salida / "indicadores.json", como_json(resultado.indicadores, resultado.escenario))


def filas_casos(evaluaciones: list[Evaluacion]) -> list[list[str]]:
    """Una fila por caso, ordenadas por radicado. Lo que no aplica queda como campo vacío."""
    filas = []
    for e in sorted(evaluaciones, key=lambda e: e.caso.radicado):
        c = e.caso
        filas.append([
            c.radicado, c.origen, c.tipo, formatear(c.recibida), formatear(c.plazo), e.estado,
            e.semaforo or "",
            formatear(c.respondida_el) if c.respondida_el else "",
            e.a_tiempo or "",
            c.procedente or "",
        ])
    return filas


def filas_rechazados(rechazos: list[Rechazo]) -> list[list[str]]:
    """Ordenadas por id como número; id, instante, radicado y evento se copian tal como vinieron."""
    return [
        [str(r.evento.id), r.evento.instante_texto, r.evento.radicado, r.evento.evento, r.motivo]
        for r in sorted(rechazos, key=lambda r: r.evento.id)
    ]
