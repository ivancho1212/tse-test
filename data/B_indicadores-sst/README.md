# Data for Part B (Indicadores SST del mes)

- **Source:** synthetic, made up for this assessment. Holidays follow Ley 51 de 1983.
- **Licence:** for this assessment only.
- **Confidentiality:** no personal data. Every name, code and record is invented.
- **Used for:** the inputs of `run-sst` and the expected output of the public scenario.

| File | Contents |
|---|---|
| `config.json` | Time zone and number of decimals for rounding. |
| `festivos_co.csv` | Colombian public holidays, 2026 and 2027 (`fecha,nombre`). |
| `cargos.csv` | The 8 positions and their working week (`L-V` or `L-S`). |
| `personas.csv` | 50 staff with position, start date and leaving date (first day not employed). |
| `escenario_publico/escenario.json` | Scenario name and month (October 2026). |
| `escenario_publico/accidentes.csv` | Work accidents, January to October 2026, some invalid on purpose. |
| `escenario_publico/ausencias.csv` | Absences around October 2026, some invalid on purpose. |
| `escenario_publico/esperado/` | Expected output: `indicadores.json`, `detalle.csv`, `rechazados.csv`. |
