# Spec 002 — Corrección de configuración del crew (parámetros ignorados y tarea multiobjetivo)

> Override local de Spec Kit para crewai-vision-tool. Solo **WHAT/WHY**: prohibido detalle de
> implementación (eso va a `plan.md`). Marca lo desconocido con `[NEEDS CLARIFICATION: ...]`.

| Campo | Valor |
| --- | --- |
| ID | 002 |
| Estado | done |
| Autor | Equipo crewai-vision-tool |
| Fecha | 2026-06-02 |
| Principios aplicables | P1, P2, P3, P4, P5, P7, P8 (ver `.specify/memory/constitution.md`) |

## 1. Visión / problema

Una auditoría del pipeline guiada por las skills oficiales de CrewAI (`design-task`, `design-agent`,
`ask-docs`) reveló que parte de la configuración del crew **no surte efecto**: hay parámetros que no
existen en la API de CrewAI y se ignoran de forma silenciosa, dando una falsa sensación de control
(reintentos, temperatura). Además, la tarea de validación mezcla dos objetivos en uno, lo que impide
capturar de forma fiable sus dos entregables.

El riesgo es de **honestidad de datos y reproducibilidad** (P3, P7): el comportamiento real del
pipeline difiere del que sugiere la configuración. Esta spec define el resultado esperado: que la
configuración del crew sea veraz (todo parámetro presente tiene efecto real) y que cada tarea tenga
un único objetivo con sus salidas correctamente capturadas.

## 2. Actores / personas

- **Desarrollador/a del pipeline** — necesita que la configuración (YAML) refleje el comportamiento
  real del crew para razonar sobre coste, reintentos y calidad.
- **Operador/a de extracción** — espera obtener tanto el albarán consolidado como un reporte de
  validación legible y persistido de forma fiable.

## 3. User stories

> Independientes, priorizadas y con valor propio. Cada una debe poder entregarse y validarse sola.

### US1 — Configuración veraz de tareas (P1)
Como **desarrollador/a** quiero que **ningún parámetro de tarea sea ignorado silenciosamente** para
**confiar en que el control de reintentos/iteración declarado es el que se aplica**.
- **Criterio de aceptación:** la configuración de tareas no contiene atributos inexistentes en la API
  de CrewAI; el control de reintentos por tarea (si se desea) es efectivo y verificable.

### US2 — Configuración veraz de agentes (P2)
Como **desarrollador/a** quiero que **la temperatura y los límites de iteración del agente se apliquen
realmente** para **que la salida del analista estructurado sea reproducible y no quede a merced de
valores por defecto no declarados**.
- **Criterio de aceptación:** la temperatura efectiva del agente analista coincide con la declarada;
  los extractores con herramienta disponen de iteraciones suficientes para invocar su tool y responder.

### US3 — Tarea de validación con un único objetivo (P3)
Como **operador/a** quiero **obtener el albarán consolidado y el reporte de validación como salidas
bien definidas y persistidas** para **poder auditar las decisiones de consolidación sin perder datos**.
- **Criterio de aceptación:** el JSON consolidado y el reporte de validación se generan y persisten
  ambos de forma fiable; ninguna salida se pierde por solaparse en un único entregable.

## 4. Requisitos funcionales

> Atómicos, numerados y verificables. Referencia trazable desde `tasks.md`.

- **FR-001** — Ningún archivo de configuración de tareas (`tasks.yaml`) debe declarar atributos que no
  existan en la API de `Task` de CrewAI (p. ej. `max_iter`, `num_retries`).
- **FR-002** — El control de reintentos se expresa a nivel de **agente** (`max_retry_limit`), no con
  atributos de tarea inexistentes/deprecados. No se introducen reintentos por tarea en esta spec.
- **FR-003** — La temperatura del agente analista estructurado debe aplicarse de forma efectiva y
  coincidir con el valor previsto (determinismo, P7).
- **FR-004** — Los agentes extractores que usan una herramienta deben disponer de un límite de
  iteración suficiente para invocar la herramienta y producir su respuesta sin cortarse.
- **FR-005** — La generación del albarán consolidado y la del reporte de validación deben quedar como
  responsabilidades con salida propia y persistida, sin solaparse en un único entregable que provoque
  pérdida de una de ellas.
- **FR-006** — El comportamiento funcional observable del pipeline (campos extraídos, items, totales)
  no debe degradarse respecto al actual a causa de estos cambios de configuración (P5).

## 5. Edge cases

| Caso | Entrada | Comportamiento esperado |
| --- | --- | --- |
| Imagen ilegible | Foto borrosa/sin texto | JSON con `null` en los campos; sin invención (P3) |
| Campo ausente | Albarán sin NIF de cliente | `null` en ese campo, no inventado |
| Conflicto entre motores OCR | Tres JSON discrepantes | Se consolida priorizando coincidencia/claridad y la discrepancia queda registrada en el reporte |
| Extractor agota iteraciones | `max_iter` insuficiente | El agente debe poder invocar su tool y responder; no debe quedarse sin completar por límite demasiado bajo |

## 6. Criterios de éxito (medibles)

- 0 atributos inexistentes/deprecados en `tasks.yaml` y `agents.yaml` (revisión de configuración).
- La temperatura efectiva del analista es la declarada (verificable por inspección de configuración/log).
- Ambos entregables de validación (`document_final.json` y reporte de validación) se producen y persisten
  en una ejecución de referencia.
- `python -m compileall src` sin errores y YAML válidos tras el cambio (P4).
- Paridad funcional: en el set de prueba, el nº de items y campos obligatorios correctos no empeora
  respecto a la línea base previa al cambio.

## 7. Entidades clave (resumen)

> Vista de dominio de alto nivel. El modelo detallado va en `data-model.md`.

- **Albarán** — documento objetivo de extracción (estructura ya definida en código). Esta spec no
  modifica su esquema; solo cómo se configuran tareas/agentes que lo producen.
- **Reporte de validación** — resumen de discrepancias y decisiones de consolidación con confianza por sección.

## 8. Supuestos y límites (out of scope)

- **Supuesto:** los parámetros detectados como inválidos se ignoran hoy silenciosamente (no rompen la
  ejecución), por lo que su eliminación/corrección no altera el comportamiento actual salvo donde se
  busca expresamente activar el efecto (temperatura, reintentos, iteraciones).
- **Fuera de alcance:** cambiar el esquema `Albaran`, añadir/quitar motores OCR, cambiar el `llm` por
  defecto, o reordenar el pipeline. Cualquiera de ellos requeriría su propia spec.
- **Fuera de alcance:** introducir guardrails de validación nuevos (se valorará en una spec posterior).

## 9. Clarificaciones resueltas

- **Reintentos:** se controlan a nivel de **agente** (`max_retry_limit`); no se añaden reintentos por
  tarea. (Decidido 2026-06-02.)
- **Reporte de validación:** se persiste como **Markdown aparte** (`output/validation_report.md`),
  separado del JSON consolidado (`output/document_final.json`). (Decidido 2026-06-02.)
- **Temperatura del analista:** objetivo **0.2**. (Decidido 2026-06-02.)
