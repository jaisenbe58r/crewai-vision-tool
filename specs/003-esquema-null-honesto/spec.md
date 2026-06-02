# Spec 003 — Esquema `Albaran` null-honesto y coherencia en consolidación

> Solo WHAT/WHY. El HOW vive en `plan.md`, `data-model.md` y `contracts/`.
> Marca lo desconocido con `[NEEDS CLARIFICATION: ...]`.

| Campo | Valor |
| --- | --- |
| ID | 003 |
| Estado | done |
| Autor | Equipo crewai-vision-tool |
| Fecha | 2026-06-02 |
| Principios aplicables | P1, P2, P3, P4, P5, P8 (`.specify/memory/constitution.md`) |
| Relación | Refuerza FR-005/FR-008/FR-009 de `001-extraccion-albaranes`. Independiente de `002-fix-crew-config`. |

## 1. Visión / problema

El esquema de salida `Albaran` declara **obligatorios** casi todos los campos (número, fecha, empresa,
NIF, cliente, cantidades, `confidence`…), mientras que la política de extracción y el principio P3
("honestidad de datos / sin alucinación") exigen devolver **`null`** cuando un dato está ausente o el
documento es ilegible. Esta contradicción provoca dos daños reales:

1. Con validación estructurada activada, un albarán parcial o ilegible **no puede representarse** sin
   incumplir el esquema → errores de validación y reintentos.
2. Para "cumplir" el esquema obligatorio, el modelo se ve empujado a **inventar** valores —exactamente
   lo que P3 prohíbe—, degradando la fidelidad (criterios CE-1 y CE-5 de la spec 001).

Además, la fase de **análisis** pide explícitamente `confidence = null`, pero el esquema obliga a un
`confidence` no nulo: el nivel de confianza solo tiene sentido tras la **consolidación**.

Esta spec define el resultado esperado: que el contrato de datos **permita la honestidad** que el
dominio exige (lo ausente es `null`, sin inventar) y que la consolidación **garantice coherencia**
sin abortar ante documentos imperfectos.

## 2. Actores / personas

- **Sistema integrador (ERP)** — consume el JSON final; necesita un esquema estable que distinga
  "dato ausente" (`null`) de "dato presente", sin valores inventados que contaminen su sistema.
- **Revisor de calidad** — audita campos `null` y de baja confianza; necesita que la confianza solo
  aparezca cuando se ha consolidado, no antes.
- **Desarrollador/a del pipeline** — necesita que la validación estructurada no falle ni fuerce
  invención ante entradas parciales.

## 3. User stories

### US1 — Representar documentos parciales sin inventar (P1)
Como **integrador** quiero que un albarán con campos ausentes o ilegibles produzca un JSON **válido**
con esos campos en `null` para **no recibir nunca datos inventados ni errores de validación**.
- **Criterio de aceptación:** un documento al que le faltan campos (p. ej. sin NIF de cliente) o
  totalmente ilegible se serializa como JSON válido con `null` en los campos ausentes, sin error.

### US2 — Confianza solo tras consolidar (P2)
Como **revisor de calidad** quiero que el **nivel de confianza** se asigne únicamente en la fase de
consolidación para **interpretarlo correctamente y no confundirlo con un valor de la fase de análisis**.
- **Criterio de aceptación:** la salida de la fase de análisis no requiere `confidence`; el documento
  final consolidado sí incluye `confidence` por ítem.

### US3 — Consolidación coherente y honesta (P2)
Como **integrador** quiero que la consolidación **verifique la coherencia matemática** (suma de líneas
frente a totales) y, si no cuadra, lo **refleje** en lugar de inventar para cuadrar, para **confiar en
los totales del documento final**.
- **Criterio de aceptación:** ante una incoherencia Σitems vs total, el resultado la señala (no la
  oculta ni fabrica un número), y la validación no aborta el pipeline.

## 4. Requisitos funcionales

