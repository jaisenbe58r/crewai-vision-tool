# Tasks 004 — Batería de tests (unitarios + e2e)

> Agrupadas por user story y trazables a los `FR` de la spec 004. `[P]` = paralelizable.

| Campo | Valor |
| --- | --- |
| Spec | specs/004-bateria-de-tests/spec.md |
| Plan | specs/004-bateria-de-tests/plan.md |
| Fecha | 2026-06-02 |

> Evidencia (entorno mínimo: solo `pydantic`+`pytest`): `pytest -q -rs` → **26 passed, 6 skipped**;
> `compileall src` OK (2026-06-02). Tools y e2e mockeado se **saltan** por ausencia de `crewai`
> (se verificarán en entorno completo); e2e real salta por gate de claves.

## US1 — Cobertura unitaria del dominio
- [x] T-001 Ampliar `tests/test_models.py` (coerción, serialización, herencia Item/ItemRaw, defaults) — FR-001 — verif: ✅ pasa en entorno mínimo
- [x] T-002 Ampliar `tests/test_guardrail.py` (tolerancia límite, total sin subtotal, total_price None) — FR-002 — verif: ✅ pasa
- [x] T-003 `tests/test_contracts_schema.py`: modelos ↔ `specs/003-*/contracts/*.schema.json` — FR-003 — verif: ✅ pasa

## US2 — Cobertura unitaria de las tools OCR
- [x] T-101 `tests/test_tools_ocr.py` con motores mockeados: wrapping EasyOCR (detail 0/1), Tesseract, Paddle, Ollama — FR-004 — verif: ⏭️ implementado; skip sin crewai (pendiente entorno completo)
- [x] T-102 Validación de inputs (`psm` 0-13, `image_paths` no vacío), error Ollama controlado; gap Tesseract documentado — FR-004 — verif: ⏭️ ídem
  - Hallazgo confirmado: `TesseractOCRTool`/`EasyOCRTool` no capturan errores del motor (test lo fija con `pytest.raises`). Posible gap FR-011 de spec 001 — fuera de alcance de 004.

## US3 — E2E mockeado del pipeline
- [x] T-201 `tests/e2e/test_pipeline_mocked.py`: ensamblado del crew (5 agentes/8 tareas/sequential, guardrail, salidas `AlbaranRaw`/`Albaran`) + entrypoint `main.run` mockeado — FR-005, FR-007 — verif: ⏭️ implementado; skip sin crewai

## US4 — E2E real gated
- [x] T-301 `tests/e2e/test_pipeline_real.py`: gated `RUN_E2E=1`+`OPENAI_API_KEY`, parametrizado sobre `input/image_test_*` (4 imágenes detectadas) — FR-006, FR-007 — verif: ⏭️ skip por gate; manual: `RUN_E2E=1 pytest -m e2e`

## Transversal
- [x] T-901 `tests/conftest.py`: fixtures (`albaran_fixture`, `albaran_raw_fixture`, `ocr_text_fixture`, contratos) y `example_images` — FR-007, FR-008
- [x] T-902 Registrar markers (`e2e`, `e2e_mock`) en `pyproject.toml` — FR-007 — verif: ✅ sin warnings de marker
- [x] T-903 Ejecutar `pytest -q -rs` + `compileall` y mostrar salida — ✅ 26 passed, 6 skipped
