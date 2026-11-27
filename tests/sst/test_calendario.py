import unittest
from datetime import date
from pathlib import Path

from comun.archivos import leer_csv
from sst.calendario import dias_del_mes, es_dia_programado, esta_empleada, fecha_valida, toca_por_jornada
from sst.modelo import Persona

RAIZ = Path(__file__).resolve().parents[2]
FESTIVOS = {date.fromisoformat(f["fecha"]) for f in leer_csv(RAIZ / "data/B_indicadores-sst/festivos_co.csv")}
# Octubre de 2026: sábado 3, domingo 4, lunes 12 festivo (Día de la Raza).
SABADO, DOMINGO, LUNES, FESTIVO = date(2026, 10, 3), date(2026, 10, 4), date(2026, 10, 5), date(2026, 10, 12)


def persona(ingreso="2020-01-01", retiro=None):
    return Persona("P-1", "CON", date.fromisoformat(ingreso), date.fromisoformat(retiro) if retiro else None)


class TestFechaValida(unittest.TestCase):
    def test_validas(self):
        for texto in ["2026-10-01", "2028-02-29", "2026-12-31"]:
            self.assertTrue(fecha_valida(texto), texto)

    def test_fecha_que_no_existe(self):
        for texto in ["2026-02-30", "2026-02-29", "2026-13-01", "2026-00-10", "2026-10-32", "0000-01-01"]:
            self.assertFalse(fecha_valida(texto), texto)

    def test_formato_distinto_de_yyyy_mm_dd(self):
        # 20261005 y 2026-W41-1 los acepta date.fromisoformat(): el formato se revisa aparte.
        for texto in ["2027-3-5", "20261005", "2026-W41-1", "2026/10/05", "05-10-2026", "2026-10-05T00:00", ""]:
            self.assertFalse(fecha_valida(texto), texto)

    def test_no_se_recortan_espacios(self):
        for texto in [" 2026-10-05", "2026-10-05 ", "2026-10-05\n"]:
            self.assertFalse(fecha_valida(texto), repr(texto))

    def test_solo_digitos_ascii(self):
        self.assertFalse(fecha_valida("２０２６-10-05"))   # dígitos de ancho completo
        self.assertFalse(fecha_valida("٢٠٢٦-10-05"))      # dígitos arábigos orientales


class TestDiasDelMes(unittest.TestCase):
    def test_octubre(self):
        dias = dias_del_mes("2026-10")
        self.assertEqual((len(dias), dias[0], dias[-1]), (31, date(2026, 10, 1), date(2026, 10, 31)))

    def test_febrero_normal_y_bisiesto(self):
        self.assertEqual(len(dias_del_mes("2027-02")), 28)
        self.assertEqual(len(dias_del_mes("2028-02")), 29)


class TestEstaEmpleada(unittest.TestCase):
    def test_el_dia_de_ingreso_cuenta(self):
        p = persona(ingreso="2026-10-15")
        self.assertFalse(esta_empleada(p, date(2026, 10, 14)))
        self.assertTrue(esta_empleada(p, date(2026, 10, 15)))

    def test_el_dia_de_retiro_ya_no_cuenta(self):
        # Ejemplo del enunciado: con fecha_retiro = 2026-10-20 el último día empleado es el 19.
        p = persona(retiro="2026-10-20")
        self.assertTrue(esta_empleada(p, date(2026, 10, 19)))
        self.assertFalse(esta_empleada(p, date(2026, 10, 20)))

    def test_sin_retiro_sigue_empleada(self):
        self.assertTrue(esta_empleada(persona(), date(2030, 1, 1)))

    def test_ingreso_y_retiro_el_mismo_mes(self):
        p = persona(ingreso="2026-10-05", retiro="2026-10-07")
        self.assertEqual([d.day for d in dias_del_mes("2026-10") if esta_empleada(p, d)], [5, 6])


class TestDiaProgramado(unittest.TestCase):
    def test_sabado_lo_trabaja_l_s_pero_no_l_v(self):
        self.assertTrue(es_dia_programado(persona(), "L-S", SABADO, FESTIVOS))
        self.assertFalse(es_dia_programado(persona(), "L-V", SABADO, FESTIVOS))

    def test_domingo_nunca(self):
        for jornada in ["L-V", "L-S"]:
            self.assertFalse(es_dia_programado(persona(), jornada, DOMINGO, FESTIVOS), jornada)

    def test_festivo_nunca(self):
        for jornada in ["L-V", "L-S"]:
            self.assertFalse(es_dia_programado(persona(), jornada, FESTIVO, FESTIVOS), jornada)
            self.assertTrue(toca_por_jornada(jornada, FESTIVO))   # es lunes: solo lo quita el festivo

    def test_dia_laboral_normal(self):
        for jornada in ["L-V", "L-S"]:
            self.assertTrue(es_dia_programado(persona(), jornada, LUNES, FESTIVOS), jornada)

    def test_fuera_del_contrato_no_es_programado(self):
        self.assertFalse(es_dia_programado(persona(ingreso="2026-10-06"), "L-S", LUNES, FESTIVOS))
        self.assertFalse(es_dia_programado(persona(retiro="2026-10-05"), "L-S", LUNES, FESTIVOS))

    def test_octubre_completo_l_s_y_l_v(self):
        # 31 días − 4 domingos − 1 festivo = 26 (L-S); y además − 5 sábados = 21 (L-V).
        octubre = dias_del_mes("2026-10")
        self.assertEqual(sum(es_dia_programado(persona(), "L-S", d, FESTIVOS) for d in octubre), 26)
        self.assertEqual(sum(es_dia_programado(persona(), "L-V", d, FESTIVOS) for d in octubre), 21)

    def test_ejemplo_2_del_enunciado(self):
        # Oficina (L-V) con retiro el 20 de octubre: 12 días programados en octubre.
        p = persona(retiro="2026-10-20")
        self.assertEqual(sum(es_dia_programado(p, "L-V", d, FESTIVOS) for d in dias_del_mes("2026-10")), 12)

    def test_persona_del_escenario_publico(self):
        # P-9001 (conductor, L-S, todo el mes) tiene 26 en esperado/detalle.csv.
        self.assertEqual(sum(es_dia_programado(persona("2016-02-01"), "L-S", d, FESTIVOS)
                             for d in dias_del_mes("2026-10")), 26)


if __name__ == "__main__":
    unittest.main()
