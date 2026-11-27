import json
import unittest
from decimal import Decimal
from pathlib import Path

from pqr.evaluacion import evaluar_caso, evaluar_casos
from pqr.fechas import a_bogota
from pqr.indicadores import calcular_indicadores, como_json
from pqr.lectura import leer_config, leer_escenario, leer_eventos
from pqr.modelo import Caso
from pqr.motor import procesar_eventos

DATA = Path(__file__).resolve().parents[2] / "data/A_plazos-pqr"
CONFIG = leer_config(DATA)
AHORA = a_bogota("2026-11-18T08:00:00-05:00")
MES = "2026-10"


def evaluado(plazo, respondida=None, origen="usuario", n=1):
    caso = Caso(radicado=f"PQR-{n:04d}", origen=origen, tipo="peticion", recibida=a_bogota("2026-10-01T10:00:00-05:00"),
                plazo=a_bogota(plazo), respondida_el=a_bogota(respondida) if respondida else None)
    return evaluar_caso(caso, AHORA, CONFIG)


A_TIEMPO = lambda n=1: evaluado("2026-10-26T23:59:59-05:00", "2026-10-20T10:00:00-05:00", n=n)
TARDE = lambda n=1: evaluado("2026-10-26T23:59:59-05:00", "2026-10-29T10:00:00-05:00", n=n)
ABIERTO_DEL_MES = lambda n=1: evaluado("2026-10-30T23:59:59-05:00", n=n)


class TestIndicadores(unittest.TestCase):
    def test_vence_en_el_mes_y_responde_a_tiempo(self):
        i = calcular_indicadores([A_TIEMPO()], MES)
        self.assertEqual((i.vencen_en_el_mes, i.respondidas_a_tiempo, i.oportunidad_pct), (1, 1, Decimal("100.0")))

    def test_vence_en_el_mes_y_responde_tarde(self):
        i = calcular_indicadores([TARDE()], MES)
        self.assertEqual((i.vencen_en_el_mes, i.respondidas_a_tiempo, i.oportunidad_pct), (1, 0, Decimal("0.0")))

    def test_vence_en_el_mes_y_sigue_abierto_cuenta_como_vencido_no_a_tiempo(self):
        i = calcular_indicadores([ABIERTO_DEL_MES(), A_TIEMPO(2)], MES)
        self.assertEqual((i.vencen_en_el_mes, i.respondidas_a_tiempo, i.oportunidad_pct), (2, 1, Decimal("50.0")))

    def test_vence_fuera_del_mes_no_cuenta(self):
        noviembre = evaluado("2026-11-03T23:59:59-05:00", "2026-10-20T10:00:00-05:00")
        septiembre = evaluado("2026-09-30T23:59:59-05:00", "2026-09-20T10:00:00-05:00", n=2)
        self.assertEqual(calcular_indicadores([noviembre, septiembre], MES).vencen_en_el_mes, 0)

    def test_el_mes_del_plazo_se_toma_en_hora_de_bogota(self):
        # 03:00Z del 1 nov es el 31 oct a las 22:00 en Bogotá: vence en octubre.
        eps = evaluado("2026-11-01T03:00:00Z", "2026-10-31T10:00:00-05:00", origen="tutela")
        self.assertEqual(calcular_indicadores([eps], MES).vencen_en_el_mes, 1)

    def test_abiertas_vencidas_de_cualquier_mes(self):
        vencida_noviembre = evaluado("2026-11-13T23:59:59-05:00", n=2)
        no_vencida = evaluado("2026-11-24T23:59:59-05:00", n=3)
        i = calcular_indicadores([ABIERTO_DEL_MES(), vencida_noviembre, no_vencida, TARDE(4)], MES)
        self.assertEqual(i.abiertas_vencidas, 2)   # la respondida tarde no es "abierta vencida"

    def test_mes_sin_casos_da_null(self):
        i = calcular_indicadores([A_TIEMPO()], "2026-09")
        self.assertEqual((i.vencen_en_el_mes, i.oportunidad_pct), (0, None))
        self.assertIsNone(como_json(i, leer_escenario(DATA / "escenario_publico"))["oportunidad"]["valor_pct"])

    def test_half_up_13_de_16_es_81_3(self):
        # Ejemplo del enunciado: 81.25 -> 81.3 (no 81.2).
        evaluaciones = [A_TIEMPO(n) for n in range(13)] + [TARDE(n) for n in range(13, 16)]
        self.assertEqual(calcular_indicadores(evaluaciones, MES).oportunidad_pct, Decimal("81.3"))


class TestEscenarioPublico(unittest.TestCase):
    def test_igual_a_esperado_indicadores_json(self):
        carpeta = DATA / "escenario_publico"
        escenario = leer_escenario(carpeta)
        casos = procesar_eventos(leer_eventos(carpeta), escenario.evaluar_en, CONFIG).casos
        indicadores = calcular_indicadores(evaluar_casos(casos, escenario.evaluar_en, CONFIG), escenario.mes_indicador)
        esperado = json.loads((carpeta / "esperado/indicadores.json").read_text(encoding="utf-8"))
        self.assertEqual(como_json(indicadores, escenario), esperado)


if __name__ == "__main__":
    unittest.main()
