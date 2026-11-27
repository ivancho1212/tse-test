import copy
import unittest
from datetime import timedelta
from pathlib import Path

from pqr.evaluacion import evaluar_caso
from pqr.fechas import a_bogota
from pqr.lectura import leer_config
from pqr.modelo import Caso

CONFIG = leer_config(Path(__file__).resolve().parents[2] / "data/A_plazos-pqr")
AHORA = a_bogota("2026-11-18T08:00:00-05:00")   # miércoles; evaluar_en del escenario público


def caso(origen="usuario", plazo="2026-11-24T23:59:59-05:00", respondida=None):
    return Caso(radicado="PQR-26-0001", origen=origen, tipo="peticion",
                recibida=a_bogota("2026-10-01T10:00:00-05:00"), plazo=a_bogota(plazo),
                respondida_el=a_bogota(respondida) if respondida else None)


def evaluar(c, ahora=AHORA):
    return evaluar_caso(c, ahora, CONFIG)


def semaforo(origen, plazo, ahora=AHORA):
    return evaluar(caso(origen, plazo), ahora).semaforo


class TestEstadoYATiempo(unittest.TestCase):
    def test_respondida_en_el_plazo_exacto_esta_a_tiempo(self):
        # Ejemplo del enunciado (PQR-26-0117): respuesta escrita en Z, mismo instante que el plazo.
        e = evaluar(caso("tutela", "2026-10-22T11:15:42-05:00", respondida="2026-10-22T16:15:42Z"))
        self.assertEqual((e.estado, e.a_tiempo), ("respondida", "si"))

    def test_respondida_un_segundo_despues_no_esta_a_tiempo(self):
        e = evaluar(caso("tutela", "2026-10-22T11:15:42-05:00", respondida="2026-10-22T11:15:43-05:00"))
        self.assertEqual(e.a_tiempo, "no")

    def test_usuario_respondido_a_las_23_59_59_del_ultimo_dia_esta_a_tiempo(self):
        # PQR-26-0111.
        e = evaluar(caso(plazo="2026-11-03T23:59:59-05:00", respondida="2026-11-03T23:59:59-05:00"))
        self.assertEqual(e.a_tiempo, "si")

    def test_caso_respondido_no_tiene_semaforo_aunque_su_plazo_haya_pasado(self):
        e = evaluar(caso(plazo="2026-10-26T23:59:59-05:00", respondida="2026-10-29T10:00:00-05:00"))
        self.assertEqual((e.estado, e.a_tiempo, e.semaforo), ("respondida", "no", None))

    def test_caso_abierto_no_tiene_a_tiempo(self):
        e = evaluar(caso())
        self.assertEqual((e.estado, e.a_tiempo), ("abierta", None))


class TestSemaforoUsuario(unittest.TestCase):
    def test_vencida(self):
        self.assertEqual(semaforo("usuario", "2026-11-17T23:59:59-05:00"), "vencida")

    def test_en_el_plazo_exacto_no_esta_vencida(self):
        # evaluar_en == plazo: la comparación es estricta (>), así que todavía no vence.
        self.assertEqual(semaforo("usuario", "2026-11-18T23:59:59-05:00", a_bogota("2026-11-18T23:59:59-05:00")), "rojo")
        self.assertEqual(semaforo("usuario", "2026-11-18T23:59:59-05:00", a_bogota("2026-11-19T00:00:00-05:00")), "vencida")

    def test_vence_hoy_tiene_0_dias_y_es_rojo(self):
        e = evaluar(caso(plazo="2026-11-18T23:59:59-05:00"))
        self.assertEqual((e.dias_habiles_restantes, e.semaforo), (0, "rojo"))

    def test_2_dias_es_rojo(self):
        e = evaluar(caso(plazo="2026-11-20T23:59:59-05:00"))   # 19 y 20
        self.assertEqual((e.dias_habiles_restantes, e.semaforo), (2, "rojo"))

    def test_3_dias_es_amarillo(self):
        e = evaluar(caso(plazo="2026-11-23T23:59:59-05:00"))   # 19, 20 y 23
        self.assertEqual((e.dias_habiles_restantes, e.semaforo), (3, "amarillo"))

    def test_4_dias_es_amarillo_ejemplo_del_enunciado(self):
        e = evaluar(caso(plazo="2026-11-24T23:59:59-05:00"))   # 19, 20, 23 y 24
        self.assertEqual((e.dias_habiles_restantes, e.semaforo), (4, "amarillo"))

    def test_5_dias_es_amarillo(self):
        e = evaluar(caso(plazo="2026-11-25T23:59:59-05:00"))
        self.assertEqual((e.dias_habiles_restantes, e.semaforo), (5, "amarillo"))

    def test_mas_de_5_dias_es_verde(self):
        e = evaluar(caso(plazo="2026-11-26T23:59:59-05:00"))
        self.assertEqual((e.dias_habiles_restantes, e.semaforo), (6, "verde"))

    def test_fin_de_semana_y_festivo_no_cuentan(self):
        # Viernes 13 nov -> plazo miércoles 18: sábado 14, domingo 15 y festivo 16 no cuentan; quedan 17 y 18.
        e = evaluar(caso(plazo="2026-11-18T23:59:59-05:00"), a_bogota("2026-11-13T08:00:00-05:00"))
        self.assertEqual((e.dias_habiles_restantes, e.semaforo), (2, "rojo"))

    def test_los_dias_se_cuentan_por_fecha_en_bogota(self):
        # 03:00Z del 19 todavía es el 18 en Bogotá: siguen siendo 4 días, no 3.
        e = evaluar(caso(plazo="2026-11-24T23:59:59-05:00"), a_bogota("2026-11-19T03:00:00Z"))
        self.assertEqual(e.dias_habiles_restantes, 4)


