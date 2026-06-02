# Plan 001 — Extracción y estructuración de albaranes

> HOW de la spec 001. Describe la arquitectura **actual** (brownfield) y las decisiones que la sostienen.

| Campo | Valor |
| --- | --- |
| Spec | specs/001-extraccion-albaranes/spec.md |
| Estado | ready |
| Fecha | 2026-06-02 |

## 1. Resumen técnico

Pipeline CrewAI (`@CrewBase`) con configuración en YAML. Tres extractores OCR corren en paralelo
(`async_execution`), un analista convierte cada texto a JSON `Albaran` y un validador consolida los
tres en un documento final con reporte de confianza. Proceso `Process.sequential`, modelos `openai/gpt-4o-mini`.

## 2. Arquitectura y componentes afectados

| Componente | Rol | FR cubiertos |
| --- | --- | --- |
| `src/crewai_vision_tool/crew.py` | Define agentes, tareas, modelos Pydantic y el crew | FR-003, FR-005..009 |
| `config/agents.yaml` | Roles/goals/backstories de los 5 agentes | FR-001, FR-003, FR-007 |
| `config/tasks.yaml` | Descripciones, `expected_output`, `output_file`, `context` | FR-001..009, FR-012 |
| `tools/tools_local_ocr.py` | EasyOCR, Tesseract (y PaddleOCR opcional) | FR-001, FR-002, FR-011 |
| `tools/tool_ollama_vision.py` | Ollama Vision (local) | FR-001, FR-002, FR-011 |
| `tools/tool_openai_vision.py` | OpenAI Vision (opcional, desactivado por defecto) | FR-002 |
| `main.py` | Entrada CLI: imagen por arg / `IMAGE_URL` / por defecto | FR-010 |

Flujo: `image_url` → (Ollama Vision ∥ Tesseract ∥ EasyOCR) → análisis a `Albaran` por motor →
`document_validation_task` → `output/document_final.json` + `validation_report.md`.

## 3. Decisiones de diseño

### D1 — Múltiples motores OCR en paralelo
- **Contexto:** ningún OCR es fiable en todos los layouts/calidades de albarán.
- **Alternativas:** un solo motor (simple, frágil) · varios consolidados (robusto, más coste).
- **Elección:** varios motores + consolidación. Mejora fidelidad (CE-1/CE-2) y permite confianza por dato.
- **Impacto:** mayor coste/latencia; mitigado por ejecución async y `max_iter` bajo.

### D2 — Salida tipada con Pydantic `Albaran`
- **Contexto:** el integrador exige esquema estable.
- **Elección:** `output_pydantic=Albaran` en las tareas de análisis y validación.
- **Impacto:** validación automática del esquema; cambios de esquema requieren actualizar `contracts/`.

### D3 — Política de `null` honesto
- **Contexto:** P3 (sin alucinación).
- **Elección:** prompts que obligan a `null` ante ausencia/duda; el validador no rellena huecos.

### D4 — Modelo por defecto `openai/gpt-4o-mini`
- **Contexto:** equilibrio coste/calidad. Alternativas locales (Ollama/qwen, mixtral) comentadas en YAML.
- **Elección:** OpenAI por defecto; locales como opción documentada. No cambiar sin registrar la decisión (P7).

## 4. Modelo de datos

Ver `data-model.md`. Contrato JSON en `contracts/albaran.schema.json`. El esquema refleja los modelos
Pydantic de `crew.py` (`DocumentInfo`, `Client`, `Item`, `Totals`, `Delivery`, `Albaran`).

## 5. Contratos / interfaces

- **Entrada:** `inputs={"image_url": "<ruta o url>"}`.
- **Salida final:** `output/document_final.json` (esquema `Albaran`) + `output/validation_report.md`.
- **Intermedias:** `output/extracted_text_{motor}.txt`, `output/albaran_analysis_{motor}.json`.

## 6. Riesgos y mitigaciones

| Riesgo | Prob. | Impacto | Mitigación |
| --- | --- | --- | --- |
| Tesseract/Ollama ausente | media | medio | error controlado en la tool; pipeline continúa (FR-011) |
| Coste/latencia por 3 motores + LLM | media | medio | async, `max_iter` bajo, modelo mini |
| Alucinación del LLM | baja | alto | prompts de `null` honesto + validación cruzada |
| Deriva esquema YAML↔código | baja | alto | regla `.claude/rules/crewai.md`; nombres método=clave |

## 7. Estrategia de pruebas

- **Sin red/OCR:** validar el esquema `Albaran` con casos sintéticos (válido, todo `null`, items vacíos),
  y funciones puras de normalización si se extraen. Mockear OCR/Ollama/OpenAI.
- **Sintaxis:** `python -m compileall src`.
- **Smoke real (manual, requiere claves):** `crewai run` sobre una imagen de `input/`.

## 8. Quickstart verificable

Ver `quickstart.md`.

## 9. Cumplimiento de la constitución

- **P1/P2:** esta spec precede a futuras mejoras; describe WHAT en `spec.md` y HOW aquí.
- **P3:** política de `null` honesto explícita (D3).
- **P4:** pruebas baratas y deterministas + compileall.
- **P6:** secretos solo por `.env`; salidas confinadas a `output/`.
- **P7:** modelo y `max_iter` por defecto fijados; cambios requieren decisión documentada.
