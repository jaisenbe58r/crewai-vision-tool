# Spec 004 — Batería de tests (unitarios + e2e)

> Override local de Spec Kit para crewai-vision-tool. Solo **WHAT/WHY**: prohibido detalle de
> implementación (eso va a `plan.md`). Marca lo desconocido con `[NEEDS CLARIFICATION: ...]`.

| Campo | Valor |
| --- | --- |
| ID | 004 |
| Estado | ready |
| Autor | Equipo crewai-vision-tool |
| Fecha | 2026-06-02 |
| Principios aplicables | P1, P3, P4, P5, P7 (ver `.specify/memory/constitution.md`) |

## 1. Visión / problema

El proyecto tiene 9 tests (modelos + guardrail) pero carece de una **batería formal** que dé confianza
sobre el dominio y el pipeline. Necesitamos cobertura unitaria amplia (esquema `Albaran`, guardrail,
tools OCR, sincronía con los contratos JSON) y pruebas **end-to-end con las imágenes de ejemplo**
(`input/image_test_*`), todo respetando la regla de oro de pruebas: **deterministas y sin red ni
servicios de pago en CI** (P4, `.claude/rules/tests.md`). El reto es que un e2e *real* requiere OCR + LLM
(red/coste), por lo que debe convivir un e2e **mockeado** (CI) con uno **real gated** (manual con claves).

## 2. Actores / personas

- **Desarrollador/a** — quiere ejecutar `pytest` rápido y verde en cualquier entorno y detectar
  regresiones del esquema, el guardrail y el cableado del pipeline antes de gastar tokens.
- **Integrador/CI** — necesita una suite que pase sin red ni claves, saltando limpiamente lo que
  requiere dependencias pesadas o credenciales.
- **QA con claves** — quiere validar el pipeline real sobre las imágenes de ejemplo bajo demanda.

## 3. User stories

### US1 — Cobertura unitaria del dominio (P1)
Como **desarrollador/a** quiero **tests unitarios deterministas del esquema `Albaran`, el guardrail de
totales y la sincronía con `contracts/*.schema.json`** para **detectar regresiones de dominio sin red**.
- **Criterio de aceptación:** `pytest` ejecuta estos tests en un entorno con solo `pydantic` y pasan;
  cada test referencia el `FR`/spec que cubre.

### US2 — Cobertura unitaria de las tools OCR (P1)
Como **desarrollador/a** quiero **tests de las tools OCR con los motores mockeados** para **verificar el
wrapping de resultados, la validación de inputs y el manejo de errores sin instalar OCR pesado ni red**.
- **Criterio de aceptación:** con los motores (easyocr/paddle/pytesseract/ollama) mockeados, los tests
  comprueban el contrato de cada tool; si falta `crewai`/deps, los tests se **saltan** (no fallan).

### US3 — E2E mockeado del pipeline (P1)
Como **integrador/CI** quiero **un e2e que ejecute el crew con OCR y LLM mockeados a partir de fixtures
de ejemplo** para **validar el cableado (orden de tareas, parseo a `Albaran`, generación de
`document_final.json` y `validation_report.md`) de forma determinista**.
- **Criterio de aceptación:** con LLM/OCR mockeados no hay red; se generan ambos artefactos y el JSON
  valida contra `Albaran`. Si falta `crewai`, el test se **salta**.

### US4 — E2E real gated con las imágenes (P2)
Como **QA con claves** quiero **ejecutar el crew real sobre `input/image_test_*` bajo un flag** para
**validar la solución completa de extremo a extremo**.
- **Criterio de aceptación:** el test corre solo si `RUN_E2E=1` y `OPENAI_API_KEY` están presentes;
  en su ausencia se **salta**. Verifica que se generan los artefactos y que el final valida como `Albaran`.

## 4. Requisitos funcionales

- **FR-001** — Tests unitarios del esquema `Albaran`/`AlbaranRaw`/`Item`/`ItemRaw`: caso completo,
  todo-`null`, items vacíos, coerción de tipos y serialización (`model_dump`).
