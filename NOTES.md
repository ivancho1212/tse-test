# Notas

## Tiempo dedicado
| Parte | Horas |
|---|---|
| A. PQR | ~3 h |
| B. SST | — |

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
(se completa al terminar la parte)

## Uso de IA
- **Parte A:** usé IA como apoyo para implementar y revisar el código y las pruebas, etapa por etapa. Revisé cada
  etapa y su resultado contra el escenario público, y puedo explicar y modificar cualquier línea durante la
  revisión técnica.

## Qué haría después
- Parte B (SST): el comando `run-sst` con sus pruebas, en `sst/`, separada de la Parte A.
