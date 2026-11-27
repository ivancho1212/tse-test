# Prueba técnica TSE

Dos partes independientes, en Python 3.11+ y solo con la biblioteca estándar (sin dependencias que instalar).

| Parte | Carpeta | Estado |
|---|---|---|
| A. Plazos de PQR | `pqr/` | listo (`run-pqr` y `pagina-pqr`) |
| B. Indicadores SST | `sst/` | en desarrollo (datos y punto de entrada `run-sst`) |

## Comandos

```bash
# Pruebas (todas)
python3 -m unittest discover -s tests -t .
```

```bash
# Parte A: escribe casos.csv, rechazados.csv e indicadores.json en la carpeta de salida
python3 main.py run-pqr data/A_plazos-pqr/escenario_publico salidas/pqr_publico --data data/A_plazos-pqr
```

```bash
# Parte A: página «¿Qué PQR vencen primero?» (HTML estático; se abre con doble clic o en el navegador)
python3 main.py pagina-pqr data/A_plazos-pqr/escenario_publico salidas/pagina_pqr.html --data data/A_plazos-pqr
```

El comando `run-sst` se documenta aquí cuando esté listo.

## Estructura

- `comun/`: utilidades técnicas compartidas (archivos, redondeo). Sin reglas de negocio.
- `pqr/`: reglas y comando de la Parte A.
- `sst/`: reglas y comando de la Parte B.
- `tests/`: pruebas por regla y del escenario público completo.
- `data/`: datos entregados con la prueba, sin modificar.
- `salidas/pqr_publico/`: salida de `run-pqr` para el escenario público (igual a `esperado/`).
- `salidas/pagina_pqr.html`: la página generada para el escenario público.
