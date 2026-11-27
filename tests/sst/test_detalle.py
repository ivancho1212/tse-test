import unittest
from datetime import date
from pathlib import Path

from comun.archivos import leer_csv
from sst.detalle import DetallePersona, detalle_del_mes, detalle_persona, dias_cubiertos, trabajadores_del_mes
from sst.calendario import dias_del_mes
from sst.lectura import leer_accidentes, leer_ausencias, leer_datos_fijos
from sst.modelo import Ausencia, Persona
from sst.validaciones import validar_accidentes, validar_ausencias

RAIZ = Path(__file__).resolve().parents[2]
DATA = RAIZ / "data/B_indicadores-sst"
ESCENARIO = DATA / "escenario_publico"
FESTIVOS = leer_datos_fijos(DATA).festivos
OCTUBRE = dias_del_mes("2026-10")
# Octubre de 2026: sábados 3, 10, 17, 24, 31 · domingos 4, 11, 18, 25 · lunes 12 festivo.


def persona(ingreso="2020-01-01", retiro=None, codigo="P-1"):
    return Persona(codigo, "CON", date.fromisoformat(ingreso), date.fromisoformat(retiro) if retiro else None)


def ausencia(tipo, desde, hasta, id="1", accidente_id=None):
    return Ausencia(id, "P-1", tipo, date.fromisoformat(desde), date.fromisoformat(hasta), accidente_id)


def laboral(desde, hasta, id="1", accidente_id="11"):
    return ausencia("incapacidad_laboral", desde, hasta, id, accidente_id)


def comun(desde, hasta, id="1"):
    return ausencia("incapacidad_comun", desde, hasta, id)


def detalle(ausencias=(), jornada="L-S", **campos_persona):
    return detalle_persona(persona(**campos_persona), jornada, OCTUBRE, FESTIVOS, list(ausencias))


class TestDiasProgramados(unittest.TestCase):
    def test_l_s_completo(self):
        self.assertEqual(detalle(jornada="L-S").dias_programados, 26)   # 31 − 4 domingos − 1 festivo

    def test_l_v_completo(self):
        self.assertEqual(detalle(jornada="L-V").dias_programados, 21)   # además − 5 sábados

    def test_festivo_y_domingo_no_cuentan(self):
        # Solo empleada del domingo 11 al martes 13: el 11 es domingo y el 12 festivo → solo el 13.
        self.assertEqual(detalle(ingreso="2026-10-11", retiro="2026-10-14").dias_programados, 1)

    def test_empleada_parte_del_mes(self):
        self.assertEqual(detalle(jornada="L-V", retiro="2026-10-20").dias_programados, 12)   # ejemplo 2
        self.assertEqual(detalle(ingreso="2026-10-26").dias_programados, 6)                  # lunes 26 a sábado 31, L-S

    def test_sin_ausencias_queda_en_cero(self):
        self.assertEqual(detalle(), DetallePersona("P-1", 26, 0, 0))


class TestTrabajadoresDelMes(unittest.TestCase):
    def test_empleada_un_dia_aunque_sea_domingo(self):
        # Ingresa el domingo 25 y se retira el lunes 26: un solo día empleado, ninguno programado.
        dominguera = persona(ingreso="2026-10-25", retiro="2026-10-26", codigo="P-3")
        personas = {"P-3": dominguera, "P-1": persona(codigo="P-1"),
                    "P-2": persona(ingreso="2026-11-01", codigo="P-2"),                 # empieza después
                    "P-4": persona(retiro="2026-10-01", codigo="P-4"),                  # se retira el día 1
                    "P-5": persona(ingreso="2026-10-31", codigo="P-5")}                 # último día del mes
        self.assertEqual([p.codigo for p in trabajadores_del_mes(personas, OCTUBRE)], ["P-1", "P-3", "P-5"])
        self.assertEqual(detalle_persona(dominguera, "L-S", OCTUBRE, FESTIVOS, []), DetallePersona("P-3", 0, 0, 0))

    def test_retiro_el_primero_del_mes_siguiente_trabaja_todo_el_mes(self):
        self.assertEqual(detalle(retiro="2026-11-01").dias_programados, 26)


