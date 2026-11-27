"""Punto de entrada de la prueba. Solo interpreta argumentos y llama al flujo de cada parte.

  python3 main.py run-pqr <carpeta-escenario> <carpeta-salida> --data <carpeta-data>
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


def crear_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="main.py", description="Prueba técnica TSE")
    comandos = parser.add_subparsers(dest="comando", required=True)

    pqr = comandos.add_parser("run-pqr", help="Parte A: plazos de PQR")
    pqr.add_argument("escenario", help="carpeta con escenario.json y eventos.csv")
    pqr.add_argument("salida", help="carpeta donde se escriben los resultados")
    pqr.add_argument("--data", required=True, help="carpeta con config.json y festivos_co.csv")
    pqr.set_defaults(ejecutar=run_pqr)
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
