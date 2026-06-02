# Plan 002 — Corrección de configuración del crew

> HOW de la spec 002. Cambios mínimos y localizados (P5) sobre la configuración del crew para que
> sea **veraz** (todo parámetro tiene efecto) y cada tarea tenga **un único objetivo** (design-task §2).

| Campo | Valor |
| --- | --- |
| Spec | specs/002-fix-crew-config/spec.md |
| Estado | done |
| Fecha | 2026-06-02 |
| Decisiones de clarificación | reintentos a nivel de agente · reporte Markdown aparte · temperatura analista = 0.2 |

## 1. Resumen técnico

La auditoría con las skills `design-task`/`design-agent` y la verificación en `docs.crewai.com`
(`ask-docs`) confirmó parámetros inexistentes en la API que se ignoran silenciosamente, y una tarea
de validación con doble objetivo. Este plan los corrige sin alterar el comportamiento funcional
observable (FR-006): se eliminan atributos muertos, se activa de verdad la temperatura, se da margen
de iteración a los extractores y se separa la consolidación del reporte de validación.

## 2. Componentes afectados

| Componente | Cambio | FR cubiertos |
| --- | --- | --- |
| `config/tasks.yaml` | Quitar `max_iter`/`num_retries` de las tareas; separar consolidación y reporte | FR-001, FR-002, FR-005 |
| `config/agents.yaml` | Quitar `llm_temperature`; subir `max_iter` de extractores | FR-003, FR-004 |
| `src/crewai_vision_tool/crew.py` | Pasar `LLM(temperature=0.2)` al analista; cablear la nueva tarea de reporte | FR-003, FR-005 |

## 3. Decisiones de diseño

### D1 — Eliminar atributos de tarea inexistentes (FR-001, FR-002)
- **Contexto:** `max_iter` y `num_retries` no son atributos de `Task` en CrewAI
  ([docs/concepts/tasks](https://docs.crewai.com/concepts/tasks)); `max_iter` es de `Agent` y
  `num_retries` no existe (el antiguo `max_retries` está deprecado → `guardrail_max_retries`).
- **Elección:** eliminarlos de `tasks.yaml`. El control de reintentos queda a nivel de **agente**
  vía `max_retry_limit` (decisión de clarificación). No se introducen reintentos por tarea.
- **Impacto:** ninguno en comportamiento (hoy se ignoran); la config deja de ser engañosa.

### D2 — Temperatura/razonamiento efectivos del analista y validador (FR-003)
- **Contexto:** `llm_temperature` no es parámetro de `Agent`
  ([docs/concepts/agents](https://docs.crewai.com/en/concepts/agents)); el YAML acepta `llm` como
  string, sin temperatura ni `reasoning_effort`.
- **Elección:** en `crew.py`, construir `REASONING_LLM = LLM(model="openai/gpt-5.5", temperature=0.2,
  reasoning_effort="medium")` y pasarlo como `llm=` de `image_text_analyser` y `document_validator`;
  eliminar `llm_temperature` del YAML. El modelo `gpt-5.5` reconcilia esta decisión con la
  actualización de modelos a frontera (P7); los extractores siguen con `openai/gpt-5.4-mini` (string).
- **Alternativa descartada:** dejar la temperatura por defecto (no reproducible, contradice intención).
- **Impacto:** salida del analista/validador más determinista y con razonamiento explícito (P7);
  decisión documentada aquí. `LLM(...)` admite `reasoning_effort` (docs/concepts/llms).

### D3 — `max_iter` suficiente en extractores (FR-004)
- **Contexto:** `max_iter: 1` puede impedir que un agente con herramienta invoque la tool y luego
  redacte su respuesta (síntoma "loops to max_iter without finishing", skill `design-agent`).
- **Elección:** subir a `max_iter: 3` en los tres extractores OCR (mínimo que permite tool + respuesta
  con un reintento de margen). Cap bajo para contener coste (P7).
- **Impacto:** ligero aumento potencial de iteraciones/coste; mitigado por el cap y modelo mini.
  Cambio de `max_iter` registrado como decisión explícita (P7).

### D4 — Separar consolidación y reporte de validación (FR-005, design-task §2)
- **Contexto:** `document_validation_task` declara dos entregables (`document_final.json` y el reporte
  Markdown) con un solo `output_pydantic=Albaran` y un solo `output_file`; el reporte queda sin
  estructura ni persistencia fiable.
- **Elección:** dividir en dos tareas con un objetivo cada una:
  - `document_validation_task` → consolida y produce el `Albaran` final (`output_pydantic=Albaran`,
    `output_file: output/document_final.json`).
  - `validation_report_task` (nueva) → genera el reporte ejecutivo en **Markdown**
    (`output_file: output/validation_report.md`), con `context` = la tarea de consolidación + los tres
    análisis. Sin `output_pydantic` (salida en texto/Markdown).
- **Alternativa descartada:** un único JSON ampliado con el reporte embebido (el usuario eligió Markdown aparte).
- **Impacto:** una llamada LLM adicional (coste); a cambio, ambos entregables se persisten fiablemente
  y el reporte es legible. Se actualiza `crew.py` para cablear la nueva tarea al final del pipeline.

## 4. Contratos / interfaces

- **Entrada:** sin cambios (`inputs={"image_url": "..."}`).
- **Salida final:** `output/document_final.json` (esquema `Albaran`, sin cambios de esquema) **+**
  `output/validation_report.md` (ahora generado por su propia tarea).
- **Intermedias:** sin cambios.
- El esquema `Albaran` y `contracts/` de la spec 001 **no se modifican** (fuera de alcance).

## 5. Riesgos y mitigaciones

| Riesgo | Prob. | Impacto | Mitigación |
| --- | --- | --- | --- |
| Subir `max_iter` aumenta coste | media | bajo | cap en 3; modelo mini; decisión P7 documentada (D3) |
| Tarea de reporte añade una llamada LLM | media | bajo | reporte breve; `expected_output` acotado |
| Deriva nombre método↔clave YAML al añadir tarea | baja | alto | seguir `.claude/rules/crewai.md`: método `validation_report_task` = clave YAML |
| Regresión funcional en consolidación | baja | alto | mantener `output_pydantic=Albaran` en la consolidación; verificar paridad (FR-006) |

## 6. Estrategia de pruebas (P4)

- **Sintaxis:** `python -m compileall src` sin errores.
- **YAML válido:** lo verifican los hooks post-edición; `tasks.yaml`/`agents.yaml` sin atributos inválidos.
- **Inspección de config:** confirmar que `image_text_analyser` recibe `temperature=0.2` y que no quedan
  `max_iter`/`num_retries`/`llm_temperature` espurios.
- **Smoke real (manual, requiere claves):** `crewai run` sobre una imagen de `input/`; comprobar que se
  generan **ambos** ficheros (`document_final.json` y `validation_report.md`) y que el nº de items no empeora.
- Sin red ni servicios de pago en pruebas automáticas (mock OCR/LLM).

## 7. Cumplimiento de la constitución

- **P1/P2:** WHAT en `spec.md`, HOW aquí; sin scope creep (esquema/pipeline/motores intactos).
- **P3:** no se toca la política de `null` honesto.
- **P4:** verificación con `compileall`, validez YAML e inspección; smoke manual documentado.
- **P5:** cambios mínimos y reversibles, sin reescritura de módulos.
- **P7:** subida de `max_iter` y fijación de temperatura registradas como decisiones (D2, D3).
- **P8:** se actualizará `tasks.md` y, si procede, `docs/`/`README` afectados.