class TestDiasDeAusencia(unittest.TestCase):
    def test_incapacidad_comun(self):
        self.assertEqual(detalle([comun("2026-10-05", "2026-10-09")]).dias_ausencia, 5)   # lunes a viernes

    def test_incapacidad_laboral_tambien_es_ausencia(self):
        self.assertEqual(detalle([laboral("2026-10-05", "2026-10-09")]).dias_ausencia, 5)

    def test_domingo_y_festivo_no_suman(self):
        # Sábado 10 a martes 13: 10 (sáb, L-S sí), 11 domingo no, 12 festivo no, 13 sí.
        self.assertEqual(detalle([comun("2026-10-10", "2026-10-13")], jornada="L-S").dias_ausencia, 2)
        self.assertEqual(detalle([comun("2026-10-10", "2026-10-13")], jornada="L-V").dias_ausencia, 1)

    def test_vacaciones_permiso_licencia_no_cuentan(self):
        for tipo in ["vacaciones", "permiso", "licencia"]:
            d = detalle([ausencia(tipo, "2026-10-05", "2026-10-09")])
            self.assertEqual((d.dias_ausencia, d.dias_incapacidad_at), (0, 0), tipo)

    def test_cruza_el_inicio_y_el_fin_del_mes(self):
        self.assertEqual(detalle([comun("2026-09-25", "2026-10-02")]).dias_ausencia, 2)   # jueves 1 y viernes 2
        self.assertEqual(detalle([comun("2026-10-30", "2026-11-06")]).dias_ausencia, 2)   # viernes 30, sábado 31

    def test_cruza_los_limites_del_contrato(self):
        # Ejemplo 2: L-V, retiro el 20, incapacidad del 15 al 23 → solo 15, 16 y 19.
        self.assertEqual(detalle([comun("2026-10-15", "2026-10-23")], jornada="L-V", retiro="2026-10-20").dias_ausencia, 3)
        # Ingreso el jueves 15 con incapacidad desde el 13 → solo 15 y 16 (como P-9046 del escenario público).
        self.assertEqual(detalle([comun("2026-10-13", "2026-10-16")], ingreso="2026-10-15").dias_ausencia, 2)

    def test_dos_ausencias_superpuestas_cuentan_una_vez(self):
        d = detalle([comun("2026-10-05", "2026-10-09", id="1"), comun("2026-10-07", "2026-10-14", id="2")])
        self.assertEqual(d.dias_ausencia, 8)   # 5 al 14 = 10 días − domingo 11 − festivo 12

    def test_vacaciones_superpuestas_no_cambian_nada(self):
        d = detalle([comun("2026-10-05", "2026-10-06", id="1"), ausencia("vacaciones", "2026-10-05", "2026-10-09", id="2")])
        self.assertEqual(d.dias_ausencia, 2)


class TestDiasIncapacidadAT(unittest.TestCase):
    def test_cuenta_dias_calendario_con_domingo_y_festivo(self):
        d = detalle([laboral("2026-10-10", "2026-10-13")])
        self.assertEqual((d.dias_ausencia, d.dias_incapacidad_at), (2, 4))   # AT incluye domingo 11 y festivo 12

    def test_incapacidad_comun_no_es_at(self):
        self.assertEqual(detalle([comun("2026-10-05", "2026-10-09")]).dias_incapacidad_at, 0)

    def test_accidente_de_un_mes_anterior(self):
        # Como P-9004: accidente en septiembre, incapacidad del 22 de septiembre al 9 de octubre.
        d = detalle([laboral("2026-09-22", "2026-10-09", accidente_id="19")])
        self.assertEqual((d.dias_ausencia, d.dias_incapacidad_at), (8, 9))   # AT: 1 al 9; ausencia sin el domingo 4

    def test_no_cuenta_despues_del_retiro(self):
        d = detalle([laboral("2026-10-15", "2026-10-25")], retiro="2026-10-20")
        self.assertEqual(d.dias_incapacidad_at, 5)   # 15 al 19

    def test_dos_incapacidades_laborales_superpuestas_cuentan_una_vez(self):
        d = detalle([laboral("2026-10-01", "2026-10-10", id="1"), laboral("2026-10-08", "2026-10-15", id="2", accidente_id="12")])
        self.assertEqual(d.dias_incapacidad_at, 15)

    def test_ejemplo_1_del_enunciado(self):
        ausencias = [laboral("2026-10-03", "2026-10-16", id="1"), comun("2026-10-14", "2026-10-20", id="2")]
        self.assertEqual(detalle(ausencias, jornada="L-S"), DetallePersona("P-1", 26, 14, 14))
        self.assertEqual(detalle(ausencias, jornada="L-V"), DetallePersona("P-1", 21, 11, 14))


class TestDiasCubiertos(unittest.TestCase):
    def test_solo_dias_del_mes_y_sin_repetir(self):
        cubiertos = dias_cubiertos([comun("2026-09-29", "2026-10-02", id="1"), comun("2026-10-02", "2026-10-03", id="2")],
                                   OCTUBRE)
        self.assertEqual(cubiertos, {date(2026, 10, 1), date(2026, 10, 2), date(2026, 10, 3)})


class TestEscenarioPublico(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        datos = leer_datos_fijos(DATA)
        aceptados, _ = validar_accidentes(leer_accidentes(ESCENARIO), datos.personas)
        ausencias, _ = validar_ausencias(leer_ausencias(ESCENARIO), datos.personas, aceptados)
        cls.detalle = {d.persona: d for d in detalle_del_mes("2026-10", datos, ausencias)}

    def test_casos_que_ilustran_las_reglas(self):
        self.assertEqual(self.detalle["P-9011"], DetallePersona("P-9011", 26, 14, 14))   # ejemplo 1 del enunciado
        self.assertEqual(self.detalle["P-9004"], DetallePersona("P-9004", 26, 8, 9))     # accidente de septiembre
        self.assertEqual(self.detalle["P-9046"], DetallePersona("P-9046", 15, 2, 0))     # ingresa a mitad de mes

    def test_igual_a_esperado_detalle_csv(self):
        esperado = [(f["persona"], int(f["dias_programados"]), int(f["dias_ausencia"]), int(f["dias_incapacidad_at"]))
                    for f in leer_csv(ESCENARIO / "esperado/detalle.csv")]
        obtenido = [(d.persona, d.dias_programados, d.dias_ausencia, d.dias_incapacidad_at) for d in self.detalle.values()]
        self.assertEqual(obtenido, esperado)   # mismas 46 personas, mismo orden, mismos números


if __name__ == "__main__":
    unittest.main()
