# Tasks 001 — Extracción y estructuración de albaranes

> Agrupadas por user story. La spec 001 es fundacional: documenta lo ya existente (estado `done`)
> y deja preparado el trabajo pendiente de fidelidad/pruebas (estado `todo`). `[P]` = paralelizable.

| Campo | Valor |
| --- | --- |
| Spec | specs/001-extraccion-albaranes/spec.md |
| Plan | specs/001-extraccion-albaranes/plan.md |
| Fecha | 2026-06-02 |

## US1 — Extraer texto (P1)  [implementado]
- [x] T-001 Tools OCR (EasyOCR, Tesseract, Ollama Vision) — cubre FR-001, FR-002 — verif: `examples/check_ocr_tools.py`
- [x] T-002 Tareas de extracción async en `tasks.yaml` — cubre FR-001 — verif: `python -m compileall src`
- [x] T-003 Robustez ante binario ausente — cubre FR-011 — verif: ejecutar sin Tesseract → mensaje controlado

## US2 — Estructurar a JSON (P1)  [implementado]
- [x] T-101 Modelos Pydantic `Albaran` y anidados — cubre FR-003 — verif: instanciar con caso válido
- [x] T-102 Tareas de análisis con `output_pydantic` y normalización — cubre FR-003..006 — verif: revisar `albaran_analysis_*.json`
- [x] T-103 Política de `null` honesto en prompts — cubre FR-005 — verif: imagen ilegible → todo `null`

## US3 — Validar y consolidar (P2)  [implementado]
- [x] T-201 Agente validador + `document_validation_task` — cubre FR-007 — verif: `document_final.json`
- [x] T-202 Reporte de validación con confianza — cubre FR-008, FR-009 — verif: `validation_report.md`

## US4 — Imagen configurable (P2)  [implementado]
- [x] T-301 Entrada por arg/`IMAGE_URL`/defecto en `main.py` — cubre FR-010 — verif: ejecutar con y sin argumento

## Pendiente — habilitar métricas y pruebas (P1 del backlog)  [todo]
- [ ] T-401 Definir y versionar set de prueba de albaranes — resuelve `[NEEDS CLARIFICATION]` CE-1/CE-2
- [ ] T-402 [P] Tests del esquema `Albaran` (válido, todo-null, items vacíos) — cubre FR-003, FR-005 — verif: `pytest`
- [ ] T-403 [P] Contrato `contracts/albaran.schema.json` ↔ Pydantic en sync — cubre FR-003 — verif: validar `document_final.json`
- [ ] T-404 Decidir política de moneda no explícita — resuelve `[NEEDS CLARIFICATION]`
- [ ] T-405 Smoke-check documentado en CI (sin red) con `compileall` + validación de esquema

## Transversal
- [x] T-901 README y docs de dominio alineados — verif: `qa-reviewer`
- [ ] T-902 `python -m compileall src` en cada cambio — verif: salida del comando
