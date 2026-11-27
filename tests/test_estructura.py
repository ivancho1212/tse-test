"""Comprueba que el ejecutor de pruebas funciona y que los datos de la Parte A están en su sitio."""
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent


class TestEstructura(unittest.TestCase):
    def test_datos_de_la_parte_a_presentes(self):
        datos = RAIZ / "data" / "A_plazos-pqr"
        for archivo in ["config.json", "festivos_co.csv", "escenario_publico/eventos.csv",
                        "escenario_publico/escenario.json", "escenario_publico/esperado/casos.csv"]:
            self.assertTrue((datos / archivo).is_file(), archivo)


if __name__ == "__main__":
    unittest.main()
