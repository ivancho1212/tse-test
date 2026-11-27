"""El motor sobre el escenario público, comparado con esperado/ (casos y rechazos)."""
import unittest
from pathlib import Path

from comun.archivos import leer_csv
from pqr.evaluacion import evaluar_casos
from pqr.fechas import formatear
from pqr.lectura import leer_config, leer_escenario, leer_eventos
from pqr.motor import procesar_eventos

DATA = Path(__file__).resolve().parents[2] / "data/A_plazos-pqr"
ESCENARIO = DATA / "escenario_publico"


class TestMotorEscenarioPublico(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        escenario = leer_escenario(ESCENARIO)
        config = leer_config(DATA)
        cls.resultado = procesar_eventos(leer_eventos(ESCENARIO), escenario.evaluar_en, config)
        cls.evaluaciones = evaluar_casos(cls.resultado.casos, escenario.evaluar_en, config)

    def test_los_siete_rechazos_esperados(self):
        esperados = {(f["id"], f["instante"], f["radicado"], f["evento"], f["motivo"])
                     for f in leer_csv(ESCENARIO / "esperado/rechazados.csv")}
        obtenidos = {(str(r.evento.id), r.evento.instante_texto, r.evento.radicado, r.evento.evento, r.motivo)
                     for r in self.resultado.rechazos}
        self.assertEqual(obtenidos, esperados)

    def test_los_casos_esperados_con_sus_hechos(self):
        esperados = {f["radicado"]: f for f in leer_csv(ESCENARIO / "esperado/casos.csv")}
        self.assertEqual(set(self.resultado.casos), set(esperados))
        for radicado, caso in self.resultado.casos.items():
            fila = esperados[radicado]
            with self.subTest(radicado=radicado):
                self.assertEqual(caso.origen, fila["origen"])
                self.assertEqual(caso.tipo, fila["tipo"])
                self.assertEqual(formatear(caso.recibida), fila["recibida"])
                self.assertEqual(formatear(caso.plazo), fila["plazo"])
                self.assertEqual(formatear(caso.respondida_el) if caso.respondida_el else "", fila["respondida_el"])
                self.assertEqual(caso.procedente or "", fila["procedente"])

    def test_estado_semaforo_y_a_tiempo_de_cada_caso(self):
        esperados = {f["radicado"]: f for f in leer_csv(ESCENARIO / "esperado/casos.csv")}
        for e in self.evaluaciones:
            fila = esperados[e.caso.radicado]
            with self.subTest(radicado=e.caso.radicado):
                self.assertEqual(e.estado, fila["estado"])
                self.assertEqual(e.semaforo or "", fila["semaforo"])
                self.assertEqual(e.a_tiempo or "", fila["a_tiempo"])


if __name__ == "__main__":
    unittest.main()
