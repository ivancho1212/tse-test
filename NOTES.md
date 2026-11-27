# Notas

## Tiempo dedicado
| Parte | Horas |
|---|---|
| A. PQR | ~3 h |
| B. SST | ~1 h |

## Parte A: decisiones e interpretaciones

**Tiempo: ~3 horas**, en total: análisis del enunciado, interpretación de reglas, diseño, implementación con apoyo
de IA, revisión etapa por etapa, pruebas, integración y página.

- **Hora de Bogotá:** cada instante se convierte a Bogotá (UTC−5 fijo, sin horario de verano) antes de tomar su
  fecha. Ej.: `2026-10-15T03:30:00Z` se recibe el 14 de octubre.
- **Plazo usuario:** el 15.º día hábil estrictamente después de la fecha de recepción (lunes a viernes sin festivos;
  el día de recepción nunca cuenta), a las 23:59:59 de Bogotá. **Plazo EPS:** recepción + 48 h exactas, sin calendario.
- **Origen:** EPS solo si se cumplen las tres condiciones (canal `correo`, dominio tras el último `@` en
  `dominios_eps`, etiqueta en el asunto). Prioridad: tutela → supersalud → jurídico; solo palabras exactas.
  Interpreté que `canal` se compara exacto (`Correo` no cuenta) y que «spaces trimmed» quita todo espacio en blanco.
- **Cambio de origen:** recalcula el plazo desde la recepción original, también si el origen no cambia o el plazo
  ya había vencido.
- **Validaciones:** en el orden exacto de la regla 8; la primera que falla da el motivo y el evento no cambia nada.
  `tipo` y `valor` se comparan sin normalizar.
- **Eventos posteriores a `evaluar_en`:** el enunciado dice que no vendrán; si llegaran, se ignoran y no aparecen en
  `rechazados.csv` (no es un motivo de rechazo definido).
- **Oportunidad:** con `Decimal` y redondeo half up (`round()` de Python da 81.2 para 81.25).
- **Página (presentación, no definida en el enunciado):** los minutos de EPS se truncan (nunca se muestra más tiempo
  del que queda); una EPS vencida muestra el tiempo transcurrido («Venció hace 143 h 0 min»); un caso de usuario
  vencido muestra su fecha de vencimiento, sin calcular días hábiles de atraso (sería una regla no definida).

## Parte B: decisiones e interpretaciones

**Tiempo: ~1 hora.**

- **Fechas y empleo:** todas las fechas son días del calendario de Bogotá, sin horas ni conversión de zona. Fecha
  válida = exactamente `YYYY-MM-DD` con dígitos 0–9 y una fecha real. Empleada si `ingreso ≤ día < retiro`.
- **Crudo vs. aceptado:** accidentes y ausencias se leen como texto y se validan así (sin recortar ni normalizar;
  ids comparados como texto, `011` ≠ `11`). Solo los aceptados se convierten y llegan a los cálculos; un rechazado
  no puede contar en nada.
- **Validación:** en el orden exacto de las reglas 4 y 5; primero accidentes, porque una `incapacidad_laboral`
  necesita saber si su accidente quedó aceptado. `dias_cargados` se valida con `[0-9]+` (`007` sí; `+7`, `7.0`, no).
- **Tres conteos distintos por trabajador:** días programados (empleo + jornada L-V/L-S − domingos − festivos);
  días de ausencia (programados cubiertos por una incapacidad común o laboral); días de incapacidad AT (días de
  calendario empleados cubiertos por una laboral, domingos y festivos incluidos). Un día cubierto dos veces cuenta una.
- **Severidad:** días AT del mes (aunque el accidente sea de un mes anterior) + `dias_cargados` solo de los
  accidentes del mes. **Mortalidad:** acumulada del 1 de enero al fin del mes.
- **Redondeo:** `Decimal` half up a `redondeo_decimales`; `null` si el denominador es 0 (los conteos se escriben igual).
- **Interpretación:** una `incapacidad_laboral` que empieza antes de la fecha de su accidente no tiene tratamiento
  especial: si pasa las validaciones de la regla 5 se acepta y sus días cuentan normalmente.

## Uso de IA
- **Parte A:** usé IA como apoyo para implementar y revisar el código y las pruebas, etapa por etapa. Revisé cada
  etapa y su resultado contra el escenario público, y puedo explicar y modificar cualquier línea durante la
  revisión técnica.
- **Parte B:** igual: IA como apoyo en el desarrollo, la revisión y las pruebas. Revisé y validé el código final
  contra el escenario público y las reglas del enunciado.

## Qué haría después
- Parte B: nada pendiente; queda lista para revisión.
