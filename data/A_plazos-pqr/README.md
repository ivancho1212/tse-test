# Data for Part A, "Plazos de PQR"

- **Source:** synthetic, made up for this assessment. Names, emails (`@ejemplo.test`,
  `@eps-ejemplo.test`) and phone numbers (`+57 399 555 xxxx`) are invented; the holidays are Colombia's public
  holidays for 2026–2027 (Ley 51 de 1983).
- **Licence:** for this assessment only. Do not reuse or publish.
- **Confidentiality:** no personal data, no real people, no patient data.
- **Used for:** the `run-pqr` command, its tests and the "¿Qué PQR vencen primero?" page.

| File | What it is |
|---|---|
| `config.json` | Time zone, deadlines (15 working days / 48 hours), traffic-light thresholds, EPS email domains. |
| `festivos_co.csv` | Colombian public holidays 2026–2027: `fecha` (YYYY-MM-DD), `nombre`. |
| `escenario_publico/escenario.json` | The public scenario: `nombre`, `evaluar_en`, `mes_indicador`. |
| `escenario_publico/eventos.csv` | The scenario's raw events, in id order (not time order). |
| `escenario_publico/esperado/casos.csv` | Expected output: one row per case at `evaluar_en`. |
| `escenario_publico/esperado/rechazados.csv` | Expected output: the refused events and why. |
| `escenario_publico/esperado/indicadores.json` | Expected output: the month's on-time figure and the count of overdue open cases. |
