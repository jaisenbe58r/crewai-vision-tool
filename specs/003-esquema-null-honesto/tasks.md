# Tasks 003 — Esquema null-honesto y coherencia

> Agrupadas por user story. Cada tarea es pequeña, verificable y trazable a un `FR-XXX`.
> `[P]` = paralelizable. La validación es parte de la tarea.

| Campo | Valor |
| --- | --- |
| Spec | specs/003-esquema-null-honesto/spec.md |
| Plan | specs/003-esquema-null-honesto/plan.md |
| Fecha | 2026-06-02 |

## US1 — Representar documentos parciales sin inventar (P1)
- [x] T-001 Hacer `Optional[...] = None` los campos de `DocumentInfo` (salvo `type`), `Client`,
      `Item`, `Totals`, `Delivery`, `notes` — implementado en `models.py` (extraído de `crew.py`
      para testabilidad) — cubre FR-001, FR-002, FR-004 — verif: `tests/test_models.py`
- [x] T-002 [P] Tests del esquema: caso válido, todo-null, ítem con `quantity=None` — cubre FR-001 —
      `tests/test_models.py`
- [x] T-003 [P] Contratos revisados publicados en `contracts/albaran.schema.json` y `albaran_raw.schema.json`
      — cubre FR-001

## US2 — Confianza solo tras consolidar (P2)
- [x] T-101 `ItemRaw`/`AlbaranRaw` sin `confidence`; las 3 tareas de análisis usan
      `output_pydantic=AlbaranRaw` — cubre FR-003
- [x] T-102 `expected_output` de análisis en `tasks.yaml` ya no pide `confidence` — cubre FR-003

## US3 — Consolidación coherente y honesta (P2)
- [x] T-201 Guardrail `coherencia_totales` (función pura, `validators.py`) asignado a la consolidación
      con `guardrail_max_retries=2` — cubre FR-005
- [x] T-202 [P] Tests del guardrail: suma coincidente, discrepante y datos insuficientes —
      `tests/test_guardrail.py`
- [x] T-203 `expected_output` de consolidación refleja discrepancia sin inventar — cubre FR-005

## Transversal
- [ ] T-901 Verificar paridad funcional en documento completo legible (smoke manual) — cubre FR-006 —
      verif: `crewai run` sobre `input/`; nº de items no empeora
- [x] T-902 `python -m compileall src` sin errores — cubre CE-4
- [ ] T-903 Actualizar `001/data-model.md` (nota de revisión) y `docs/` si procede — verif: `qa-reviewer`

## Notas
- `[NEEDS CLARIFICATION]` resuelto en `spec.md`: `totals` opcional con `null` también en el final.
