import ast
import re
import subprocess
import sys
import tempfile
import unittest
from datetime import timedelta
from decimal import Decimal
from pathlib import Path

from comun.archivos import leer_csv
from pqr.fechas import a_bogota
from pqr.indicadores import FORMULA_OPORTUNIDAD, Indicadores
from pqr.modelo import Caso, Escenario, Evaluacion
from pqr.pagina import casos_abiertos_por_urgencia, generar_html, texto_tiempo_restante
from pqr.proceso import ResultadoPQR, procesar_escenario

RAIZ = Path(__file__).resolve().parents[2]
DATA = RAIZ / "data/A_plazos-pqr"
ESCENARIO = DATA / "escenario_publico"
AHORA = a_bogota("2026-11-18T08:00:00-05:00")


def evaluacion(radicado, plazo, estado="abierta", semaforo="amarillo", origen="usuario", restante=None, dias=None):
    caso = Caso(radicado=radicado, origen=origen, tipo="queja", recibida=a_bogota("2026-10-01T10:00:00-05:00"),
                plazo=a_bogota(plazo), respondida_el=AHORA if estado == "respondida" else None)
    return Evaluacion(caso, estado, "si" if estado == "respondida" else None,
                      semaforo if estado == "abierta" else None, restante, dias)


def resultado(evaluaciones, indicadores=Indicadores(16, 13, Decimal("81.3"), 0)):
    return ResultadoPQR(Escenario("prueba", AHORA, "2026-10"), evaluaciones, [], indicadores)


def radicados_en(html):
    return re.findall(r'data-radicado="([^"]+)"', html)


class TestListaDeCasos(unittest.TestCase):
    def test_solo_aparecen_los_casos_abiertos(self):
        html = generar_html(resultado([evaluacion("A", "2026-11-20T23:59:59-05:00", dias=2),
                                       evaluacion("B", "2026-11-19T23:59:59-05:00", estado="respondida")]))
        self.assertEqual(radicados_en(html), ["A"])

    def test_ordenados_por_plazo_y_vencidos_primero(self):
        evaluaciones = [
            evaluacion("VERDE", "2026-12-01T23:59:59-05:00", semaforo="verde", dias=9),
            evaluacion("EPS", "2026-11-18T20:00:00-05:00", semaforo="rojo", origen="tutela", restante=timedelta(hours=12)),
            evaluacion("VENCIDA", "2026-11-13T23:59:59-05:00", semaforo="vencida", dias=0),
            evaluacion("ROJO", "2026-11-19T23:59:59-05:00", semaforo="rojo", dias=1),
        ]
        self.assertEqual([e.caso.radicado for e in casos_abiertos_por_urgencia(evaluaciones)],
                         ["VENCIDA", "EPS", "ROJO", "VERDE"])
        self.assertEqual(radicados_en(generar_html(resultado(evaluaciones))), ["VENCIDA", "EPS", "ROJO", "VERDE"])

    def test_semaforo_como_palabra_y_color(self):
        html = generar_html(resultado([evaluacion("A", "2026-11-19T23:59:59-05:00", semaforo="rojo", dias=1)]))
        self.assertIn('class="caso rojo"', html)
        self.assertIn('<span class="semaforo">Rojo</span>', html)

    def test_lista_vacia(self):
        self.assertIn("No hay PQR abiertas", generar_html(resultado([])))


