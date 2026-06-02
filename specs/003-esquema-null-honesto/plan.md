# Plan 003 — Esquema null-honesto y coherencia en consolidación

> HOW de la spec 003. Cambios mínimos y localizados (P5) sobre los modelos Pydantic de `crew.py`
> y la tarea de consolidación. No cambia motores, pipeline ni `llm` por defecto.

| Campo | Valor |
| --- | --- |
| Spec | specs/003-esquema-null-honesto/spec.md |
| Estado | done |
| Fecha | 2026-06-02 |

## 1. Resumen técnico

Se relaja el esquema `Albaran` para que los campos que pueden faltar sean `Optional[...] = None`
(honestidad P3), se introduce un modelo `AlbaranRaw` sin `confidence` para la fase de análisis, y se
añade un **guardrail de coherencia** en la consolidación que verifica Σitems vs totales sin abortar.
Los `expected_output` de las tareas se alinean para no exigir lo que el esquema ya no obliga.

## 2. Componentes afectados

| Componente | Cambio | FR cubiertos |
| --- | --- | --- |
| `src/crewai_vision_tool/crew.py` | Campos `Optional` con default `None`; nuevo `AlbaranRaw`; guardrail de coherencia en la consolidación | FR-001..005 |
| `config/tasks.yaml` | Ajustar `expected_output` del análisis (no exigir confidence) y de la consolidación (reflejar discrepancia, no inventar) | FR-002, FR-003, FR-005 |
| `specs/001…/contracts/albaran.schema.json` | (referencia) el contrato 001 se mantiene; este plan publica el contrato revisado en `contracts/` de 003 | FR-001 |

> Si 002 ya separó consolidación y reporte, el guardrail se añade a la tarea de **consolidación**
> (`document_validation_task`). Si 002 aún no está aplicada, el guardrail va igualmente en esa tarea.

## 3. Decisiones de diseño

### D1 — Campos opcionales con default `null` (FR-001, FR-002, FR-004)
- **Contexto:** los `Field(...)` obligatorios chocan con la política de `null` honesto.
- **Elección:** `Optional[...] = None` para `document_info.{number,date,company,nif}`, `client.*`,
  `item.{sku,quantity,unit_price,base,total_price}`, `totals.*`, `delivery.*`, `notes`. Se mantienen
  obligatorios solo `items` (lista, puede ser `[]`) y `document_info.type` (constante "albarán").
- **Alternativa descartada:** validadores que conviertan ""→None en todos los campos (más frágil).
- **Impacto:** documentos parciales válidos; el LLM ya no necesita inventar. Cambio retrocompatible
  para documentos completos (los valores presentes siguen validando).

### D2 — Modelo `AlbaranRaw` para la fase de análisis (FR-003)
- **Contexto:** el análisis pide `confidence = null`, pero `Item.confidence` es obligatorio.
- **Elección:** definir `ItemRaw`/`AlbaranRaw` **sin** `confidence`; las tres tareas de análisis usan
  `output_pydantic=AlbaranRaw`. La consolidación usa `Albaran` (con `confidence` por ítem, opcional→
  asignado en consolidación).
- **Alternativa descartada:** un único modelo con `confidence: Optional[str]=None` (más simple, válido
  como mínimo viable). Se prefiere separar contratos por etapa (design-task: "un contrato por etapa"),
  pero se acepta la variante de un solo modelo si se quiere minimizar superficie.
- **Impacto:** contrato explícito por fase; menos ambigüedad para el LLM.

### D3 — Guardrail de coherencia en consolidación (FR-005)
- **Contexto:** FR-008 (spec 001) pide validar Σitems vs totales; hoy no hay verificación determinista.
- **Elección:** añadir un `guardrail` (función determinista) a la tarea de consolidación que:
  1) parsee el `Albaran` consolidado, 2) si hay datos suficientes, compare `Σ items.total_price` con
  `totals.subtotal`/`total` dentro de una **tolerancia** (p. ej. 1%), 3) si no cuadra, devuelva
  `(False, mensaje)` para que el agente lo refleje/ajuste **sin inventar**; nunca fabricar el total.
  Usar `guardrail_max_retries` (atributo vigente; `max_retries` está deprecado).
- **Alternativa descartada:** guardrail LLM (no determinista) — se prefiere función pura (P4).
- **Impacto:** una validación barata y determinista; coste acotado por `guardrail_max_retries`.

```python
# Esbozo del guardrail (HOW; irá en crew.py)
def coherencia_totales(output) -> tuple[bool, object]:
    alb = output.pydantic
    if not alb or not alb.items or alb.totals is None:
        return (True, output)                      # nada que comparar -> no bloquear
    suma = sum(i.total_price for i in alb.items if i.total_price is not None)
    ref = alb.totals.subtotal if alb.totals.subtotal is not None else alb.totals.total
    if ref is None:
        return (True, output)
    if abs(suma - ref) > max(0.01 * abs(ref), 0.01):
        return (False, f"Σitems={suma} no coincide con {ref}. Refleja la discrepancia; no inventes el total.")
    return (True, output)
```

## 4. Contratos / interfaces

- **Entrada:** sin cambios (`inputs={"image_url": "..."}`).
- **Salida de análisis:** `AlbaranRaw` (sin `confidence`).
- **Salida final:** `Albaran` null-honesto con `confidence` por ítem → `output/document_final.json`.
- Contrato JSON revisado en `contracts/albaran.schema.json` (este directorio) y
  `contracts/albaran_raw.schema.json`.

## 5. Riesgos y mitigaciones

| Riesgo | Prob. | Impacto | Mitigación |
| --- | --- | --- | --- |
| Relajar a opcional permite "todo null" trivial | media | bajo | el guardrail y los prompts siguen exigiendo extraer lo legible; `null` solo para ausente |
| Tolerancia del guardrail mal calibrada | media | medio | tolerancia configurable (1%); empezar laxo y endurecer con el set de prueba |
| Dos modelos aumentan mantenimiento | baja | bajo | aceptar variante de un solo modelo si se prefiere; documentar la elección |
| Regresión en documentos completos | baja | alto | tests de paridad (caso válido) + smoke manual (FR-006) |

## 6. Estrategia de pruebas (P4)

- **Unitarias sin red:** instanciar `AlbaranRaw`/`Albaran` con: (a) caso completo válido, (b) todo
  `null` + `items: []`, (c) ítem con `quantity=None`. Todas deben validar sin excepción.
- **Guardrail:** tests de `coherencia_totales` con suma coincidente, discrepante y datos insuficientes.
- **Sintaxis/contratos:** `python -m compileall src`; validar JSON de ejemplo contra
  `contracts/albaran.schema.json`.
- **Smoke real (manual, requiere claves):** `crewai run` sobre `input/`; confirmar paridad y que un
  documento parcial no rompe la validación.

## 7. Cumplimiento de la constitución

- **P1/P2:** WHAT en `spec.md`, HOW aquí; sin scope creep (no toca motores/pipeline/llm).
- **P3:** el contrato ahora **permite** la honestidad de datos (núcleo de esta spec).
- **P4:** pruebas deterministas + guardrail de función pura.
- **P5:** cambios mínimos y reversibles sobre `crew.py`/`tasks.yaml`.
- **P8:** se actualizará `tasks.md` y la doc/`data-model` afectada.
