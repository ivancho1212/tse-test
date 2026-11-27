"""Página «¿Qué PQR vencen primero?». Solo presenta: recibe el ResultadoPQR ya calculado y no aplica reglas.

Estado, semáforo, tiempo restante e indicadores vienen de evaluacion.py e indicadores.py vía proceso.py.
Aquí solo se elige qué mostrar, en qué orden y con qué palabras.
"""
from datetime import timedelta
from decimal import Decimal
from html import escape

from pqr.evaluacion import ABIERTA
from pqr.indicadores import FORMULA_OPORTUNIDAD
from pqr.modelo import Evaluacion
from pqr.proceso import ResultadoPQR

SEMAFOROS = {"vencida": "Vencida", "rojo": "Rojo", "amarillo": "Amarillo", "verde": "Verde"}
TIPOS = {"peticion": "Petición", "queja": "Queja", "reclamo": "Reclamo", "sugerencia": "Sugerencia",
         "felicitacion": "Felicitación"}
ORIGENES = {"usuario": "Usuario", "tutela": "EPS · Tutela", "supersalud": "EPS · Supersalud",
            "eps_juridico": "EPS · Jurídico"}
MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre",
         "noviembre", "diciembre"]


def casos_abiertos_por_urgencia(evaluaciones: list[Evaluacion]) -> list[Evaluacion]:
    """Solo los abiertos, el plazo más cercano primero (así los vencidos quedan arriba)."""
    abiertos = [e for e in evaluaciones if e.estado == ABIERTA]
    return sorted(abiertos, key=lambda e: (e.caso.plazo, e.caso.radicado))


def texto_tiempo_restante(e: Evaluacion) -> str:
    """Horas y minutos para EPS, días hábiles para usuario, con los valores que ya trae la evaluación."""
    if e.tiempo_restante is not None:
        return _texto_horas(e.tiempo_restante)
    if e.semaforo == "vencida":
        return f"Venció el {e.caso.plazo:%d/%m/%Y}"
    if e.dias_habiles_restantes == 0:
        return "Vence hoy"
    return "1 día hábil" if e.dias_habiles_restantes == 1 else f"{e.dias_habiles_restantes} días hábiles"


def _texto_horas(restante: timedelta) -> str:
    """Minutos completos (se trunca: nunca se muestra más tiempo del que queda). Negativo = ya venció."""
    minutos = int(abs(restante).total_seconds() // 60)
    horas_y_minutos = f"{minutos // 60} h {minutos % 60} min"
    return f"Venció hace {horas_y_minutos}" if restante < timedelta(0) else horas_y_minutos


def texto_mes(mes: str) -> str:
    anio, numero = mes.split("-")
    return f"{MESES[int(numero) - 1]} de {anio}"


def texto_porcentaje(valor: Decimal | None) -> str:
    return "Sin casos que venzan en el mes" if valor is None else f"{valor}".replace(".", ",") + " %"


def generar_html(resultado: ResultadoPQR) -> str:
    abiertos = casos_abiertos_por_urgencia(resultado.evaluaciones)
    filas = "\n".join(_tarjeta(e) for e in abiertos) or '<p class="vacio">No hay PQR abiertas.</p>'
    i = resultado.indicadores
    return PLANTILLA.format(
        evaluado_en=f"{resultado.escenario.evaluar_en:%d/%m/%Y %H:%M}",
        total=len(abiertos),
        casos=filas,
        mes=escape(texto_mes(resultado.escenario.mes_indicador)),
        oportunidad=escape(texto_porcentaje(i.oportunidad_pct)),
        formula=escape(FORMULA_OPORTUNIDAD),
        a_tiempo=i.respondidas_a_tiempo,
        vencen=i.vencen_en_el_mes,
    )


def _tarjeta(e: Evaluacion) -> str:
    c = e.caso
    return (f'<li class="caso {e.semaforo}" data-radicado="{escape(c.radicado)}">'
            f'<span class="semaforo">{SEMAFOROS[e.semaforo]}</span>'
            f'<strong class="radicado">{escape(c.radicado)}</strong>'
            f'<span class="detalle">{escape(TIPOS.get(c.tipo, c.tipo))} · {escape(ORIGENES.get(c.origen, c.origen))}</span>'
            f'<span class="tiempo">{escape(texto_tiempo_restante(e))}</span></li>')


PLANTILLA = """<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>¿Qué PQR vencen primero?</title>
<style>
  body {{ font-family: system-ui, sans-serif; margin: 0 auto; max-width: 720px; padding: 16px; color: #1f2328; background: #fff; }}
  h1 {{ font-size: 1.4rem; margin: 0 0 4px; }}
  h2 {{ font-size: 1.1rem; margin: 24px 0 8px; }}
  .nota {{ color: #57606a; margin: 0 0 16px; font-size: .9rem; }}
  ul {{ list-style: none; padding: 0; margin: 0; }}
  .caso {{ display: grid; grid-template-columns: auto 1fr auto; gap: 2px 12px; align-items: center;
           border: 1px solid #d0d7de; border-left-width: 8px; border-radius: 8px; padding: 10px 12px; margin-bottom: 8px; }}
  .semaforo {{ grid-row: span 2; font-weight: 700; padding: 4px 8px; border-radius: 6px; color: #fff; min-width: 5.5em; text-align: center; }}
  .radicado {{ font-size: 1rem; }}
  .detalle {{ grid-column: 2; color: #57606a; font-size: .9rem; }}
  .tiempo {{ grid-row: 1 / span 2; grid-column: 3; text-align: right; font-weight: 600; }}
  .vencida {{ border-left-color: #6e1a1a; }} .vencida .semaforo {{ background: #6e1a1a; }}
  .rojo {{ border-left-color: #cf222e; }} .rojo .semaforo {{ background: #cf222e; }}
  .amarillo {{ border-left-color: #bf8700; }} .amarillo .semaforo {{ background: #f2c94c; color: #3b2f00; }}
  .verde {{ border-left-color: #1a7f37; }} .verde .semaforo {{ background: #1a7f37; }}
  .indicador {{ border: 1px solid #d0d7de; border-radius: 8px; padding: 12px; }}
  .valor {{ font-size: 2rem; font-weight: 700; margin: 0; }}
  @media (max-width: 480px) {{ .caso {{ grid-template-columns: auto 1fr; }} .tiempo {{ grid-row: auto; grid-column: 2; text-align: left; }} }}
</style>
</head>
<body>
<h1>¿Qué PQR vencen primero?</h1>
<p class="nota">Situación al {evaluado_en} (hora de Bogotá). {total} PQR abiertas, la más urgente arriba.</p>
<ul>
{casos}
</ul>
<h2>Oportunidad de {mes}</h2>
<section class="indicador">
  <p class="valor" data-oportunidad>{oportunidad}</p>
  <p>{a_tiempo} respondidas a tiempo de {vencen} que vencían en el mes.</p>
  <p class="nota">Fórmula: {formula}</p>
</section>
</body>
</html>
"""
