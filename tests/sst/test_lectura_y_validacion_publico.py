"""Lectura del escenario público y sus rechazos comparados con esperado/rechazados.csv."""
import unittest
from datetime import date
from pathlib import Path

from comun.archivos import ErrorDeEntrada, leer_csv
from sst.lectura import leer_accidentes, leer_ausencias, leer_datos_fijos, leer_escenario
from sst.validaciones import validar_accidentes, validar_ausencias

RAIZ = Path(__file__).resolve().parents[2]
DATA = RAIZ / "data/B_indicadores-sst"
ESCENARIO = DATA / "escenario_publico"


class TestLectura(unittest.TestCase):
    def test_datos_fijos_con_sus_tipos(self):
        datos = leer_datos_fijos(DATA)
        self.assertEqual(datos.decimales, 1)
        self.assertIn(date(2026, 10, 12), datos.festivos)
        self.assertEqual(datos.cargos["CON"].jornada, "L-S")
        self.assertEqual(len(datos.personas), 50)
        self.assertEqual(datos.personas["P-9001"].fecha_ingreso, date(2016, 2, 1))
        self.assertIsNone(datos.personas["P-9001"].fecha_retiro)

    def test_escenario(self):
        self.assertEqual(leer_escenario(ESCENARIO).mes, "2026-10")

    def test_accidentes_y_ausencias_quedan_en_texto(self):
        accidentes = {a.id: a for a in leer_accidentes(ESCENARIO)}
        self.assertEqual(accidentes["7"].dias_cargados, "-5")       # sin convertir: se valida como texto
        self.assertEqual(accidentes["10"].fecha, "2026-02-30")
        self.assertEqual(leer_ausencias(ESCENARIO)[0].accidente_id, "11")

    def test_archivo_faltante(self):
        with self.assertRaises(ErrorDeEntrada):
            leer_accidentes(RAIZ / "no-existe")


class TestRechazosEscenarioPublico(unittest.TestCase):
    def test_coinciden_con_esperado(self):
        personas = leer_datos_fijos(DATA).personas
        aceptados, rechazos_acc = validar_accidentes(leer_accidentes(ESCENARIO), personas)
        _, rechazos_aus = validar_ausencias(leer_ausencias(ESCENARIO), personas, aceptados)
        obtenidos = {(r.archivo, r.id, r.motivo) for r in rechazos_acc + rechazos_aus}
        esperados = {(f["archivo"], f["id"], f["motivo"]) for f in leer_csv(ESCENARIO / "esperado/rechazados.csv")}
        self.assertEqual(obtenidos, esperados)


if __name__ == "__main__":
    unittest.main()
