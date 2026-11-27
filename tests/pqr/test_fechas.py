import unittest
from datetime import date
from pathlib import Path

from comun.archivos import leer_csv
from pqr.fechas import a_bogota, contar_dias_habiles, es_dia_habil, formatear, sumar_dias_habiles

FESTIVOS = {date.fromisoformat(f["fecha"])
            for f in leer_csv(Path(__file__).resolve().parents[2] / "data/A_plazos-pqr/festivos_co.csv")}


class TestHoraBogota(unittest.TestCase):
    def test_hora_en_z_cae_en_otro_dia_en_bogota(self):
        # PQR-26-0114: 03:30 UTC del 15 es el 14 a las 22:30 en Bogotá.
        instante = a_bogota("2026-10-15T03:30:00Z")
        self.assertEqual(instante.date(), date(2026, 10, 14))
        self.assertEqual(formatear(instante), "2026-10-14T22:30:00-05:00")

    def test_mismo_instante_en_offsets_distintos_es_igual(self):
        self.assertEqual(a_bogota("2026-10-22T16:15:42Z"), a_bogota("2026-10-22T11:15:42-05:00"))

    def test_formato_conserva_segundos_y_offset(self):
        self.assertEqual(formatear(a_bogota("2026-10-20T11:15:42-05:00")), "2026-10-20T11:15:42-05:00")

    def test_instante_sin_zona_horaria_es_error(self):
        with self.assertRaises(ValueError):
            a_bogota("2026-10-20T11:15:42")


class TestDiasHabiles(unittest.TestCase):
    def test_sabado_domingo_y_festivo_no_son_habiles(self):
        self.assertFalse(es_dia_habil(date(2026, 10, 3), FESTIVOS))    # sábado
        self.assertFalse(es_dia_habil(date(2026, 10, 4), FESTIVOS))    # domingo
        self.assertFalse(es_dia_habil(date(2026, 10, 12), FESTIVOS))   # festivo (lunes)
        self.assertTrue(es_dia_habil(date(2026, 10, 13), FESTIVOS))

    def test_quince_dias_habiles_cruzando_fin_de_semana_y_festivo(self):
        # Ejemplo del enunciado: recibido el viernes 2 oct -> día 15 = lunes 26 oct.
        self.assertEqual(sumar_dias_habiles(date(2026, 10, 2), 15, FESTIVOS), date(2026, 10, 26))

    def test_el_dia_de_recepcion_no_cuenta_aunque_sea_habil(self):
        # Lunes 19 oct (hábil): el día 1 es el martes 20.
        self.assertEqual(sumar_dias_habiles(date(2026, 10, 19), 1, FESTIVOS), date(2026, 10, 20))

    def test_recibido_en_dia_no_habil(self):
        # Sábado 3 oct: el día 1 es el lunes 5.
        self.assertEqual(sumar_dias_habiles(date(2026, 10, 3), 1, FESTIVOS), date(2026, 10, 5))

    def test_contar_dias_habiles_restantes(self):
        # Ejemplo del semáforo: de 18 nov a 24 nov quedan 19, 20, 23 y 24 = 4.
        self.assertEqual(contar_dias_habiles(date(2026, 11, 18), date(2026, 11, 24), FESTIVOS), 4)

    def test_contar_mismo_dia_o_pasado_da_cero(self):
        self.assertEqual(contar_dias_habiles(date(2026, 11, 18), date(2026, 11, 18), FESTIVOS), 0)
        self.assertEqual(contar_dias_habiles(date(2026, 11, 18), date(2026, 11, 13), FESTIVOS), 0)


if __name__ == "__main__":
    unittest.main()
