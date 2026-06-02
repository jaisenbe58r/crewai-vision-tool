# Plan 004 — Batería de tests (unitarios + e2e)

> HOW de la spec 004. Tests deterministas y CI-safe; lo que requiere deps pesadas o claves se **salta**.

| Campo | Valor |
| --- | --- |
| Spec | specs/004-bateria-de-tests/spec.md |
| Estado | ready |
| Fecha | 2026-06-02 |

## 1. Resumen técnico

`pytest` con `pythonpath=["src"]`. Tres niveles: (1) unitarios puros (solo `pydantic`), (2) tools OCR con
motores mockeados (requieren `crewai`), (3) e2e mockeado (requiere `crewai`) y e2e real gated (requiere
`crewai` + OCR + `OPENAI_API_KEY`). Cada nivel se **autoexcluye** si faltan sus dependencias, de modo que
la suite quede verde en cualquier entorno (FR-007).

## 2. Estructura de ficheros

```
tests/
├── conftest.py                  # markers, fixtures, helpers de skip/mock de módulos
├── test_models.py               # FR-001 (ampliado)
├── test_guardrail.py            # FR-002 (ampliado)
├── test_contracts_schema.py     # FR-003 (sincronía modelos↔contracts)
├── test_tools_ocr.py            # FR-004 (importorskip crewai; motores mockeados)
└── e2e/
    ├── test_pipeline_mocked.py  # FR-005 (importorskip crewai; LLM/tools mockeados)
    └── test_pipeline_real.py    # FR-006 (gated RUN_E2E + OPENAI_API_KEY)
```

## 3. Decisiones de diseño

### D1 — Niveles con auto-skip por disponibilidad (FR-007)
- `conftest.py` expone helpers: `requires_crewai` (`pytest.importorskip("crewai")`) y un marcador `e2e`.
- Unitarios de dominio importan solo `crewai_vision_tool.models`/`validators` (sin `crewai`), por lo que
  corren en el entorno mínimo. Los demás usan `importorskip`/skip por env var.

### D2 — Mock de motores OCR sin instalarlos (FR-004)
- Las tools importan los motores **dentro de `_run`** (`import easyocr`, `from paddleocr import PaddleOCR`,
  `import pytesseract`, `import ollama`). Se inyectan módulos falsos en `sys.modules` (fixture
  `fake_ocr_modules`) que devuelven salidas controladas; se llama a `tool._run(...)` y se afirma el wrapping.
- Validación de inputs (`psm` 0-13, `image_paths` no vacío) se prueba construyendo los `*Input` models.
- **Hallazgo a documentar (no corregir):** `TesseractOCRTool._run` y `EasyOCRTool._run` no capturan
  errores del motor; `OllamaVisionTool`/`PaddleOCRTool` sí. Los tests afirman el comportamiento real:
  Ollama sin librería → string "Ollama no está instalado…"; Tesseract con motor que lanza → propaga
  (se prueba con `pytest.raises`), dejando constancia del posible gap de FR-011 (spec 001).

### D3 — E2E mockeado determinista (FR-005)
- `importorskip("crewai")`. Se parchea el LLM de razonamiento y las tools para no usar red:
  - Tools OCR → `unittest.mock` que devuelven texto de fixture por motor.
  - LLM → se fuerza la salida estructurada parcheando el método de generación del `Agent`/`Task`
    (p. ej. monkeypatch de `Task._execute_core` o del `LLM.call`) para devolver `AlbaranRaw`/`Albaran`
    de fixture y un Markdown de reporte. Se ejecuta `CrewaiVisionToolCrew().crew().kickoff(...)`.
- Asserts: orden de tareas (8), `result.pydantic` es `Albaran` válido, y existen `output/document_final.json`
  y `output/validation_report.md`. Se usa `tmp_path`/limpieza para no ensuciar `output/` versionado.

### D4 — E2E real gated (FR-006)
- Skip salvo `os.getenv("RUN_E2E") == "1"` y `OPENAI_API_KEY` presente; marcado `@pytest.mark.e2e`.
- Parametrizado sobre `input/image_test_*.{png,jpg}`. Ejecuta el crew real y valida que
  `output/document_final.json` parsea como `Albaran` y `output/validation_report.md` no está vacío.
- No asevera exactitud de campos (fuera de alcance): solo integridad de artefactos.

### D5 — Fixtures de ejemplo
- Fixture `albaran_fixture` (dict realista) + `ocr_text_fixture` por motor, deterministas y sintéticos.
- Las imágenes reales solo las consume D4. Los contratos se leen de `specs/003-*/contracts/`.

## 4. Configuración (pyproject.toml)

```toml
[tool.pytest.ini_options]
pythonpath = ["src"]
testpaths = ["tests"]
markers = [
  "e2e: prueba end-to-end real (requiere RUN_E2E=1 y OPENAI_API_KEY)",
  "e2e_mock: prueba end-to-end con LLM/OCR mockeados",
]
```

## 5. Riesgos y mitigaciones

| Riesgo | Prob. | Impacto | Mitigación |
| --- | --- | --- | --- |
| Mock del LLM de crewai frágil (API interna) | media | medio | aislar el punto de parcheo en un helper; si la API cambia, el e2e_mock se salta con motivo claro |
| Tests e2e ensucian `output/` versionado | baja | bajo | usar `tmp_path`/`monkeypatch.chdir` o limpiar artefactos; `output/*` ya gitignored |
| Entorno sin crewai oculta fallos | media | bajo | el e2e_mock corre en CI con deps; documentado que en entorno mínimo se salta |
| Imágenes de ejemplo no versionadas | baja | medio | el e2e real hace skip si no existe la imagen |

## 6. Estrategia de verificación (P4)

- Entorno mínimo (actual): `python -m pytest tests/ -q` → unit (FR-001/002/003) **pasan**; tools y e2e
  **skipped**. Más `python -m compileall src`.
- Entorno completo (cuando se haga `uv sync`): reejecutar para validar FR-004/FR-005.
- Manual con clave: `RUN_E2E=1 ... pytest -m e2e` para FR-006.

## 7. Cumplimiento de la constitución

- **P1:** trazabilidad test→FR. **P3:** fixtures null-honestas, sin fabricar totales. **P4:** sin red/pago,
  evidencia de ejecución. **P5:** no se instalan deps pesadas ni se corrige código de tools (solo se cubre).
  **P7:** e2e real gated para no quemar tokens en CI.
