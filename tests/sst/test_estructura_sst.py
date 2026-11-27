"""Los datos de la Parte B están en su sitio y se leen. El comando run-sst se prueba en test_run_sst_e2e.py."""
import unittest
from pathlib import Path

from comun.archivos import leer_csv, leer_json

RAIZ = Path(__file__).resolve().parents[2]
DATA = RAIZ / "data/B_indicadores-sst"
ESCENARIO = DATA / "escenario_publico"

# archivo -> (encabezado exacto, número de filas sin contar el encabezado)
CSVS = {
    DATA / "cargos.csv": (["codigo", "cargo", "jornada"], 8),
    DATA / "personas.csv": (["codigo", "nombres", "apellidos", "cargo", "fecha_ingreso", "fecha_retiro"], 50),
    DATA / "festivos_co.csv": (["fecha", "nombre"], 36),
    ESCENARIO / "accidentes.csv": (["id", "persona", "fecha", "mortal", "dias_cargados"], 12),
    ESCENARIO / "ausencias.csv": (["id", "persona", "tipo", "desde", "hasta", "accidente_id"], 41),
    ESCENARIO / "esperado/detalle.csv": (["persona", "dias_programados", "dias_ausencia", "dias_incapacidad_at"], 46),
    ESCENARIO / "esperado/rechazados.csv": (["archivo", "id", "motivo"], 14),
}


class TestDatosParteB(unittest.TestCase):
    def test_csv_se_leen_con_su_encabezado_y_filas(self):
        for ruta, (encabezado, filas) in CSVS.items():
            with self.subTest(archivo=ruta.name):
                contenido = leer_csv(ruta)
                self.assertEqual(list(contenido[0].keys()), encabezado)
                self.assertEqual(len(contenido), filas)

    def test_json_se_leen(self):
        self.assertEqual(leer_json(DATA / "config.json")["redondeo_decimales"], 1)
        self.assertEqual(leer_json(ESCENARIO / "escenario.json"), {"nombre": "publico-2026-10", "mes": "2026-10"})
        esperado = leer_json(ESCENARIO / "esperado/indicadores.json")
        self.assertEqual(esperado["trabajadores_del_mes"], 46)

    def test_cada_persona_tiene_un_cargo_existente(self):
        cargos = {c["codigo"] for c in leer_csv(DATA / "cargos.csv")}
        self.assertTrue(all(p["cargo"] in cargos for p in leer_csv(DATA / "personas.csv")))


if __name__ == "__main__":
    unittest.main()
