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
        resumen=_resumen(abiertos),
        casos=filas,
        mes=escape(texto_mes(resultado.escenario.mes_indicador)),
        oportunidad=escape(texto_porcentaje(i.oportunidad_pct)),
        barra=i.oportunidad_pct if i.oportunidad_pct is not None else 0,
        formula=escape(FORMULA_OPORTUNIDAD),
        a_tiempo=i.respondidas_a_tiempo,
        vencen=i.vencen_en_el_mes,
    )


def _resumen(abiertos: list[Evaluacion]) -> str:
    """Cuántos casos abiertos hay de cada color (solo cuenta lo que ya trae la evaluación)."""
    return "\n".join(
        f'<div class="conteo {clave}"><span class="numero">{sum(1 for e in abiertos if e.semaforo == clave)}</span>'
        f'<span class="etiqueta">{nombre}</span></div>'
        for clave, nombre in SEMAFOROS.items()
    )


def _tarjeta(e: Evaluacion) -> str:
    c = e.caso
    return (f'<li class="caso {e.semaforo}" data-radicado="{escape(c.radicado)}">'
            f'<span class="semaforo">{SEMAFOROS[e.semaforo]}</span>'
            f'<div class="datos"><strong class="radicado">{escape(c.radicado)}</strong>'
            f'<span class="detalle">{escape(TIPOS.get(c.tipo, c.tipo))} · {escape(ORIGENES.get(c.origen, c.origen))}</span></div>'
            f'<div class="plazo"><span class="tiempo">{escape(texto_tiempo_restante(e))}</span>'
            f'<span class="vence">Plazo: {c.plazo:%d/%m/%Y %H:%M}</span></div></li>')