- **FR-001** — Los campos del albarán que pueden faltar legítimamente se modelan como **opcionales con
  valor por defecto `null`**; un documento parcial o ilegible produce una salida **válida** sin error.
- **FR-002** — El esquema **no debe forzar la invención** de datos: cualquier campo ausente o dudoso
  permanece `null` (refuerza FR-005 de la spec 001 y el principio P3).
- **FR-003** — La fase de **análisis** no exige `confidence`; el `confidence` por ítem es propio del
  documento **consolidado** (refuerza FR-009 de la spec 001).
- **FR-004** — Se mantienen como **obligatorios** únicamente los invariantes estructurales mínimos:
  la presencia de la **lista `items`** (puede estar vacía) y `document_info.type`.
- **FR-005** — La consolidación **valida la coherencia matemática** (suma de líneas vs totales) y, si
  no cuadra, lo refleja sin abortar el pipeline ni inventar valores (operacionaliza FR-008 de la spec 001).
- **FR-006** — El cambio de contrato **no degrada** el comportamiento observable para documentos
  completos y legibles (paridad funcional, P5).

## 5. Edge cases

| Caso | Entrada | Comportamiento esperado |
| --- | --- | --- |
| Documento totalmente ilegible | foto en blanco/borrosa | JSON válido con `null` en todos los campos opcionales e `items: []`; sin error de validación |
| Campo obligatorio del documento ausente | albarán sin número | `number: null`, sin inventar |
| `confidence` en fase de análisis | salida intermedia | no se exige `confidence`; ausente o `null` es válido |
| Suma de líneas ≠ total | Σitems ≠ totals.total | se refleja la discrepancia (reporte/decisión); no se fabrica el total |
| Cantidad ilegible en un ítem | quantity no detectable | `quantity: null` permitido; el ítem no se descarta ni se inventa |

## 6. Criterios de éxito (medibles)

- **CE-1:** en el set de prueba con documentos parciales/ilegibles, **0 errores de validación** del
  esquema y **0 campos inventados** detectados en revisión.
- **CE-2:** el 100% de los ítems del documento **final** llevan `confidence`; la salida de **análisis**
  no lo exige.
- **CE-3:** en documentos completos y legibles, **paridad** (nº de items y campos obligatorios correctos
  no empeoran respecto a la línea base previa).
- **CE-4:** `python -m compileall src` sin errores y los modelos Pydantic instancian con casos
  válido / todo-null / items-vacíos sin excepción.

## 7. Entidades clave (resumen)

- **AlbaranRaw** (nuevo, conceptual) — contrato de la fase de análisis: como `Albaran` pero **sin
  `confidence`** y con campos opcionales. Detalle en `data-model.md`.
- **Albaran** — contrato del documento **final** consolidado: campos opcionales (`null`-honestos) y
  `confidence` por ítem. Detalle en `data-model.md` y `contracts/`.

## 8. Supuestos y límites (out of scope)

- **Supuesto:** el integrador acepta `null` como "dato ausente" (no requiere cadena vacía).
- **Fuera de alcance:** añadir/quitar campos de negocio nuevos, cambiar motores OCR, el `llm` por
  defecto, o reordenar el pipeline (eso es de otras specs).
- **Fuera de alcance:** cambios de configuración del crew ya tratados en `002-fix-crew-config`
  (esta spec asume 002 aplicada o independiente).

## 9. Clarificaciones

- **Resuelta:** `confidence` por ítem usa el vocabulario existente `{alto, medio, bajo}`; opcional en
  análisis, presente en el final. (Decidido 2026-06-02.)
- **Resuelta:** `totals.subtotal/total` (y el resto de `totals`) son **opcionales con `null`** también
  en el documento final; el submodelo `totals` está siempre presente pero puede tener todos sus campos
  en `null` cuando el documento no los muestra. La coherencia Σitems vs totales se verifica con el
  guardrail solo cuando hay datos suficientes. (Decidido 2026-06-02.)
