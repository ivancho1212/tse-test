"""Punta a punta: ejecuta `main.py run-sst` como proceso aparte, igual que lo harán los evaluadores."""
import csv
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
DATA = RAIZ / "data/B_indicadores-sst"
ESCENARIO = DATA / "escenario_publico"
ESPERADO = ESCENARIO / "esperado"


def ejecutar(*argumentos):
    return subprocess.run([sys.executable, str(RAIZ / "main.py"), *map(str, argumentos)],
                          capture_output=True, text=True, cwd=tempfile.gettempdir())


def filas(ruta: Path) -> list[list[str]]:
    with open(ruta, encoding="utf-8", newline="") as f:
        return list(csv.reader(f))


def leer(ruta: Path) -> dict:
    return json.loads(ruta.read_text(encoding="utf-8"))


class TestRunSstEscenarioPublico(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.salida = Path(cls.tmp.name) / "no" / "existe"   # el comando debe crear la carpeta
        cls.proceso = ejecutar("run-sst", ESCENARIO, cls.salida, "--data", DATA)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_termina_bien_y_crea_los_tres_archivos(self):
        self.assertEqual(self.proceso.returncode, 0, self.proceso.stderr)
        self.assertEqual(sorted(p.name for p in self.salida.iterdir()),
                         ["detalle.csv", "indicadores.json", "rechazados.csv"])

    def test_indicadores_json_igual_al_esperado(self):
        self.assertEqual(leer(self.salida / "indicadores.json"), leer(ESPERADO / "indicadores.json"))

    def test_valores_publicos(self):
        i = leer(self.salida / "indicadores.json")
        self.assertEqual((i["trabajadores_del_mes"], i["dias_programados_del_mes"]), (46, 1136))
        self.assertEqual([i[k]["valor"] for k in ["frecuencia", "severidad", "mortalidad", "ausentismo"]],
                         [4.3, 702.2, 14.3, 5.1])

    def test_tipos_json(self):
        # Conteos como enteros JSON y valores como números (no texto ni Decimal).
        i = leer(self.salida / "indicadores.json")
        self.assertIs(type(i["trabajadores_del_mes"]), int)
        self.assertIs(type(i["dias_programados_del_mes"]), int)
        for clave in ["frecuencia", "severidad", "mortalidad", "ausentismo"]:
            self.assertIs(type(i[clave]["valor"]), float, clave)
            self.assertIs(type(i[clave]["formula"]), str, clave)
            for campo, valor in i[clave].items():
                if campo not in ("formula", "valor"):
                    self.assertIs(type(valor), int, f"{clave}.{campo}")

    def test_detalle_csv_igual_al_esperado_y_en_orden(self):
        obtenido = filas(self.salida / "detalle.csv")
        self.assertEqual(obtenido, filas(ESPERADO / "detalle.csv"))
        self.assertEqual(len(obtenido) - 1, 46)
        personas = [f[0] for f in obtenido[1:]]
        self.assertEqual(personas, sorted(personas))

    def test_rechazados_csv_igual_al_esperado_y_en_orden(self):
        obtenido = filas(self.salida / "rechazados.csv")
        self.assertEqual(obtenido, filas(ESPERADO / "rechazados.csv"))
        archivos = [f[0] for f in obtenido[1:]]
        self.assertEqual((archivos.count("accidentes"), archivos.count("ausencias")), (5, 9))
        claves = [(0 if f[0] == "accidentes" else 1, int(f[1])) for f in obtenido[1:]]
        self.assertEqual(claves, sorted(claves))   # accidentes primero; id numérico (no '10' antes que '7')

    def test_csv_en_utf8_con_saltos_lf(self):
        for nombre in ["detalle.csv", "rechazados.csv"]:
            contenido = (self.salida / nombre).read_bytes()
            contenido.decode("utf-8")
            self.assertNotIn(b"\r", contenido, nombre)


class TestRunSstValoresNull(unittest.TestCase):
    def test_mes_sin_trabajadores_ni_accidentes(self):
        # Enero de 2010: nadie había ingresado y no hay accidentes ese año → los cuatro valores son null.
        with tempfile.TemporaryDirectory() as tmp:
            escenario = Path(tmp) / "escenario"
            shutil.copytree(ESCENARIO, escenario, ignore=shutil.ignore_patterns("esperado"))
            (escenario / "escenario.json").write_text('{"nombre": "vacio", "mes": "2010-01"}', encoding="utf-8")
            proceso = ejecutar("run-sst", escenario, Path(tmp) / "salida", "--data", DATA)
            self.assertEqual(proceso.returncode, 0, proceso.stderr)
            i = leer(Path(tmp) / "salida/indicadores.json")
            detalle = filas(Path(tmp) / "salida/detalle.csv")
        self.assertEqual([i[k]["valor"] for k in ["frecuencia", "severidad", "mortalidad", "ausentismo"]],
                         [None, None, None, None])
        self.assertEqual((i["trabajadores_del_mes"], i["mortalidad"]["accidentes_del_ano"]), (0, 0))   # conteos sí
        self.assertEqual(detalle, [["persona", "dias_programados", "dias_ausencia", "dias_incapacidad_at"]])


class TestRunSstErrores(unittest.TestCase):
    def test_data_es_obligatorio(self):
        proceso = ejecutar("run-sst", ESCENARIO, "salida")
        self.assertNotEqual(proceso.returncode, 0)
        self.assertIn("--data", proceso.stderr)

    def test_archivo_faltante_da_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            escenario = Path(tmp) / "escenario"
            shutil.copytree(ESCENARIO, escenario, ignore=shutil.ignore_patterns("esperado"))
            (escenario / "ausencias.csv").unlink()
            proceso = ejecutar("run-sst", escenario, Path(tmp) / "salida", "--data", DATA)
        self.assertEqual(proceso.returncode, 1)
        self.assertIn("No se pudo leer", proceso.stderr)
        self.assertIn("ausencias.csv", proceso.stderr)

    def test_data_sin_personas_da_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            data = Path(tmp) / "data"
            shutil.copytree(DATA, data, ignore=shutil.ignore_patterns("escenario_publico"))
            (data / "personas.csv").unlink()
            proceso = ejecutar("run-sst", ESCENARIO, Path(tmp) / "salida", "--data", data)
        self.assertEqual(proceso.returncode, 1)
        self.assertIn("personas.csv", proceso.stderr)


class TestPqrSigueIgual(unittest.TestCase):
    def test_run_pqr_produce_lo_esperado(self):
        data_pqr = RAIZ / "data/A_plazos-pqr"
        esperado = data_pqr / "escenario_publico/esperado"
        with tempfile.TemporaryDirectory() as tmp:
            proceso = ejecutar("run-pqr", data_pqr / "escenario_publico", tmp, "--data", data_pqr)
            self.assertEqual(proceso.returncode, 0, proceso.stderr)
            for nombre in ["casos.csv", "rechazados.csv"]:
                self.assertEqual(filas(Path(tmp) / nombre), filas(esperado / nombre), nombre)
            self.assertEqual(leer(Path(tmp) / "indicadores.json"), leer(esperado / "indicadores.json"))


if __name__ == "__main__":
    unittest.main()
