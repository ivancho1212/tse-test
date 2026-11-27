import unittest
from datetime import date

from sst.modelo import Accidente, FilaAccidente, FilaAusencia, Persona
from sst.validaciones import (motivo_accidente, motivo_ausencia, tiene_algun_dia_empleado, validar_accidentes,
                              validar_ausencias)

# P-1: ingresa el 1 de marzo y se retira el 20 de octubre de 2026 (último día empleado: 19 de octubre).
PERSONAS = {
    "P-1": Persona("P-1", "CON", date(2026, 3, 1), date(2026, 10, 20)),
    "P-2": Persona("P-2", "ADM", date(2020, 1, 1), None),
}
ACCIDENTE_P1 = Accidente("11", "P-1", date(2026, 10, 2), False, 0)
ACEPTADOS = {"11": ACCIDENTE_P1}


def accidente(persona="P-1", fecha="2026-10-02", mortal="no", dias="0", id="1"):
    return FilaAccidente(id, persona, fecha, mortal, dias)


def ausencia(tipo="incapacidad_comun", desde="2026-10-05", hasta="2026-10-09", accidente_id="", persona="P-1", id="1"):
    return FilaAusencia(id, persona, tipo, desde, hasta, accidente_id)


class TestMotivosAccidente(unittest.TestCase):
    def motivo(self, **campos):
        return motivo_accidente(accidente(**campos), PERSONAS)

    def test_valido(self):
        self.assertIsNone(self.motivo())

    def test_persona_desconocida(self):
        self.assertEqual(self.motivo(persona="P-9"), "persona_desconocida")
        self.assertEqual(self.motivo(persona="p-1"), "persona_desconocida")    # sin normalizar mayúsculas
        self.assertEqual(self.motivo(persona=" P-1"), "persona_desconocida")   # ni espacios

    def test_fecha_invalida(self):
        for fecha in ["2026-02-30", "2026-13-04", "2026-10-2", "20261002", ""]:
            self.assertEqual(self.motivo(fecha=fecha), "fecha_invalida", fecha)

    def test_fuera_de_contrato_en_los_limites(self):
        self.assertIsNone(self.motivo(fecha="2026-03-01"))                          # día de ingreso
        self.assertEqual(self.motivo(fecha="2026-02-28"), "fuera_de_contrato")    # antes del ingreso
        self.assertIsNone(self.motivo(fecha="2026-10-19"))                          # último día empleado
        self.assertEqual(self.motivo(fecha="2026-10-20"), "fuera_de_contrato")    # día de retiro

    def test_mortal_invalido(self):
        for mortal in ["SI", "No", " si", "", "s"]:
            self.assertEqual(self.motivo(mortal=mortal), "valor_invalido", mortal)

    def test_dias_cargados_formato_estricto(self):
        for dias in ["0", "300", "007"]:
            self.assertIsNone(self.motivo(dias=dias), dias)
        for dias in ["+7", " 7", "7 ", "7.0", "2.5", "-1", "-5", "", "７", "٧", "1e3"]:
            self.assertEqual(self.motivo(dias=dias), "valor_invalido", repr(dias))


class TestOrdenAccidente(unittest.TestCase):
    def test_persona_antes_que_fecha(self):
        # Como el accidente 16 del escenario público: persona y fecha malas → solo persona_desconocida.
        self.assertEqual(motivo_accidente(accidente(persona="P-9099", fecha="2026-13-04"), PERSONAS),
                         "persona_desconocida")

    def test_fecha_antes_que_contrato_y_valor(self):
        self.assertEqual(motivo_accidente(accidente(fecha="2026-02-30", mortal="x"), PERSONAS), "fecha_invalida")

    def test_contrato_antes_que_valor(self):
        self.assertEqual(motivo_accidente(accidente(fecha="2026-11-01", dias="-5"), PERSONAS), "fuera_de_contrato")


class TestValidarAccidentes(unittest.TestCase):
    def test_aceptado_convertido_y_rechazado_aparte(self):
        aceptados, rechazos = validar_accidentes(
            [accidente(id="1", mortal="si", dias="007"), accidente(id="2", dias="-1")], PERSONAS)
        self.assertEqual(aceptados, {"1": Accidente("1", "P-1", date(2026, 10, 2), True, 7)})
        self.assertEqual([(r.archivo, r.id, r.motivo) for r in rechazos], [("accidentes", "2", "valor_invalido")])


