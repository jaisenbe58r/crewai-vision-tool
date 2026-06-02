# Tasks 002 — Corrección de configuración del crew

> Agrupadas por user story y trazables a los `FR` de la spec. La implementación se realizó junto
> con la spec 003 (`esquema-null-honesto`); estas tareas cubren la parte de **veracidad de
> configuración** (params efectivos + tarea de validación con un único objetivo). `[P]` = paralelizable.

| Campo | Valor |
| --- | --- |
| Spec | specs/002-fix-crew-config/spec.md |
| Plan | specs/002-fix-crew-config/plan.md |
| Fecha | 2026-06-02 |
| Estado | done (verificación estática); smoke end-to-end pendiente (requiere claves) |

## US1 — Configuración veraz de tareas (P1)  [implementado]
- [x] T-001 Eliminar `max_iter`/`num_retries` de `tasks.yaml` (no existen en la API de `Task`) — cubre FR-001 — verif: búsqueda en `config/tasks.yaml` → 0 coincidencias; `python -m compileall src` OK.
- [x] T-002 Control de reintentos a nivel de **agente** (sin atributos de tarea inválidos); el `guardrail_max_retries` solo se usa donde hay guardrail (`document_validation_task`) — cubre FR-002 — verif: `crew.py` L108-114; ausencia de params de reintento espurios en `tasks.yaml`.

## US2 — Configuración veraz de agentes (P2)  [implementado]
- [x] T-101 Temperatura efectiva del analista/validador vía `REASONING_LLM = LLM(model="openai/gpt-5.5", temperature=0.2, reasoning_effort="medium")` y pasada como `llm=` en `crew.py`; `llm_temperature` retirado de `agents.yaml` — cubre FR-003 — verif: `crew.py` L13-17 y L61/L69; `agents.yaml` sin `llm_temperature` activo.
- [x] T-102 `max_iter: 3` en los tres extractores OCR (margen para invocar tool + responder) — cubre FR-004 — verif: `agents.yaml` L22/L38/L52.

## US3 — Tarea de validación con un único objetivo (P3)  [implementado]
- [x] T-201 `document_validation_task` consolida y produce el `Albaran` final (`output_pydantic=Albaran`, `output_file: output/document_final.json`) con guardrail `coherencia_totales` — cubre FR-005 — verif: `crew.py` L108-114; `config/tasks.yaml` L108-130.
- [x] T-202 Nueva `validation_report_task` genera el reporte en **Markdown** (`output_file: output/validation_report.md`, sin `output_pydantic`), con `context` al consolidado y a los tres análisis — cubre FR-005 — verif: `config/tasks.yaml` L135-152; `crew.py` L116-118 y orden del crew L120-138.

## Transversal / verificación
- [x] T-901 Sintaxis del paquete tras los cambios — cubre FR-006 (no degradar) — verif: `python -m compileall src` (sin errores).
- [x] T-902 YAML de `config/` válidos (hooks post-edición) y nombres método↔clave sincronizados — verif: `crew.py` ↔ `agents.yaml`/`tasks.yaml`.
- [ ] T-903 Smoke end-to-end con clave OpenAI sobre una imagen de `input/`: comprobar que se generan **ambos** ficheros (`output/document_final.json` y `output/validation_report.md`) y que el nº de items no empeora vs línea base — cubre FR-005, FR-006 — verif: salida de `crewai run` (pendiente; requiere claves, P7).

## Nota de solape con spec 003
La separación de modelos (`AlbaranRaw`/`Albaran`), la política `null`-honesto y el guardrail
`coherencia_totales` pertenecen a la **spec 003** (`esquema-null-honesto`). Aquí solo se referencian
porque comparten los mismos ficheros (`crew.py`, `tasks.yaml`); su trazabilidad vive en la spec 003.