class TestSemaforoEps(unittest.TestCase):
    def test_exactamente_24_horas_es_rojo(self):
        self.assertEqual(semaforo("tutela", "2026-11-19T08:00:00-05:00"), "rojo")

    def test_24_horas_y_un_segundo_es_amarillo(self):
        self.assertEqual(semaforo("tutela", "2026-11-19T08:00:01-05:00"), "amarillo")

    def test_menos_de_24_horas_es_rojo(self):
        # Ejemplo del enunciado: 12 horas.
        e = evaluar(caso("eps_juridico", "2026-11-18T20:00:00-05:00"))
        self.assertEqual((e.tiempo_restante, e.semaforo), (timedelta(hours=12), "rojo"))

    def test_mas_de_24_horas_es_amarillo(self):
        self.assertEqual(semaforo("supersalud", "2026-11-19T14:00:00-05:00"), "amarillo")   # 30 h

    def test_nunca_verde_aunque_queden_las_48_horas(self):
        self.assertEqual(semaforo("tutela", "2026-11-20T08:00:00-05:00"), "amarillo")

    def test_vencida_y_limite_estricto(self):
        self.assertEqual(semaforo("tutela", "2026-11-18T07:59:59-05:00"), "vencida")
        self.assertEqual(semaforo("tutela", "2026-11-18T08:00:00-05:00"), "rojo")   # plazo == evaluar_en

    def test_el_fin_de_semana_no_cambia_las_horas_eps(self):
        # Viernes 20:00 -> plazo domingo 20:00: quedan 48 h exactas, amarillo.
        e = evaluar(caso("tutela", "2026-11-22T20:00:00-05:00"), a_bogota("2026-11-20T20:00:00-05:00"))
        self.assertEqual((e.tiempo_restante, e.semaforo), (timedelta(hours=48), "amarillo"))


class TestNoModificaElCaso(unittest.TestCase):
    def test_evaluar_no_cambia_el_caso(self):
        for c in [caso(), caso("tutela", "2026-11-19T08:00:00-05:00"), caso(respondida="2026-11-10T10:00:00-05:00")]:
            antes = copy.deepcopy(c)
            evaluar(c)
            self.assertEqual(c, antes)

    def test_tiempo_restante_solo_en_el_tipo_de_caso_que_corresponde(self):
        self.assertIsNone(evaluar(caso()).tiempo_restante)
        self.assertIsNone(evaluar(caso("tutela", "2026-11-19T08:00:00-05:00")).dias_habiles_restantes)
        respondido = evaluar(caso(respondida="2026-11-10T10:00:00-05:00"))
        self.assertEqual((respondido.tiempo_restante, respondido.dias_habiles_restantes), (None, None))


if __name__ == "__main__":
    unittest.main()
