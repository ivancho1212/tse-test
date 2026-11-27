import unittest
from datetime import date
from decimal import Decimal
from pathlib import Path

from sst.detalle import DetallePersona, detalle_del_mes
from sst.indicadores import (accidentes_del_ano_hasta_el_mes, accidentes_del_mes, ausentismo, calcular_indicadores,
                             frecuencia, mortalidad, severidad)
from sst.lectura import leer_accidentes, leer_ausencias, leer_datos_fijos
from sst.modelo import Accidente
from sst.validaciones import validar_accidentes, validar_ausencias

RAIZ = Path(__file__).resolve().parents[2]
DATA = RAIZ / "data/B_indicadores-sst"
ESCENARIO = DATA / "escenario_publico"


def accidente(fecha, mortal=False, cargados=0, id="1"):
    return Accidente(id, "P-1", date.fromisoformat(fecha), mortal, cargados)


def trabajadores(n, programados=26, ausencia=0, at=0):
    return [DetallePersona(f"P-{i}", programados, ausencia, at) for i in range(n)]


class TestAccidentesPorPeriodo(unittest.TestCase):
    ACCIDENTES = [accidente("2026-09-30", id="1"), accidente("2026-10-01", id="2"), accidente("2026-10-31", id="3"),
                  accidente("2026-11-01", id="4"), accidente("2025-10-15", id="5"), accidente("2026-01-01", id="6")]

    def test_del_mes_incluye_el_primero_y_el_ultimo_dia(self):
        self.assertEqual([a.id for a in accidentes_del_mes(self.ACCIDENTES, "2026-10")], ["2", "3"])

    def test_del_ano_desde_el_1_de_enero_hasta_fin_de_mes(self):
        # Fuera: noviembre (posterior al mes) y 2025 (otro año).
        self.assertEqual([a.id for a in accidentes_del_ano_hasta_el_mes(self.ACCIDENTES, "2026-10")],
                         ["1", "2", "3", "6"])


class TestFrecuencia(unittest.TestCase):
    def test_formula(self):
        f = frecuencia([accidente("2026-10-08", id="1"), accidente("2026-10-22", id="2")], trabajadores(46), 1)
        self.assertEqual((f.accidentes, f.trabajadores, f.valor), (2, 46, Decimal("4.3")))

    def test_sin_trabajadores_es_none(self):
        self.assertIsNone(frecuencia([], [], 1).valor)

    def test_sin_accidentes_es_cero(self):
        self.assertEqual(frecuencia([], trabajadores(10), 1).valor, Decimal("0.0"))


class TestSeveridad(unittest.TestCase):
    def test_formula(self):
        s = severidad([accidente("2026-10-22", cargados=300)], trabajadores(46, at=0) + [DetallePersona("P-X", 26, 0, 23)], 1)
        self.assertEqual((s.dias_incapacidad_at, s.dias_cargados, s.trabajadores), (23, 300, 47))
        self.assertEqual(s.valor, Decimal("687.2"))   # 323 / 47 × 100 = 687.23…

    def test_at_de_accidente_anterior_entra_y_sus_cargados_no(self):
        # Accidente de septiembre con 6000 días cargados: su incapacidad que sigue en octubre (9 días) sí entra
        # porque viene en el detalle; sus días cargados no, porque no es un accidente del mes.
        aceptados = [accidente("2026-09-21", cargados=6000, id="19"), accidente("2026-10-02", cargados=5, id="11")]
        detalle = [DetallePersona("P-1", 26, 8, 9), DetallePersona("P-2", 26, 0, 0)]
        s = severidad(accidentes_del_mes(aceptados, "2026-10"), detalle, 1)
        self.assertEqual((s.dias_incapacidad_at, s.dias_cargados), (9, 5))
        self.assertEqual(s.valor, Decimal("700.0"))   # (9 + 5) / 2 × 100

    def test_sin_trabajadores_es_none(self):
        s = severidad([], [], 1)
        self.assertEqual((s.dias_incapacidad_at, s.dias_cargados, s.trabajadores, s.valor), (0, 0, 0, None))


