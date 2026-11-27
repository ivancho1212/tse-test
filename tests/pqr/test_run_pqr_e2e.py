"""Prueba de punta a punta: ejecuta `main.py run-pqr` como lo harán los evaluadores y compara con esperado/."""
import csv
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
DATA = RAIZ / "data/A_plazos-pqr"
ESCENARIO = DATA / "escenario_publico"
ESPERADO = ESCENARIO / "esperado"


def run_pqr(escenario: Path, salida: Path, data: Path) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(RAIZ / "main.py"), "run-pqr", str(escenario), str(salida), "--data", str(data)],
                          capture_output=True, text=True, cwd=tempfile.gettempdir())


def filas(ruta: Path) -> list[list[str]]:
    with open(ruta, encoding="utf-8", newline="") as f:
        return list(csv.reader(f))


class TestRunPqrEscenarioPublico(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.salida = Path(cls.tmp.name) / "salida"   # no existe: el comando debe crearla
        cls.proceso = run_pqr(ESCENARIO, cls.salida, DATA)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_termina_bien(self):
        self.assertEqual(self.proceso.returncode, 0, self.proceso.stderr)

    def test_casos_csv_igual_al_esperado(self):
        # Mismo encabezado, mismas filas y en el mismo orden (por radicado).
        self.assertEqual(filas(self.salida / "casos.csv"), filas(ESPERADO / "casos.csv"))

    def test_rechazados_csv_igual_al_esperado(self):
        # Ordenados por id numérico; instante copiado tal cual (incluido el formato con Z si lo hubiera).
        self.assertEqual(filas(self.salida / "rechazados.csv"), filas(ESPERADO / "rechazados.csv"))

    def test_indicadores_json_igual_al_esperado(self):
        obtenido = json.loads((self.salida / "indicadores.json").read_text(encoding="utf-8"))
        esperado = json.loads((ESPERADO / "indicadores.json").read_text(encoding="utf-8"))
        self.assertEqual(obtenido, esperado)

    def test_csv_en_utf8_con_saltos_lf(self):
        for nombre in ["casos.csv", "rechazados.csv"]:
            contenido = (self.salida / nombre).read_bytes()
            contenido.decode("utf-8")
            self.assertNotIn(b"\r", contenido, nombre)


class TestRunPqrErrores(unittest.TestCase):
    def test_archivo_faltante_da_mensaje_y_codigo_distinto_de_cero(self):
        with tempfile.TemporaryDirectory() as tmp:
            proceso = run_pqr(Path(tmp), Path(tmp) / "salida", DATA)   # carpeta sin escenario.json
        self.assertNotEqual(proceso.returncode, 0)
        self.assertIn("No se pudo leer", proceso.stderr)

    def test_data_es_obligatorio(self):
        proceso = subprocess.run([sys.executable, str(RAIZ / "main.py"), "run-pqr", str(ESCENARIO), "salida"],
                                 capture_output=True, text=True)
        self.assertNotEqual(proceso.returncode, 0)
        self.assertIn("--data", proceso.stderr)


if __name__ == "__main__":
    unittest.main()
