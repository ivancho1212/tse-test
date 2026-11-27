import unittest

from pqr.fechas import a_bogota
from pqr.modelo import Caso, Evento
from pqr.validaciones import motivo_rechazo

AHORA = a_bogota("2026-10-20T10:00:00-05:00")


def evento(tipo_evento, **campos):
    return Evento(id=1, instante_texto="2026-10-20T10:00:00-05:00", instante=AHORA,
                  evento=tipo_evento, radicado="PQR-26-0001", **campos)


def caso(tipo="queja", respondida=False, procedente=None):
    return Caso(radicado="PQR-26-0001", origen="usuario", tipo=tipo, recibida=AHORA, plazo=AHORA,
                respondida_el=AHORA if respondida else None, procedente=procedente)


class TestRadicada(unittest.TestCase):
    def test_aceptada(self):
        self.assertIsNone(motivo_rechazo(evento("radicada", tipo="queja"), None))

    def test_duplicada(self):
        self.assertEqual(motivo_rechazo(evento("radicada", tipo="queja"), caso()), "duplicada")

    def test_tipo_invalido(self):
        self.assertEqual(motivo_rechazo(evento("radicada", tipo="denuncia"), None), "tipo_invalido")

    def test_tipo_se_compara_exacto(self):
        self.assertEqual(motivo_rechazo(evento("radicada", tipo="Queja"), None), "tipo_invalido")
        self.assertEqual(motivo_rechazo(evento("radicada", tipo=" queja"), None), "tipo_invalido")
        self.assertEqual(motivo_rechazo(evento("radicada", tipo=""), None), "tipo_invalido")

    def test_orden_duplicada_antes_que_tipo_invalido(self):
        self.assertEqual(motivo_rechazo(evento("radicada", tipo="Denuncia"), caso()), "duplicada")

    def test_canal_raro_y_asunto_vacio_no_rechazan(self):
        self.assertIsNone(motivo_rechazo(evento("radicada", tipo="peticion", canal="fax", asunto=""), None))


class TestCasoInexistente(unittest.TestCase):
    def test_no_existe_para_los_otros_tres_eventos(self):
        self.assertEqual(motivo_rechazo(evento("respuesta"), None), "no_existe")
        self.assertEqual(motivo_rechazo(evento("procedencia", valor="si"), None), "no_existe")
        self.assertEqual(motivo_rechazo(evento("cambio_origen", valor="tutela"), None), "no_existe")

    def test_no_existe_va_antes_que_un_valor_invalido(self):
        self.assertEqual(motivo_rechazo(evento("procedencia", valor="SI"), None), "no_existe")
        self.assertEqual(motivo_rechazo(evento("cambio_origen", valor="eps"), None), "no_existe")


class TestRespuesta(unittest.TestCase):
    def test_aceptada_queja_con_procedencia(self):
        self.assertIsNone(motivo_rechazo(evento("respuesta"), caso("queja", procedente="no")))

    def test_aceptada_peticion_sin_procedencia(self):
        self.assertIsNone(motivo_rechazo(evento("respuesta"), caso("peticion")))

    def test_ya_respondida(self):
        self.assertEqual(motivo_rechazo(evento("respuesta"), caso("peticion", respondida=True)), "ya_respondida")

    def test_falta_procedencia_en_queja_y_reclamo(self):
        self.assertEqual(motivo_rechazo(evento("respuesta"), caso("queja")), "falta_procedencia")
        self.assertEqual(motivo_rechazo(evento("respuesta"), caso("reclamo")), "falta_procedencia")

    def test_orden_ya_respondida_antes_que_falta_procedencia(self):
        self.assertEqual(motivo_rechazo(evento("respuesta"), caso("reclamo", respondida=True)), "ya_respondida")


class TestProcedencia(unittest.TestCase):
    def test_aceptada(self):
        self.assertIsNone(motivo_rechazo(evento("procedencia", valor="si"), caso("reclamo")))

    def test_puede_cambiar_antes_de_la_respuesta(self):
        # Regla 9: ya tiene "si" y llega "no": se acepta (el motor guardará el último).
        self.assertIsNone(motivo_rechazo(evento("procedencia", valor="no"), caso("queja", procedente="si")))

    def test_no_aplica_si_no_es_queja_ni_reclamo(self):
        self.assertEqual(motivo_rechazo(evento("procedencia", valor="si"), caso("peticion")), "no_aplica")

    def test_ya_respondida(self):
        self.assertEqual(motivo_rechazo(evento("procedencia", valor="si"), caso("queja", respondida=True, procedente="si")),
                         "ya_respondida")

    def test_valor_invalido_se_compara_exacto(self):
        for valor in ["SI", "Si", " si", "sí", "", "tal vez"]:
            self.assertEqual(motivo_rechazo(evento("procedencia", valor=valor), caso("queja")), "valor_invalido", valor)

    def test_orden_no_aplica_antes_que_ya_respondida_y_valor_invalido(self):
        self.assertEqual(motivo_rechazo(evento("procedencia", valor="SI"), caso("peticion", respondida=True)), "no_aplica")

    def test_orden_ya_respondida_antes_que_valor_invalido(self):
        self.assertEqual(motivo_rechazo(evento("procedencia", valor="SI"), caso("queja", respondida=True, procedente="si")),
                         "ya_respondida")


class TestCambioOrigen(unittest.TestCase):
    def test_acepta_los_cuatro_origenes(self):
        for valor in ["usuario", "tutela", "supersalud", "eps_juridico"]:
            self.assertIsNone(motivo_rechazo(evento("cambio_origen", valor=valor), caso()), valor)

    def test_acepta_el_mismo_origen_que_ya_tiene(self):
        # Regla 7: también se acepta (y el motor recalculará el plazo).
        self.assertIsNone(motivo_rechazo(evento("cambio_origen", valor="usuario"), caso()))

    def test_ya_respondida(self):
        self.assertEqual(motivo_rechazo(evento("cambio_origen", valor="tutela"), caso("peticion", respondida=True)),
                         "ya_respondida")

    def test_origen_invalido_se_compara_exacto(self):
        # "eps" es el caso del escenario público (evento 74).
        for valor in ["eps", "Tutela", "SUPERSALUD", "eps-juridico", ""]:
            self.assertEqual(motivo_rechazo(evento("cambio_origen", valor=valor), caso()), "origen_invalido", valor)

    def test_orden_ya_respondida_antes_que_origen_invalido(self):
        self.assertEqual(motivo_rechazo(evento("cambio_origen", valor="eps"), caso(respondida=True)), "ya_respondida")


if __name__ == "__main__":
    unittest.main()
