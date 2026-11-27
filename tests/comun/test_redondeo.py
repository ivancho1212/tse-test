import unittest
from decimal import Decimal

from comun.redondeo import porcentaje, redondear_half_up


class TestRedondeo(unittest.TestCase):
    def test_half_up_sube_en_el_cinco(self):
        # Ejemplo del enunciado A: 13 de 16 = 81.25 -> 81.3 (no 81.2)
        self.assertEqual(porcentaje(13, 16, 1), Decimal("81.3"))
        self.assertEqual(redondear_half_up(Decimal("6.25"), 1), Decimal("6.3"))

    def test_half_up_baja_por_debajo_del_cinco(self):
        self.assertEqual(redondear_half_up(Decimal("6.24"), 1), Decimal("6.2"))

    def test_porcentaje_del_escenario_publico(self):
        self.assertEqual(porcentaje(9, 13, 1), Decimal("69.2"))   # 69.2307...

    def test_denominador_cero_da_none(self):
        self.assertIsNone(porcentaje(0, 0, 1))

    def test_por_que_no_usamos_round(self):
        # Documenta la trampa: el redondeo de float no es half up.
        self.assertEqual(round(81.25, 1), 81.2)


if __name__ == "__main__":
    unittest.main()