- **FR-002** — Tests del guardrail `coherencia_totales`: cuadre exacto, dentro de tolerancia,
  discrepancia, uso de `total` si no hay `subtotal`, y datos insuficientes (no bloquea).
- **FR-003** — Test de **sincronía** entre los modelos Pydantic y `specs/003-*/contracts/*.schema.json`
  (propiedades e invariantes coinciden); detecta deriva esquema↔contrato.
- **FR-004** — Tests de las tools OCR con motores **mockeados**: wrapping de salida (EasyOCR detail 0/1,
  Tesseract, Paddle, Ollama), validación de inputs (`psm` 0-13, `image_paths` no vacío) y manejo de
  error (Ollama sin librería/sin modelo → string controlado).
- **FR-005** — Un **e2e mockeado** que ejecute `Crew.kickoff` con LLM y tools mockeados desde fixtures,
  comprobando orden de tareas, parseo a `Albaran` y escritura de `document_final.json` + `validation_report.md`.
- **FR-006** — Un **e2e real gated** (`RUN_E2E=1` + `OPENAI_API_KEY`) que procese `input/image_test_*`
  y valide artefactos de salida.
- **FR-007** — Toda prueba que requiera dependencias no instaladas (crewai, OCR) o claves debe
  **saltarse** de forma explícita (skip con motivo), nunca fallar por ausencia de entorno.
- **FR-008** — Cada test referencia el `FR`/user story que cubre y sigue el naming
  `test_<unidad>_<comportamiento>` (`.claude/rules/tests.md`).

## 5. Edge cases

| Caso | Entrada | Comportamiento esperado |
| --- | --- | --- |
| Entorno sin `crewai`/OCR | `pytest` en máquina mínima | unit puros pasan; tools/e2e se **saltan** con motivo |
| Sin `OPENAI_API_KEY` | e2e real | se **salta** (no falla) |
| Imagen ilegible (mock) | OCR mock devuelve "" | el pipeline produce `Albaran` con `null`; no inventa |
| Discrepancia de totales (mock) | Σitems ≠ total | guardrail señala; reporte refleja, no fabrica el total |
| Tesseract sin binario | `pytesseract` lanza | **[hallazgo]** la tool actual no captura el error → el test documenta el comportamiento real (posible gap FR-011 de spec 001) sin corregir aquí |

## 6. Criterios de éxito (medibles)

- En entorno mínimo (`pydantic` + `pytest`): los tests de US1+US3-unit ejecutan y **pasan** (0 fallos),
  con los demás **skipped** (0 errores). Evidencia: salida de `pytest`.
- En entorno completo (deps instaladas): además pasan los tests de tools y el e2e mockeado.
- Con `RUN_E2E=1` + clave: el e2e real genera `document_final.json` (válido como `Albaran`) y
  `validation_report.md` no vacío.
- `python -m compileall src` sin errores.

## 7. Entidades clave (resumen)

- **Fixtures de ejemplo** — representaciones deterministas (texto OCR simulado y `AlbaranRaw`/`Albaran`)
  para los tests mockeados; las imágenes reales `input/image_test_*` solo las usa el e2e real (US4).
- **Markers de pytest** — `e2e` (real) y `e2e_mock`, además de skips por disponibilidad de deps.

## 8. Supuestos y límites (out of scope)

- **Supuesto:** no se instalan dependencias pesadas (torch/OCR) solo para CI; los tests que las
  requieren se saltan (P5/P7). No se ejecuta `uv sync` como parte de la suite.
- **Fuera de alcance:** **corregir** el comportamiento de las tools (p. ej. que Tesseract capture el
  binario ausente) — eso sería un cambio funcional con su propia spec; aquí solo se cubre con test y se
  documenta el hallazgo.
- **Fuera de alcance:** métricas de fidelidad sobre un set etiquetado (pertenece al backlog de spec 001);
  aquí el e2e real solo comprueba que el pipeline produce artefactos válidos, no su exactitud.

## 9. Clarificaciones resueltas

- **Alcance e2e:** ambos — mockeado (CI) y real gated (manual). (Decidido 2026-06-02.)
- **Proceso:** SDD completo con spec 004. (Decidido 2026-06-02.)