class TestTiempoRestante(unittest.TestCase):
    def test_eps_en_horas_y_minutos(self):
        e = evaluacion("A", "2026-11-19T10:30:00-05:00", origen="tutela", restante=timedelta(hours=26, minutes=30))
        self.assertEqual(texto_tiempo_restante(e), "26 h 30 min")

    def test_eps_trunca_los_segundos(self):
        e = evaluacion("A", "2026-11-18T08:01:59-05:00", origen="tutela", restante=timedelta(minutes=1, seconds=59))
        self.assertEqual(texto_tiempo_restante(e), "0 h 1 min")

    def test_eps_vencida(self):
        e = evaluacion("A", "2026-11-12T09:00:00-05:00", semaforo="vencida", origen="tutela",
                       restante=timedelta(hours=-143))
        self.assertEqual(texto_tiempo_restante(e), "Venció hace 143 h 0 min")

    def test_usuario_en_dias_habiles(self):
        self.assertEqual(texto_tiempo_restante(evaluacion("A", "2026-11-24T23:59:59-05:00", dias=4)), "4 días hábiles")
        self.assertEqual(texto_tiempo_restante(evaluacion("A", "2026-11-19T23:59:59-05:00", dias=1)), "1 día hábil")
        self.assertEqual(texto_tiempo_restante(evaluacion("A", "2026-11-18T23:59:59-05:00", semaforo="rojo", dias=0)), "Vence hoy")

    def test_usuario_vencido_muestra_la_fecha_del_plazo(self):
        e = evaluacion("A", "2026-11-13T23:59:59-05:00", semaforo="vencida", dias=0)
        self.assertEqual(texto_tiempo_restante(e), "Venció el 13/11/2026")


class TestIndicador(unittest.TestCase):
    def test_muestra_los_valores_de_indicadores_py(self):
        html = generar_html(resultado([], Indicadores(16, 13, Decimal("81.3"), 0)))
        self.assertIn("81,3 %", html)
        self.assertIn("13 respondidas a tiempo de 16", html)
        self.assertIn(FORMULA_OPORTUNIDAD, html)
        self.assertIn("octubre de 2026", html)

    def test_sin_casos_en_el_mes(self):
        self.assertIn("Sin casos que venzan en el mes", generar_html(resultado([], Indicadores(0, 0, None, 0))))


class TestSinLogicaDuplicada(unittest.TestCase):
    def test_muestra_lo_que_dice_la_evaluacion_sin_recalcular(self):
        # Una evaluación inventada e "incoherente" (plazo vencido pero semáforo verde y 7 días):
        # la página la muestra tal cual, porque no recalcula nada.
        e = evaluacion("A", "2026-01-01T23:59:59-05:00", semaforo="verde", dias=7)
        html = generar_html(resultado([e]))
        self.assertIn('<span class="semaforo">Verde</span>', html)
        self.assertIn("7 días hábiles", html)

    def test_no_importa_modulos_de_reglas(self):
        arbol = ast.parse((RAIZ / "pqr/pagina.py").read_text(encoding="utf-8"))
        importados = {n.module for n in ast.walk(arbol) if isinstance(n, ast.ImportFrom)}
        for modulo in ["pqr.plazos", "pqr.origen", "pqr.validaciones", "pqr.motor", "pqr.fechas", "comun.redondeo"]:
            self.assertNotIn(modulo, importados)


class TestEscenarioPublico(unittest.TestCase):
    def test_los_abiertos_de_casos_csv_en_orden_de_plazo_y_con_su_semaforo(self):
        html = generar_html(procesar_escenario(ESCENARIO, DATA))
        abiertos = sorted((f for f in leer_csv(ESCENARIO / "esperado/casos.csv") if f["estado"] == "abierta"),
                          key=lambda f: a_bogota(f["plazo"]))
        self.assertEqual(radicados_en(html), [f["radicado"] for f in abiertos])
        for f in abiertos:
            self.assertRegex(html, rf'class="caso {f["semaforo"]}" data-radicado="{f["radicado"]}"')
        self.assertIn("69,2 %", html)
        self.assertIn("9 respondidas a tiempo de 13", html)

    def test_comando_pagina_pqr(self):
        with tempfile.TemporaryDirectory() as tmp:
            archivo = Path(tmp) / "sub" / "pagina.html"
            proceso = subprocess.run([sys.executable, str(RAIZ / "main.py"), "pagina-pqr", str(ESCENARIO), str(archivo),
                                      "--data", str(DATA)], capture_output=True, text=True)
            self.assertEqual(proceso.returncode, 0, proceso.stderr)
            html = archivo.read_text(encoding="utf-8")
        self.assertIn('<html lang="es">', html)
        self.assertIn('name="viewport"', html)
        self.assertEqual(len(radicados_en(html)), 8)


if __name__ == "__main__":
    unittest.main()