class TestMortalidad(unittest.TestCase):
    def test_acumulada_de_enero_a_fin_de_mes(self):
        aceptados = [accidente("2026-02-10", id="1"), accidente("2026-05-14", mortal=True, id="2"),
                     accidente("2026-10-31", mortal=True, id="3"),
                     accidente("2026-11-02", mortal=True, id="4"),   # posterior al mes: no entra
                     accidente("2025-12-31", mortal=True, id="5")]   # año anterior: no entra
        m = mortalidad(aceptados, "2026-10", 1)
        self.assertEqual((m.mortales, m.accidentes_del_ano, m.valor), (2, 3, Decimal("66.7")))

    def test_sin_accidentes_en_el_ano_es_none(self):
        m = mortalidad([accidente("2025-06-01", mortal=True)], "2026-10", 1)
        self.assertEqual((m.mortales, m.accidentes_del_ano, m.valor), (0, 0, None))

    def test_accidentes_sin_mortales_es_cero(self):
        self.assertEqual(mortalidad([accidente("2026-03-01")], "2026-10", 1).valor, Decimal("0.0"))


class TestAusentismo(unittest.TestCase):
    def test_usa_las_sumas_del_detalle(self):
        detalle = [DetallePersona("P-1", 26, 14, 14), DetallePersona("P-2", 21, 3, 0), DetallePersona("P-3", 0, 0, 0)]
        a = ausentismo(detalle, 1)
        self.assertEqual((a.dias_ausencia, a.dias_programados, a.valor), (17, 47, Decimal("36.2")))

    def test_sin_dias_programados_es_none(self):
        a = ausentismo([DetallePersona("P-1", 0, 0, 0)], 1)
        self.assertEqual((a.dias_ausencia, a.dias_programados, a.valor), (0, 0, None))


class TestRedondeo(unittest.TestCase):
    def test_half_up_6_25_sube(self):
        # 1 / 16 × 100 = 6.25 exacto: half up da 6.3 (round() de Python daría 6.2).
        self.assertEqual(frecuencia([accidente("2026-10-01")], trabajadores(16), 1).valor, Decimal("6.3"))

    def test_6_24_baja(self):
        # 156 / 2500 × 100 = 6.24
        self.assertEqual(ausentismo([DetallePersona("P-1", 2500, 156, 0)], 1).valor, Decimal("6.2"))

    def test_respeta_los_decimales_de_la_configuracion(self):
        self.assertEqual(frecuencia([accidente("2026-10-01")], trabajadores(16), 2).valor, Decimal("6.25"))
        self.assertEqual(frecuencia([accidente("2026-10-01")], trabajadores(3), 0).valor, Decimal("33"))


class TestCalcularIndicadores(unittest.TestCase):
    def test_totales_del_mes_salen_del_detalle(self):
        detalle = [DetallePersona("P-1", 26, 2, 0), DetallePersona("P-2", 0, 0, 0)]   # P-2: trabajador sin días
        i = calcular_indicadores(detalle, [], "2026-10", 1)
        self.assertEqual((i.trabajadores_del_mes, i.dias_programados_del_mes), (2, 26))
        self.assertEqual(i.frecuencia.valor, Decimal("0.0"))
        self.assertIsNone(i.mortalidad.valor)


class TestEscenarioPublico(unittest.TestCase):
    def test_valores_esperados(self):
        datos = leer_datos_fijos(DATA)
        aceptados, _ = validar_accidentes(leer_accidentes(ESCENARIO), datos.personas)
        ausencias, _ = validar_ausencias(leer_ausencias(ESCENARIO), datos.personas, aceptados)
        detalle = detalle_del_mes("2026-10", datos, ausencias)
        i = calcular_indicadores(detalle, list(aceptados.values()), "2026-10", datos.decimales)

        self.assertEqual((i.trabajadores_del_mes, i.dias_programados_del_mes), (46, 1136))
        self.assertEqual((i.frecuencia.accidentes, i.frecuencia.valor), (2, Decimal("4.3")))
        self.assertEqual((i.severidad.dias_incapacidad_at, i.severidad.dias_cargados, i.severidad.valor),
                         (23, 300, Decimal("702.2")))
        self.assertEqual((i.mortalidad.mortales, i.mortalidad.accidentes_del_ano, i.mortalidad.valor),
                         (1, 7, Decimal("14.3")))
        self.assertEqual((i.ausentismo.dias_ausencia, i.ausentismo.dias_programados, i.ausentismo.valor),
                         (58, 1136, Decimal("5.1")))


if __name__ == "__main__":
    unittest.main()
