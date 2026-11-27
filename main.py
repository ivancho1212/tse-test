"""Punto de entrada de la prueba. Solo interpreta argumentos y llama al flujo de cada parte.

  python3 main.py run-pqr <carpeta-escenario> <carpeta-salida> --data <carpeta-data>
  python3 main.py pagina-pqr <carpeta-escenario> <archivo.html> --data <carpeta-data>
  python3 main.py run-sst <carpeta-escenario> <carpeta-salida> --data <carpeta-data>
"""
import argparse
import sys
from pathlib import Path

from comun.archivos import ErrorDeEntrada


def run_pqr(args: argparse.Namespace) -> None:
    from pqr.proceso import procesar_escenario
    from pqr.salida import escribir_salidas

    resultado = procesar_escenario(Path(args.escenario), Path(args.data))
    escribir_salidas(resultado, Path(args.salida))
    print(f"run-pqr: {len(resultado.evaluaciones)} casos y {len(resultado.rechazos)} rechazados escritos en {args.salida}")


def pagina_pqr(args: argparse.Namespace) -> None:
    from pqr.pagina import generar_html
    from pqr.proceso import procesar_escenario

    resultado = procesar_escenario(Path(args.escenario), Path(args.data))
    archivo = Path(args.html)
    archivo.parent.mkdir(parents=True, exist_ok=True)
    archivo.write_text(generar_html(resultado), encoding="utf-8")
    print(f"pagina-pqr: página escrita en {archivo}. Ábrela en el navegador.")


def run_sst(args: argparse.Namespace) -> None:
    from sst.proceso import procesar_escenario
    from sst.salida import escribir_salidas

    resultado = procesar_escenario(Path(args.escenario), Path(args.data))
    escribir_salidas(resultado, Path(args.salida))
    print(f"run-sst: {len(resultado.detalle)} trabajadores y {len(resultado.rechazos)} rechazados escritos en {args.salida}")


def crear_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="main.py", description="Prueba técnica TSE")
    comandos = parser.add_subparsers(dest="comando", required=True)

    pqr = comandos.add_parser("run-pqr", help="Parte A: plazos de PQR")
    pqr.add_argument("escenario", help="carpeta con escenario.json y eventos.csv")
    pqr.add_argument("salida", help="carpeta donde se escriben los resultados")
    pqr.add_argument("--data", required=True, help="carpeta con config.json y festivos_co.csv")
    pqr.set_defaults(ejecutar=run_pqr)

    pagina = comandos.add_parser("pagina-pqr", help="Parte A: página «¿Qué PQR vencen primero?»")
    pagina.add_argument("escenario", help="carpeta con escenario.json y eventos.csv")
    pagina.add_argument("html", help="archivo HTML que se escribe")
    pagina.add_argument("--data", required=True, help="carpeta con config.json y festivos_co.csv")
    pagina.set_defaults(ejecutar=pagina_pqr)

    sst = comandos.add_parser("run-sst", help="Parte B: indicadores SST del mes")
    sst.add_argument("escenario", help="carpeta con escenario.json, accidentes.csv y ausencias.csv")
    sst.add_argument("salida", help="carpeta donde se escriben los resultados")
    sst.add_argument("--data", required=True,
                     help="carpeta con config.json, festivos_co.csv, cargos.csv y personas.csv")
    sst.set_defaults(ejecutar=run_sst)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = crear_parser().parse_args(argv)
    try:
        args.ejecutar(args)
    except ErrorDeEntrada as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
