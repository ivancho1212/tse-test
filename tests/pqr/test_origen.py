import unittest

from pqr.origen import (
    EPS_JURIDICO, SUPERSALUD, TUTELA, USUARIO,
    detectar_origen, dominio_del_remitente, es_remitente_eps, etiqueta_del_asunto, palabras_del_asunto,
)

DOMINIOS = ["eps-ejemplo.test"]
EPS = "notificaciones@eps-ejemplo.test"


def etiqueta(asunto):
    return etiqueta_del_asunto(palabras_del_asunto(asunto))


class TestPalabrasDelAsunto(unittest.TestCase):
    def test_ejemplo_del_enunciado(self):
        self.assertEqual(palabras_del_asunto("Acción de tutela – paciente oncológico"),
                         ["accion", "de", "tutela", "paciente", "oncologico"])

    def test_mayusculas_y_enie(self):
        self.assertEqual(palabras_del_asunto("TUTELA Año ÑANDÚ"), ["tutela", "ano", "nandu"])

    def test_separadores_puntuacion_guion_bajo_y_simbolos(self):
        self.assertEqual(palabras_del_asunto("tutela_urgente—caso#7,ok/2026"),
                         ["tutela", "urgente", "caso", "7", "ok", "2026"])

    def test_asunto_vacio(self):
        self.assertEqual(palabras_del_asunto(""), [])


class TestEtiquetaDelAsunto(unittest.TestCase):
    def test_tutela(self):
        self.assertEqual(etiqueta("TUTELA 2026-00456 — traslado de paciente a diálisis"), TUTELA)

    def test_tutela_solo_como_palabra_exacta(self):
        self.assertIsNone(etiqueta("Tutelas pendientes"))
        self.assertIsNone(etiqueta("tutelar derechos"))

    def test_supersalud_en_una_palabra(self):
        self.assertEqual(etiqueta("SUPERSALUD queja 2026-1187"), SUPERSALUD)

    def test_super_seguido_directamente_de_salud(self):
        self.assertEqual(etiqueta("Traslado de queja Súper Salud SS-889"), SUPERSALUD)
        self.assertEqual(etiqueta("super-salud"), SUPERSALUD)   # el guion separa palabras

    def test_super_y_salud_no_seguidos_no_cuentan(self):
        self.assertIsNone(etiqueta("super de salud"))
        self.assertIsNone(etiqueta("salud super"))
        self.assertIsNone(etiqueta("supersaludable"))

    def test_palabra_que_empieza_por_juridic(self):
        self.assertEqual(etiqueta("Requerimiento Oficina Jurídica caso 77"), EPS_JURIDICO)
        self.assertEqual(etiqueta("Requerimiento jurídico urgente"), EPS_JURIDICO)
        self.assertEqual(etiqueta("jurídicamente relevante"), EPS_JURIDICO)   # empieza por juridic

    def test_juridic_en_medio_de_la_palabra_no_cuenta(self):
        self.assertIsNone(etiqueta("acto antijurídico"))

    def test_sinonimos_no_cuentan(self):
        self.assertIsNone(etiqueta("Acción judicial del regulador de salud"))

    def test_prioridad_tutela_sobre_supersalud_y_juridico(self):
        self.assertEqual(etiqueta("Jurídica: Supersalud remite tutela"), TUTELA)

    def test_prioridad_supersalud_sobre_juridico(self):
        self.assertEqual(etiqueta("Oficina jurídica de la Super Salud"), SUPERSALUD)


class TestDominioDelRemitente(unittest.TestCase):
    def test_dominio_en_minusculas(self):
        self.assertEqual(dominio_del_remitente("pqr@EPS-Ejemplo.test"), "eps-ejemplo.test")

    def test_se_toma_lo_que_va_despues_del_ultimo_arroba(self):
        self.assertEqual(dominio_del_remitente("raro@otro.test@eps-ejemplo.test"), "eps-ejemplo.test")
        self.assertEqual(dominio_del_remitente("x@eps-ejemplo.test@otro.test"), "otro.test")

    def test_espacios_alrededor_del_dominio(self):
        self.assertEqual(dominio_del_remitente("pqr@  eps-ejemplo.test  "), "eps-ejemplo.test")

    def test_remitente_sin_arroba(self):
        self.assertIsNone(dominio_del_remitente("+57 399 555 1893"))
        self.assertFalse(es_remitente_eps("eps-ejemplo.test", DOMINIOS))

    def test_dominio_debe_ser_exacto(self):
        self.assertFalse(es_remitente_eps("a@sub.eps-ejemplo.test", DOMINIOS))
        self.assertFalse(es_remitente_eps("a@eps-ejemplo.test.co", DOMINIOS))
        self.assertTrue(es_remitente_eps("a@eps-ejemplo.test", DOMINIOS))


class TestDetectarOrigen(unittest.TestCase):
    def test_las_tres_condiciones_dan_origen_eps(self):
        self.assertEqual(detectar_origen("correo", EPS, "Acción de tutela – paciente oncológico", DOMINIOS), TUTELA)
        self.assertEqual(detectar_origen("correo", "pqr@EPS-Ejemplo.test", "Traslado de queja Súper Salud SS-889", DOMINIOS), SUPERSALUD)

    def test_correo_eps_sin_etiqueta_es_usuario(self):
        self.assertEqual(detectar_origen("correo", "auditoria@eps-ejemplo.test",
                                         "Consulta sobre autorizaciones de traslado de noviembre", DOMINIOS), USUARIO)

    def test_correo_no_eps_con_etiqueta_es_usuario(self):
        self.assertEqual(detectar_origen("correo", "alirio.barrera@ejemplo.test",
                                         "Si no me recogen a tiempo pongo una tutela", DOMINIOS), USUARIO)

    def test_canal_distinto_de_correo_es_usuario(self):
        self.assertEqual(detectar_origen("web", EPS, "tutela", DOMINIOS), USUARIO)
        self.assertEqual(detectar_origen("telefono", "+57 399 555 1893", "tutela", DOMINIOS), USUARIO)

    def test_remitente_sin_arroba_es_usuario(self):
        self.assertEqual(detectar_origen("correo", "+57 399 555 1893", "tutela", DOMINIOS), USUARIO)


if __name__ == "__main__":
    unittest.main()