class TestMotivosAusencia(unittest.TestCase):
    def motivo(self, **campos):
        return motivo_ausencia(ausencia(**campos), PERSONAS, ACEPTADOS)

    def test_valida(self):
        self.assertIsNone(self.motivo())

    def test_persona_desconocida(self):
        self.assertEqual(self.motivo(persona="P-9"), "persona_desconocida")

    def test_tipo_invalido(self):
        for tipo in ["Vacaciones", "incapacidad", " permiso", ""]:
            self.assertEqual(self.motivo(tipo=tipo), "tipo_invalido", tipo)

    def test_los_cinco_tipos_son_validos(self):
        for tipo in ["incapacidad_comun", "vacaciones", "permiso", "licencia"]:
            self.assertIsNone(self.motivo(tipo=tipo), tipo)
        self.assertIsNone(self.motivo(tipo="incapacidad_laboral", accidente_id="11"))

    def test_fechas_invalidas(self):
        self.assertEqual(self.motivo(desde="2026-02-30"), "fechas_invalidas")
        self.assertEqual(self.motivo(hasta="2027-3-5"), "fechas_invalidas")
        self.assertEqual(self.motivo(desde="2026-10-09", hasta="2026-10-05"), "fechas_invalidas")   # hasta < desde
        self.assertIsNone(self.motivo(desde="2026-10-05", hasta="2026-10-05"))                      # un solo día

    def test_sin_accidente_vacio_inexistente_o_rechazado(self):
        self.assertEqual(self.motivo(tipo="incapacidad_laboral", accidente_id=""), "sin_accidente")
        self.assertEqual(self.motivo(tipo="incapacidad_laboral", accidente_id="777"), "sin_accidente")
        # Un accidente rechazado no está entre los aceptados:
        aceptados, _ = validar_accidentes([accidente(id="8", mortal="")], PERSONAS)
        self.assertEqual(motivo_ausencia(ausencia(tipo="incapacidad_laboral", accidente_id="8"), PERSONAS, aceptados),
                         "sin_accidente")

    def test_id_se_compara_como_texto(self):
        self.assertEqual(self.motivo(tipo="incapacidad_laboral", accidente_id="011"), "sin_accidente")
        self.assertEqual(self.motivo(tipo="incapacidad_laboral", accidente_id=" 11"), "sin_accidente")
        self.assertIsNone(self.motivo(tipo="incapacidad_laboral", accidente_id="11"))

    def test_accidente_de_otra_persona(self):
        self.assertEqual(self.motivo(tipo="incapacidad_laboral", accidente_id="11", persona="P-2"),
                         "accidente_de_otra_persona")

    def test_tipo_no_laboral_ignora_accidente_id(self):
        for accidente_id in ["777", "011", "basura", "11"]:
            self.assertIsNone(self.motivo(tipo="incapacidad_comun", accidente_id=accidente_id), accidente_id)
            self.assertIsNone(self.motivo(tipo="vacaciones", accidente_id=accidente_id, persona="P-2"), accidente_id)

    def test_fuera_de_contrato_completamente(self):
        self.assertEqual(self.motivo(desde="2026-01-10", hasta="2026-02-28"), "fuera_de_contrato")   # antes
        self.assertEqual(self.motivo(desde="2026-10-20", hasta="2026-10-31"), "fuera_de_contrato")   # desde el retiro

    def test_parcialmente_dentro_del_contrato_se_acepta(self):
        # Ejemplo 2 del enunciado: retiro el 20 y ausencia del 15 al 23 → se acepta.
        self.assertIsNone(self.motivo(desde="2026-10-15", hasta="2026-10-23"))
        self.assertIsNone(self.motivo(desde="2026-02-20", hasta="2026-03-01"))   # solo el día de ingreso
        self.assertIsNone(self.motivo(desde="2026-10-19", hasta="2026-11-30"))   # solo el último día empleado

    def test_cualquier_dia_cuenta_para_el_contrato(self):
        # P-2 ingresó en 2020: un domingo suelto (4 de octubre de 2026) basta, aunque no sea día programado.
        self.assertIsNone(self.motivo(persona="P-2", desde="2026-10-04", hasta="2026-10-04"))


class TestOrdenAusencia(unittest.TestCase):
    def motivo(self, **campos):
        return motivo_ausencia(ausencia(**campos), PERSONAS, ACEPTADOS)

    def test_persona_antes_que_tipo(self):
        self.assertEqual(self.motivo(persona="P-9", tipo="otro"), "persona_desconocida")

    def test_tipo_antes_que_fechas(self):
        self.assertEqual(self.motivo(tipo="otro", desde="2026-02-30"), "tipo_invalido")

    def test_fechas_antes_que_accidente(self):
        self.assertEqual(self.motivo(tipo="incapacidad_laboral", accidente_id="", hasta="2026-10-01"),
                         "fechas_invalidas")

    def test_sin_accidente_antes_que_otra_persona_y_contrato(self):
        self.assertEqual(self.motivo(tipo="incapacidad_laboral", accidente_id="777", persona="P-2",
                                     desde="2019-01-01", hasta="2019-01-02"), "sin_accidente")

    def test_otra_persona_antes_que_contrato(self):
        self.assertEqual(self.motivo(tipo="incapacidad_laboral", accidente_id="11", persona="P-2",
                                     desde="2019-01-01", hasta="2019-01-02"), "accidente_de_otra_persona")


class TestAlgunDiaEmpleado(unittest.TestCase):
    def test_limites(self):
        p = PERSONAS["P-1"]
        self.assertTrue(tiene_algun_dia_empleado(p, date(2026, 1, 1), date(2026, 12, 31)))   # cubre todo el contrato
        self.assertFalse(tiene_algun_dia_empleado(p, date(2026, 2, 1), date(2026, 2, 28)))
        self.assertTrue(tiene_algun_dia_empleado(p, date(2026, 2, 1), date(2026, 3, 1)))
        self.assertTrue(tiene_algun_dia_empleado(p, date(2026, 10, 19), date(2026, 10, 25)))
        self.assertFalse(tiene_algun_dia_empleado(p, date(2026, 10, 20), date(2026, 10, 25)))


class TestValidarAusencias(unittest.TestCase):
    def test_aceptada_convertida(self):
        aceptadas, rechazos = validar_ausencias(
            [ausencia(id="1", tipo="incapacidad_laboral", accidente_id="11"),
             ausencia(id="2", tipo="vacaciones", accidente_id="777"),
             ausencia(id="3", tipo="otro")], PERSONAS, ACEPTADOS)
        self.assertEqual([(a.id, a.desde, a.hasta, a.accidente_id) for a in aceptadas],
                         [("1", date(2026, 10, 5), date(2026, 10, 9), "11"),
                          ("2", date(2026, 10, 5), date(2026, 10, 9), None)])   # el id ignorado no se guarda
        self.assertEqual([(r.archivo, r.id, r.motivo) for r in rechazos], [("ausencias", "3", "tipo_invalido")])


if __name__ == "__main__":
    unittest.main()
