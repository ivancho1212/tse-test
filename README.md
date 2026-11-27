# Prueba técnica TSE

Dos partes independientes, en Python 3.11+ y solo con la biblioteca estándar (sin dependencias que instalar).

| Parte | Carpeta | Estado |
|---|---|---|
| A. Plazos de PQR | `pqr/` | `run-pqr` listo; página pendiente |
| B. Indicadores SST | `sst/` | pendiente |

## Comandos

```bash
# Pruebas (todas)
python3 -m unittest discover -s tests -t .
```

```bash
# Parte A: escribe casos.csv, rechazados.csv e indicadores.json en la carpeta de salida
python3 main.py run-pqr data/A_plazos-pqr/escenario_publico salidas/pqr_publico --data data/A_plazos-pqr
```

Los comandos `pagina-pqr` y `run-sst` se documentan aquí cuando estén listos.

## Estructura

- `comun/`: utilidades técnicas compartidas (archivos, redondeo). Sin reglas de negocio.
- `pqr/`: reglas y comando de la Parte A.
- `tests/`: pruebas por regla y del escenario público completo.
- `data/`: datos entregados con la prueba, sin modificar.
- `salidas/pqr_publico/`: salida de `run-pqr` para el escenario público (igual a `esperado/`).