PLANTILLA = """<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>¿Qué PQR vencen primero?</title>
<style>
  :root {{
    --fondo: #f4f6f9; --tarjeta: #ffffff; --texto: #18202b; --suave: #5f6b7a; --borde: #e3e8ee;
    --sombra: 0 1px 2px rgba(16, 24, 40, .06), 0 4px 12px rgba(16, 24, 40, .05);
    --vencida: #7a1f2b; --vencida-fondo: #f9e6e8; --rojo: #d92d20; --rojo-fondo: #fdecea;
    --amarillo: #b54708; --amarillo-fondo: #fef4e6; --verde: #067647; --verde-fondo: #e7f6ee;
    --acento: #1d4ed8;
  }}
  @media (prefers-color-scheme: dark) {{
    :root {{
      --fondo: #0f141a; --tarjeta: #171e27; --texto: #e6ebf1; --suave: #98a4b3; --borde: #263140;
      --sombra: none; --vencida: #f29aa6; --vencida-fondo: #3a1d23; --rojo: #ff8a80; --rojo-fondo: #3b1f1d;
      --amarillo: #f5b860; --amarillo-fondo: #3a2c17; --verde: #6fd3a0; --verde-fondo: #173326; --acento: #7aa2ff;
    }}
  }}
  * {{ box-sizing: border-box; }}
  body {{ margin: 0; background: var(--fondo); color: var(--texto);
          font: 15px/1.45 system-ui, -apple-system, "Segoe UI", Roboto, sans-serif; }}
  main {{ max-width: 960px; margin: 0 auto; padding: 24px 16px 40px; }}
  header {{ margin-bottom: 20px; }}
  h1 {{ font-size: 1.6rem; letter-spacing: -.01em; margin: 0 0 4px; }}
  h2 {{ font-size: .8rem; text-transform: uppercase; letter-spacing: .06em; color: var(--suave); margin: 0 0 12px; }}
  .nota {{ color: var(--suave); margin: 0; }}
  .resumen {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 10px; margin: 18px 0 0; }}
  .conteo {{ background: var(--tarjeta); border: 1px solid var(--borde); border-radius: 12px; padding: 10px 12px;
             box-shadow: var(--sombra); border-top: 4px solid; }}
  .conteo .numero {{ display: block; font-size: 1.5rem; font-weight: 700; }}
  .conteo .etiqueta {{ color: var(--suave); font-size: .85rem; }}
  .conteo.vencida {{ border-top-color: var(--vencida); }} .conteo.rojo {{ border-top-color: var(--rojo); }}
  .conteo.amarillo {{ border-top-color: var(--amarillo); }} .conteo.verde {{ border-top-color: var(--verde); }}
  .contenido {{ display: grid; grid-template-columns: 1fr 300px; gap: 20px; align-items: start; }}
  ul {{ list-style: none; padding: 0; margin: 0; display: grid; gap: 10px; }}
  .caso {{ display: grid; grid-template-columns: 92px 1fr auto; gap: 14px; align-items: center;
           background: var(--tarjeta); border: 1px solid var(--borde); border-left: 5px solid; border-radius: 12px;
           padding: 12px 16px; box-shadow: var(--sombra); }}
  .semaforo {{ justify-self: start; display: inline-flex; align-items: center; gap: 6px; font-size: .8rem;
               font-weight: 700; padding: 4px 10px; border-radius: 999px; }}
  .semaforo::before {{ content: ""; width: 8px; height: 8px; border-radius: 50%; background: currentColor; }}
  .datos {{ display: flex; flex-direction: column; min-width: 0; }}
  .radicado {{ font-size: 1.02rem; font-variant-numeric: tabular-nums; }}
  .detalle {{ color: var(--suave); font-size: .9rem; }}
  .plazo {{ display: flex; flex-direction: column; text-align: right; }}
  .tiempo {{ font-weight: 700; font-variant-numeric: tabular-nums; }}
  .vence {{ color: var(--suave); font-size: .8rem; }}
  .vencida {{ border-left-color: var(--vencida); }} .vencida .semaforo {{ color: var(--vencida); background: var(--vencida-fondo); }}
  .vencida .tiempo {{ color: var(--vencida); }}
  .rojo {{ border-left-color: var(--rojo); }} .rojo .semaforo {{ color: var(--rojo); background: var(--rojo-fondo); }}
  .amarillo {{ border-left-color: var(--amarillo); }} .amarillo .semaforo {{ color: var(--amarillo); background: var(--amarillo-fondo); }}
  .verde {{ border-left-color: var(--verde); }} .verde .semaforo {{ color: var(--verde); background: var(--verde-fondo); }}
  .indicador {{ background: var(--tarjeta); border: 1px solid var(--borde); border-radius: 12px; padding: 18px;
                box-shadow: var(--sombra); position: sticky; top: 16px; }}
  .valor {{ font-size: 2.6rem; font-weight: 800; letter-spacing: -.02em; margin: 0; color: var(--acento); }}
  .barra {{ height: 8px; background: var(--borde); border-radius: 999px; overflow: hidden; margin: 10px 0 14px; }}
  .barra span {{ display: block; height: 100%; background: var(--acento); border-radius: 999px; }}
  .indicador p {{ margin: 0 0 8px; }}
  .formula {{ font-family: ui-monospace, Consolas, monospace; font-size: .8rem; color: var(--suave);
              background: var(--fondo); border-radius: 8px; padding: 8px 10px; margin-top: 12px !important; }}
  .vacio {{ color: var(--suave); background: var(--tarjeta); border-radius: 12px; padding: 24px; text-align: center; }}
  @media (max-width: 760px) {{
    .contenido {{ grid-template-columns: 1fr; }}
    .indicador {{ position: static; order: -1; }}
  }}
  @media (max-width: 480px) {{
    h1 {{ font-size: 1.3rem; }}
    .resumen {{ grid-template-columns: repeat(2, 1fr); }}
    .caso {{ grid-template-columns: 1fr auto; gap: 8px 12px; }}
    .semaforo {{ grid-column: 1 / -1; }}
  }}
</style>
</head>
<body>
<main>
<header>
  <h1>¿Qué PQR vencen primero?</h1>
  <p class="nota">Situación al {evaluado_en} (hora de Bogotá). {total} PQR abiertas, la más urgente arriba.</p>
  <div class="resumen">
{resumen}
  </div>
</header>
<div class="contenido">
  <section>
    <h2>PQR abiertas</h2>
    <ul>
{casos}
    </ul>
  </section>
  <aside class="indicador">
    <h2>Oportunidad de {mes}</h2>
    <p class="valor" data-oportunidad>{oportunidad}</p>
    <div class="barra"><span style="width: {barra}%"></span></div>
    <p>{a_tiempo} respondidas a tiempo de {vencen} que vencían en el mes.</p>
    <p class="formula">Fórmula: {formula}</p>
  </aside>
</div>
</main>
</body>
</html>
"""
