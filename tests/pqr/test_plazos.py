import unittest
from datetime import date
from pathlib import Path

from comun.archivos import leer_csv
from pqr.fechas import a_bogota, formatear
from pqr.origen import EPS_JURIDICO, SUPERSALUD, TUTELA, USUARIO
from pqr.plazos import calcular_plazo

FESTIVOS = {date.fromisoformat(f["fecha"])
            for f in leer_csv(Path(__file__).resolve().parents[2] / "data/A_plazos-pqr/festivos_co.csv")}


def plazo(origen, recibida):
    """Plazo con los valores de config.json (15 días hábiles, 48 horas), en el formato de salida."""
    return formatear(calcular_plazo(origen, a_bogota(recibida), 15, 48, FESTIVOS))


class TestPlazoUsuario(unittest.TestCase):
    def test_recibido_en_dia_habil(self):
        # PQR-26-0104: lunes 5 oct -> el lunes 12 es festivo -> día 15 = martes 27 oct.
        self.assertEqual(plazo(USUARIO, "2026-10-05T06:14:58-05:00"), "2026-10-27T23:59:59-05:00")

    def test_viernes_por_la_noche_cruza_fin_de_semana_y_festivo(self):
        # Ejemplo del enunciado (PQR-26-0101).
        self.assertEqual(plazo(USUARIO, "2026-10-02T19:45:00-05:00"), "2026-10-26T23:59:59-05:00")

    def test_cruza_el_festivo_del_2_de_noviembre(self):
        # PQR-26-0116: lunes 19 oct; el lunes 2 nov es festivo -> día 15 = martes 10 nov.
        self.assertEqual(plazo(USUARIO, "2026-10-19T10:00:00-05:00"), "2026-11-10T23:59:59-05:00")

    def test_recibido_en_sabado(self):
        # PQR-26-0102: escrito en UTC; en Bogotá es el sábado 3 oct a las 15:45.
        self.assertEqual(plazo(USUARIO, "2026-10-03T20:45:05Z"), "2026-10-26T23:59:59-05:00")

    def test_recibido_en_domingo(self):
        # PQR-26-0103: domingo 4 oct.
        self.assertEqual(plazo(USUARIO, "2026-10-04T08:58:16-05:00"), "2026-10-26T23:59:59-05:00")

    def test_recibido_en_festivo(self):
        # PQR-26-0111: lunes 12 oct (festivo) cuenta igual que un día no hábil.
        self.assertEqual(plazo(USUARIO, "2026-10-12T09:20:00-05:00"), "2026-11-03T23:59:59-05:00")

    def test_offset_utc_cambia_el_dia_de_recepcion(self):
        # PQR-26-0114: 03:30 UTC del jueves 15 es el miércoles 14 en Bogotá -> plazo 5 nov, no 6 nov.
        self.assertEqual(plazo(USUARIO, "2026-10-15T03:30:00Z"), "2026-11-05T23:59:59-05:00")

    def test_la_hora_de_recepcion_no_importa_solo_la_fecha(self):
        self.assertEqual(plazo(USUARIO, "2026-10-19T00:00:00-05:00"), plazo(USUARIO, "2026-10-19T23:59:59-05:00"))


class TestPlazoEps(unittest.TestCase):
    def test_48_horas_al_segundo(self):
        # Ejemplo del enunciado (PQR-26-0117).
        self.assertEqual(plazo(TUTELA, "2026-10-20T11:15:42-05:00"), "2026-10-22T11:15:42-05:00")

    def test_el_fin_de_semana_no_detiene_el_reloj(self):
        # PQR-26-0115: jueves 15 oct 08:40 -> sábado 17 oct 08:40.
        self.assertEqual(plazo(SUPERSALUD, "2026-10-15T08:40:00-05:00"), "2026-10-17T08:40:00-05:00")

    def test_el_festivo_no_detiene_el_reloj(self):
        # Sábado 10 oct -> lunes 12 oct, que es festivo.
        self.assertEqual(plazo(EPS_JURIDICO, "2026-10-10T10:00:00-05:00"), "2026-10-12T10:00:00-05:00")

    def test_recepcion_en_utc_se_expresa_en_bogota(self):
        # PQR-26-0133: 01:00 UTC del 17 = 20:00 del 16 en Bogotá -> 18 nov 20:00.
        self.assertEqual(plazo(EPS_JURIDICO, "2026-11-17T01:00:00Z"), "2026-11-18T20:00:00-05:00")

    def test_las_tres_fuentes_eps_tienen_el_mismo_plazo(self):
        recibida = "2026-10-20T11:15:42-05:00"
        self.assertEqual(plazo(TUTELA, recibida), plazo(SUPERSALUD, recibida))
        self.assertEqual(plazo(TUTELA, recibida), plazo(EPS_JURIDICO, recibida))


class TestParametros(unittest.TestCase):
    def test_los_numeros_vienen_de_la_configuracion(self):
        recibida = a_bogota("2026-10-20T11:15:42-05:00")
        self.assertEqual(formatear(calcular_plazo(TUTELA, recibida, 15, 72, FESTIVOS)), "2026-10-23T11:15:42-05:00")
        self.assertEqual(formatear(calcular_plazo(USUARIO, recibida, 1, 48, FESTIVOS)), "2026-10-21T23:59:59-05:00")

    def test_origen_desconocido_es_error(self):
        with self.assertRaises(ValueError):
            calcular_plazo("eps", a_bogota("2026-10-20T11:15:42-05:00"), 15, 48, FESTIVOS)


if __name__ == "__main__":
    unittest.main()
