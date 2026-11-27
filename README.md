# Prueba técnica TSE

Dos partes independientes, en Python 3.10+ y solo con la biblioteca estándar (sin dependencias que instalar).

| Parte | Carpeta | Estado |
|---|---|---|
| A. Plazos de PQR | `pqr/` | en desarrollo |
| B. Indicadores SST | `sst/` | pendiente |

## Comandos

```bash
# Pruebas (todas)
python3 -m unittest discover -s tests -t .
```

Los comandos `run-pqr`, `pagina-pqr` y `run-sst` se documentan aquí cuando estén listos.

## Estructura

- `comun/`: utilidades técnicas compartidas (archivos, redondeo). Sin reglas de negocio.
- `pqr/`: reglas y comando de la Parte A.
- `tests/`: pruebas por regla y del escenario público completo.
- `data/`: datos entregados con la prueba, sin modificar.
- `salidas/`: salida de nuestros comandos para los escenarios públicos.
