import unittest
from pathlib import Path

from pqr.fechas import a_bogota, formatear
from pqr.lectura import leer_config
from pqr.modelo import Evento
from pqr.motor import ordenar_eventos, procesar_eventos

CONFIG = leer_config(Path(__file__).resolve().parents[2] / "data/A_plazos-pqr")
AHORA = a_bogota("2026-11-18T08:00:00-05:00")
R = "PQR-26-0001"


def ev(id, instante, evento, radicado=R, **campos):
    return Evento(id=id, instante_texto=instante, instante=a_bogota(instante), evento=evento, radicado=radicado, **campos)


def radicada(id, instante, tipo="queja", radicado=R, **campos):
    datos = {"canal": "web", "remitente": "a@ejemplo.test", "asunto": "x", **campos}
    return ev(id, instante, "radicada", radicado, tipo=tipo, **datos)


def procesar(*eventos, ahora=AHORA):
    return procesar_eventos(list(eventos), ahora, CONFIG)


def motivos(resultado):
    return [(r.evento.id, r.motivo) for r in resultado.rechazos]


class TestOrden(unittest.TestCase):
    def test_eventos_desordenados_en_el_csv(self):
        # La respuesta aparece primero en el archivo, pero ocurre después de la radicación.
        resultado = procesar(ev(2, "2026-10-21T10:00:00-05:00", "respuesta"),
                             radicada(1, "2026-10-20T10:00:00-05:00", tipo="peticion"))
        self.assertEqual(motivos(resultado), [])
        self.assertIsNotNone(resultado.casos[R].respondida_el)

    def test_mismo_instante_con_offsets_distintos_desempata_por_id(self):
        # 15:00Z es el mismo instante que 10:00-05:00: va primero el id menor (la radicación).
        resultado = procesar(ev(9, "2026-10-20T15:00:00Z", "respuesta"),
                             radicada(5, "2026-10-20T10:00:00-05:00", tipo="peticion"))
        self.assertEqual(motivos(resultado), [])

    def test_empate_gana_el_id_numericamente_menor(self):
        # Mismo instante: se compara el id como número (2 < 10), no como texto ("10" < "2").
        eventos = [ev(10, "2026-10-20T10:00:00-05:00", "respuesta"), radicada(2, "2026-10-20T10:00:00-05:00")]
        self.assertEqual([e.id for e in ordenar_eventos(eventos)], [2, 10])

    def test_si_la_respuesta_tiene_id_menor_en_el_mismo_instante_no_existe(self):
        resultado = procesar(ev(1, "2026-10-20T10:00:00-05:00", "respuesta"),
                             radicada(2, "2026-10-20T10:00:00-05:00", tipo="peticion"))
        self.assertEqual(motivos(resultado), [(1, "no_existe")])

    def test_eventos_posteriores_a_evaluar_en_se_ignoran(self):
        resultado = procesar(radicada(1, "2026-11-17T10:00:00-05:00", tipo="peticion"),
                             ev(2, "2026-11-18T08:00:01-05:00", "respuesta"))
        self.assertIsNone(resultado.casos[R].respondida_el)
        self.assertEqual(motivos(resultado), [])

    def test_evento_exactamente_en_evaluar_en_cuenta(self):
        resultado = procesar(radicada(1, "2026-11-17T10:00:00-05:00", tipo="peticion"),
                             ev(2, "2026-11-18T13:00:00Z", "respuesta"))   # = 08:00 en Bogotá
        self.assertIsNotNone(resultado.casos[R].respondida_el)


class TestRadicacion(unittest.TestCase):
    def test_radicacion_valida_crea_el_caso_con_origen_y_plazo(self):
        resultado = procesar(radicada(1, "2026-10-20T11:15:42-05:00", tipo="peticion", canal="correo",
                                      remitente="notificaciones@eps-ejemplo.test", asunto="Acción de tutela"))
        caso = resultado.casos[R]
        self.assertEqual((caso.origen, caso.tipo), ("tutela", "peticion"))
        self.assertEqual(formatear(caso.recibida), "2026-10-20T11:15:42-05:00")
        self.assertEqual(formatear(caso.plazo), "2026-10-22T11:15:42-05:00")

    def test_radicacion_duplicada_no_cambia_el_caso_original(self):
        resultado = procesar(radicada(1, "2026-10-05T11:00:00-05:00", tipo="peticion"),
                             radicada(2, "2026-10-06T08:00:00-05:00", tipo="queja"))
        self.assertEqual(motivos(resultado), [(2, "duplicada")])
        caso = resultado.casos[R]
        self.assertEqual(caso.tipo, "peticion")
        self.assertEqual(formatear(caso.recibida), "2026-10-05T11:00:00-05:00")

    def test_radicacion_con_tipo_invalido_no_crea_caso(self):
        resultado = procesar(radicada(1, "2026-10-05T11:00:00-05:00", tipo="denuncia"),
                             ev(2, "2026-10-06T08:00:00-05:00", "respuesta"))
        self.assertEqual(motivos(resultado), [(1, "tipo_invalido"), (2, "no_existe")])
        self.assertNotIn(R, resultado.casos)


