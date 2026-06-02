# Plan NNN — <Título>

> El **HOW** de la spec `NNN`. Requiere `spec.md` con veredicto PASS en `spec-quality-review`.
> Consolida la investigación en `research.md` y el esquema en `data-model.md`.

| Campo | Valor |
| --- | --- |
| Spec | specs/NNN-slug/spec.md |
| Estado | draft \| ready |
| Fecha | YYYY-MM-DD |

## 1. Resumen técnico
<Enfoque elegido en 3-5 líneas.>

## 2. Arquitectura y componentes afectados
> Qué módulos de `src/crewai_vision_tool/` se tocan. Impacto en `agents.yaml`, `tasks.yaml`,
> `tools/`, modelos Pydantic y orden del pipeline.

| Componente | Cambio | FR cubiertos |
| --- | --- | --- |
| <ruta> | <qué> | FR-00X |

## 3. Decisiones de diseño
### D1 — <decisión>
- **Contexto:** <…>
- **Alternativas:** <A / B / C>
- **Elección y porqué:** <…>
- **Impacto:** <coste, latencia, mantenibilidad>

## 4. Modelo de datos
Referencia a `data-model.md`. Cambios de esquema `Albaran` ⇒ actualizar también `contracts/`.

## 5. Contratos / interfaces
<Esquemas JSON, firmas de funciones o IO. Si no aplica, indícalo.>

## 6. Riesgos y mitigaciones
| Riesgo | Prob. | Impacto | Mitigación |
| --- | --- | --- | --- |
| Tesseract/Ollama no disponible | … | … | error controlado, no romper pipeline |

## 7. Estrategia de pruebas
<Qué se valida sin red ni OCR pesado (ver `.claude/rules/tests.md`). Mocks de OCR/LLM.>

## 8. Quickstart verificable
Pasos exactos para probar la feature end-to-end (comandos reproducibles). Detalle en `quickstart.md`.

## 9. Cumplimiento de la constitución
<Cómo respeta P1…P8. Señala cualquier tensión y su resolución.>