class TestProcedencia(unittest.TestCase):
    def test_procedencia_antes_de_la_respuesta_gana_la_ultima(self):
        resultado = procesar(radicada(1, "2026-10-20T10:00:00-05:00"),
                             ev(2, "2026-10-21T10:00:00-05:00", "procedencia", valor="si"),
                             ev(3, "2026-10-22T10:00:00-05:00", "procedencia", valor="no"))
        self.assertEqual(resultado.casos[R].procedente, "no")

    def test_procedencia_despues_de_la_respuesta_se_rechaza_y_no_cambia_nada(self):
        resultado = procesar(radicada(1, "2026-10-20T10:00:00-05:00"),
                             ev(2, "2026-10-21T10:00:00-05:00", "procedencia", valor="si"),
                             ev(3, "2026-10-22T10:00:00-05:00", "respuesta"),
                             ev(4, "2026-10-23T10:00:00-05:00", "procedencia", valor="no"))
        self.assertEqual(motivos(resultado), [(4, "ya_respondida")])
        self.assertEqual(resultado.casos[R].procedente, "si")


class TestCambioOrigen(unittest.TestCase):
    def test_cambio_de_origen_recalcula_desde_la_recepcion_original(self):
        # PQR-26-0130: usuario el 10 nov 09:00, pasa a tutela el 11 -> plazo 12 nov 09:00 (no 13 nov 08:00).
        resultado = procesar(radicada(1, "2026-11-10T09:00:00-05:00", tipo="reclamo"),
                             ev(2, "2026-11-11T08:00:00-05:00", "cambio_origen", valor="tutela"))
        caso = resultado.casos[R]
        self.assertEqual(caso.origen, "tutela")
        self.assertEqual(formatear(caso.plazo), "2026-11-12T09:00:00-05:00")

    def test_cambio_al_mismo_origen_se_acepta_y_recalcula(self):
        resultado = procesar(radicada(1, "2026-10-19T10:00:00-05:00"),
                             ev(2, "2026-10-21T09:00:00-05:00", "cambio_origen", valor="usuario"))
        self.assertEqual(motivos(resultado), [])
        self.assertEqual(formatear(resultado.casos[R].plazo), "2026-11-10T23:59:59-05:00")

    def test_cambio_de_origen_con_el_plazo_ya_vencido(self):
        # Tutela recibida el 1 oct (vencía el 3 oct); el 20 oct se corrige a usuario -> 15 días hábiles desde el 1 oct.
        resultado = procesar(radicada(1, "2026-10-01T10:00:00-05:00", canal="correo",
                                      remitente="pqr@eps-ejemplo.test", asunto="tutela"),
                             ev(2, "2026-10-20T10:00:00-05:00", "cambio_origen", valor="usuario"))
        caso = resultado.casos[R]
        self.assertEqual(caso.origen, "usuario")
        self.assertEqual(formatear(caso.plazo), "2026-10-23T23:59:59-05:00")

    def test_cambio_de_origen_invalido_no_cambia_nada(self):
        resultado = procesar(radicada(1, "2026-10-19T10:00:00-05:00"),
                             ev(2, "2026-10-21T09:00:00-05:00", "cambio_origen", valor="eps"))
        caso = resultado.casos[R]
        self.assertEqual(motivos(resultado), [(2, "origen_invalido")])
        self.assertEqual((caso.origen, formatear(caso.plazo)), ("usuario", "2026-11-10T23:59:59-05:00"))


class TestRespuesta(unittest.TestCase):
    def test_respuesta_valida_guarda_el_instante(self):
        resultado = procesar(radicada(1, "2026-10-20T10:00:00-05:00", tipo="peticion"),
                             ev(2, "2026-10-22T16:15:42Z", "respuesta"))
        self.assertEqual(formatear(resultado.casos[R].respondida_el), "2026-10-22T11:15:42-05:00")

    def test_respuesta_fuera_de_plazo_se_acepta(self):
        # Llegar tarde no es un motivo de rechazo: el motor la guarda y la evaluación dirá a_tiempo = no.
        resultado = procesar(radicada(1, "2026-10-21T09:00:00-05:00", canal="correo",
                                      remitente="pqr@eps-ejemplo.test", asunto="SUPERSALUD queja"),
                             ev(2, "2026-10-22T08:30:00-05:00", "procedencia", valor="si"),
                             ev(3, "2026-10-23T09:00:01-05:00", "respuesta"))
        caso = resultado.casos[R]
        self.assertEqual(motivos(resultado), [])
        self.assertGreater(caso.respondida_el, caso.plazo)

    def test_el_caso_no_se_reabre(self):
        resultado = procesar(radicada(1, "2026-10-02T19:45:00-05:00", tipo="peticion"),
                             ev(2, "2026-10-22T10:12:00-05:00", "respuesta"),
                             ev(3, "2026-10-23T09:00:00-05:00", "respuesta"),
                             ev(4, "2026-10-24T09:00:00-05:00", "cambio_origen", valor="tutela"))
        caso = resultado.casos[R]
        self.assertEqual(motivos(resultado), [(3, "ya_respondida"), (4, "ya_respondida")])
        self.assertEqual(formatear(caso.respondida_el), "2026-10-22T10:12:00-05:00")
        self.assertEqual(caso.origen, "usuario")

    def test_respuesta_rechazada_por_falta_de_procedencia_no_cierra_el_caso(self):
        # PQR-26-0116: respuesta sin procedencia (rechazada), luego procedencia y respuesta válidas.
        resultado = procesar(radicada(1, "2026-10-19T10:00:00-05:00"),
                             ev(2, "2026-10-26T15:00:00-05:00", "respuesta"),
                             ev(3, "2026-10-26T15:20:00-05:00", "procedencia", valor="si"),
                             ev(4, "2026-10-26T15:30:00-05:00", "respuesta"))
        self.assertEqual(motivos(resultado), [(2, "falta_procedencia")])
        self.assertEqual(formatear(resultado.casos[R].respondida_el), "2026-10-26T15:30:00-05:00")


if __name__ == "__main__":
    unittest.main()
